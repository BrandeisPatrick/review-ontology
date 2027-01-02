"""Check register anchors, then bind the same forms to listed and unlisted fields."""
from collections import Counter,defaultdict
import re
from date_gate import require, REGISTER
from lineage import EXCLUDE
from admission import contains, literal, supplier_words
from evidence import core
import wording
import phrasing

MODES=('initial','current','possible')


def validate(forms):
    require(type(forms) is dict and forms.keys()==set(MODES))
    for group in forms.values():
        require(type(group) is list and len(group)==3)
        for text in group:
            require(type(text) is str and 30<=len(text)<=260 and
                    text.count('{edition}')==1 and not re.search(r'[0-9:;]',text) and
                    wording.safe(text.replace('{edition}','example')))
        require(len({wording.norm(t) for t in group})==3)
    require(len({wording.norm(t) for group in forms.values() for t in group})==9)


def labels(row,key):
    return [raw.partition(':')[2].strip() for raw in row['text'].splitlines()
            if raw.startswith(key+':')]


def singleton(xs):
    return xs[0] if len(xs)==1 else None


def ids(row):
    result=set()
    for label in labels(row,'Contract ID'):
        value=''.join(wording.norm(label))
        if value and value not in {'na','unknown','none','notavailable','null'}:
            result.add(value)
    return result


ORDER=('Contract ID','Contract','Description','Supplier','Department','Category','Agreement type',
       'Under framework','Status','Start date','First end date','Current end date',
       'Last possible end date','Value','Value with changes','Average yearly value','Route to market',
       'Supplier size')


def belongs(row):
    # The converter can preserve embedded newlines. Require the strict
    # published order on every physical line of a prospective contributor.
    previous=-1
    found=set()
    for line in row['text'].splitlines()[1:]:
        name,colon,_=line.partition(':')
        if colon!=':' or name not in ORDER or ORDER.index(name)<=previous:
            return False
        found.add(name)
        previous=ORDER.index(name)
    return {'Contract','Supplier','Start date'}<=found


def contested(rows,dates):
    grouped=defaultdict(set)
    named=defaultdict(set)
    windows=Counter()
    for j,x in dates.items():
        for code in ids(rows[j]):
            grouped[code].add(j)
        for title in labels(rows[j],'Contract'):
            if wording.norm(title):
                named[wording.norm(title)].add(j)
        d=singleton(x['dates'][0])
        if d:
            for q in (0,(int(d[5:7])-1)//3+1):
                windows[x['edition'],int(d[:4]),q]+=1
    def conflicts(j,pick):
        holds=set()
        row=rows[j]
        record=dates[j]
        d=singleton(record['dates'][0])
        require(d)
        if len(labels(row,'Contract ID'))>1:
            holds.add('id_fields')
        for code in ids(row):
            if grouped[code]-{j}:
                holds.add('duplicate_id')
        title=singleton(labels(row,'Contract'))
        require(title and wording.norm(title))
        for k in named[wording.norm(title)]-{j}:
            other=singleton(dates[k]['dates'][0])
            if not other or other==d:
                holds.add('same_title_period')
        y,q=pick[:2]
        if windows[record['edition'],y,q]<2:
            holds.add('edition_alone')
        return holds
    return conflicts


def location(row,pick,vocab,forms):
    year,q,group,n,unknown,body,title=pick
    require(n>=2 and len(group) in (1,2) and row['source']==REGISTER)
    kind='pair' if len(group)==2 else 'single'
    loc=dict(source='the '+phrasing.NAMES[REGISTER],window=phrasing.window(row,year,q))
    loc.update({k:vocab[v] for k,v in zip(phrasing.TOPIC,group)})
    starts=[phrasing.render(t,loc) for t in forms[kind]]
    return starts,loc


def request(row,starts,loc,edition,forms,answer):
    ending=[phrasing.render(text,{'edition':edition}) for text in forms]
    full=[a+' '+b for a,b in zip(starts,ending,strict=True)]
    title=wording.norm(singleton(labels(row,'Contract')))
    aliases=wording.aliases([row],[0])
    aliases.update(core(x) for x in list(aliases))
    pair=any(contains(wording.norm(t),title[k:k+2]) for t in full for k in range(len(title)-1))
    def status():
        if len(set(wording.norm(t) for t in full))!=3:
            return 'variants'
        if not aliases or not all(aliases):
            return 'party'
        for t in full:
            if not wording.safe(t) or len(t)>1200:
                return 'unsafe'
            if not all(literal(t,x) for x in [edition,*loc.values()]):
                return 'binding'
            if set(title)<=set(wording.norm(t)):
                return 'title'
            if any(contains(supplier_words(t),name) for name in aliases):
                return 'party'
            if answer and wording.cues(t,answer,'register_end'):
                return 'answer'
        return 'candidate'
    return status(),full,pair


def build(rows,dates,picks,flags,vocab,templates,forms):
    conflicts=contested(rows,dates)
    rows_checked=[]
    opportunities=[]
    for j,x in dates.items():
        row=rows[j]
        holds=set()
        pick=picks[j]
        if row['flags']:
            holds.add('source')
        if not x['eligible']:
            holds.add('dates')
        if not pick:
            holds.add('no_choice')
        if not holds:
            require(j in flags)
            holds.update(flags[j]&(EXCLUDE|{'other_former'}))
            if not belongs(row):
                holds.add('line_structure')
            holds.update(conflicts(j,pick))
        ends=x['dates'][1:]
        if not any(ends):
            holds.add('no_end_observed')
        rows_checked.append(dict(row=j,holds=sorted(holds)))
        if holds:
            continue
        starts,loc=location(row,pick,vocab,templates)
        for role,observed in zip(MODES,ends,strict=True):
            value=singleton(observed)
            # No invalid, empty-labelled, repeated or unordered date qualifies.
            require((value is None)==(len(observed)==0))
            state,variants,overlap=request(row,starts,loc,x['edition'],forms[role],value)
            info=dict(pair=len(pick[2])==2,quarter=bool(pick[1]),body=pick[5]==len(pick[2]),
                      overlap=overlap,mode=role,alias_date=bool(value and ends.count([value])>1))
            claim=dict(op='register_gap' if value is None else 'register_end',refs=[j],
                       small=row['practice'],described=True)
            opportunities.append(dict(state=state,claim=claim,attributes=info,edition=x['edition'],
                                      requests=variants,value=value))
    collision_check(opportunities)
    pair_controls(opportunities)
    return rows_checked,opportunities


def collision_check(options):
    # Never silently attach one full request to different fields or rows.
    index=defaultdict(set)
    for i,o in enumerate(options):
        for q in o['requests']:
            index[wording.norm(q)].add(i)
    for members in index.values():
        if len(members)>1:
            for i in members:
                if options[i]['state']=='candidate':
                    options[i]['state']='collision'


def pair_controls(options):
    # Missing leads need a comparable listed opportunity for a different
    # row in the same edition. A blank is never evidence of absence.
    listed=defaultdict(set)
    for x in options:
        claim=x['claim']
        if x['state']=='candidate' and claim['op']=='register_end':
            for view in ('main','practice') if claim['small'] else ('main',):
                listed[x['edition'],x['attributes']['mode'],view].add(claim['refs'][0])
    for x in options:
        if x['state']!='candidate':
            continue
        c=x['claim']
        if c['op']=='register_gap':
            views=('main','practice') if c['small'] else ('main',)
            if any(not (listed[x['edition'],x['attributes']['mode'],v]-set(c['refs'])) for v in views):
                x['state']='no_listed_control'
                continue
        x['state']='offer'


def summary(rows,checked,options):
    def detail(op):
        seq=[x for x in options if x['claim']['op']==op and x['state']=='offer']
        indices={x['claim']['refs'][0] for x in seq}
        return dict(offered=len(seq),modes=dict(Counter(x['attributes']['mode'] for x in seq)),
                    titles_shared=sum(x['attributes']['overlap'] for x in seq),
                    same_date=sum(x['attributes']['alias_date'] for x in seq),
                    distinct_rows=len(indices),firms=len({rows[j]['firm'] for j in indices}),
                    practice_rows=sum(rows[j]['practice'] for j in indices))
    return dict(considered=len(checked),anchors=sum(not x['holds'] for x in checked),
                issues=dict(Counter(y for x in checked for y in x['holds'])),
                proposed=len(options),statuses=dict(Counter(x['state'] for x in options)),
                listed=detail('register_end'),leads=detail('register_gap'))
