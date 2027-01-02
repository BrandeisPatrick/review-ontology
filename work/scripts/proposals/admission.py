"""Trusted controller checks binding and completeness without releasing requests."""
import collections
from datetime import date
import json
import re
import unicodedata
from isolate import OPS, require
from fit import CATEGORY


def no_inline_ids(rows,keys):
    """Complement the S2 review of possible personal and legal identifiers."""
    codes={n.casefold() for k in keys for n in k['company_numbers']}
    rowids={r['id'].casefold() for r in rows}
    require(all(x and len(x)>=5 for x in rowids|codes))
    for r in rows:
        s=r['text'].casefold()
        require(codes.isdisjoint(re.findall(r'[a-z0-9]+',s)))
        require(rowids.isdisjoint(re.findall(r'[a-z0-9_-]+',s)))
        require(not any(x in s for x in rowids))


def projection(rows,keys,near,modified):
    result=[]
    index={}
    for r,k in zip(rows,keys,strict=True):
        require(k['id']==r['id'])
        good=(k['suppliers_named']==len(k['company_numbers'])==1 and k['all_linked'] is True
              and not k['linked_by_same_name'] and not k['doubtful'])
        f=index.setdefault(k['company_numbers'][0],len(index)+1) if good else None
        flags=int(r['id'] in near)+2*int(r['id'] in modified)+4*int(not good)
        result.append(dict(source=r['source'],text=r['text'],practice=r['set']=='practice',
                           flags=flags,firm=f))
    return result


def field(row,label):
    hits=[x.partition(':')[2].strip() for x in row['text'].splitlines()
          if x.startswith(label+':')]
    return hits[0] if len(hits)==1 else ''


def party(row):
    if row['source'] in ('contracts_finder','find_a_tender'):
        return field(row,'Awarded to').split(',',1)[0].split('. Award',1)[0].strip()
    return field(row,'Name' if row['source']=='company_register' else 'Supplier')


def fy(row):
    m=re.search(r'financial year ([0-9]{4})[-_/]([0-9]{2})$',row['text'].splitlines()[0].rstrip())
    if not m or (int(m[1])+1)%100!=int(m[2]):
        return None
    return int(m[1])


def label(year):
    return f'{year:04}-{(year+1)%100:02}'


def text(value):
    return type(value) is str and value.strip()==value and 0<len(value)<=1500


def number(value):
    return type(value) is int


def day(value):
    if not text(value):
        return False
    try:
        return date.fromisoformat(value).isoformat()==value
    except ValueError:
        return False


def valid_answer(op,x):
    if op=='absent_year':
        return x is None
    if op=='passage':
        return text(x) and len(x.split())<=8
    if op in ('formed','supplier_date'):
        return day(x)
    if op=='supplier_pair':
        return type(x) is list and len(x)==2 and day(x[0]) and number(x[1])
    return number(x)


def words(x):
    x=unicodedata.normalize('NFC',x).casefold()
    return tuple(re.findall(r'[^\W_]+',x))


def contains(haystack, needle):
    return bool(needle) and (' '+' '.join(needle)+' ') in (' '+' '.join(haystack)+' ')


def unsafe(value):
    return any(c in value for c in '[]@\n\r') or bool(re.search(
        r'(?i)(?:https?://|www\.|\b(?:tel|telephone|mobile|e-?mail)\s*:|\b0[0-9 ]{9,14}\b)',value))


def supplier_words(value):
    seq=words(value.replace('&',' and '))
    if seq and seq[0]=='the':
        seq=seq[1:]
    return tuple('limited' if u=='ltd' else u for u in seq)


def literal(s,token):
    if not token:
        return False
    before=r'(?<!\w)' if token[0].isalnum() else ''
    after=r'(?!\w)' if token[-1].isalnum() else ''
    return re.search(before+re.escape(token)+after,s) is not None


def issue(code):
    return code,None


def assess(rows,c):
    require(type(c) is dict and c.keys()=={'op','refs','year','loc','span','answer','requests'})
    op=c['op']
    require(op in OPS and type(c['refs']) is list and len(c['refs'])==OPS[op]
            and all(type(i) is int and 0<=i<len(rows) for i in c['refs']))
    if len(c['refs'])!=len(set(c['refs'])):
        return issue('repeated')
    refs=[rows[i] for i in c['refs']]
    if any(r['flags'] or r['firm']!=refs[0]['firm'] for r in refs):
        return issue('role')
    if not valid_answer(op,c['answer']):
        return issue('answer_type')
    variants=c['requests']
    if (type(variants) is not list or len(variants)!=3 or not all(text(v) for v in variants)
            or len({words(v) for v in variants})!=3):
        return issue('wording')
    if any(unsafe(v) for v in variants):
        return issue('restricted_text')
    if op=='absent_year':
        if type(c['year']) is not int or not 1000<=c['year']<=9999:
            return issue('period')
    elif c['year'] is not None:
        return issue('period')
    if type(c['loc']) is not list or len(c['loc'])!=2:
        return issue('locator')
    mode,loc=c['loc']
    r=refs[0]
    if mode not in ('firm','title','dated','fragment') or type(loc) is not str:
        return issue('locator')
    if mode=='firm':
        if loc or r['source'] not in {'company_register','payments'}:
            return issue('locator')
        required=[party(r)]
    else:
        if not text(loc) or loc not in r['text']:
            return issue('locator')
        required=[loc]
        if mode in ('dated','fragment'):
            required.append(field(r,'Start date' if r['source']=='contracts_register' else 'Published'))
        if op!='passage':
            for x in refs:
                if any(contains(supplier_words(v),supplier_words(party(x))) for v in variants):
                    return issue('supplier_in_link')
    for rec in refs:
        if rec['source']=='payments':
            year=fy(rec)
            if year is None:
                return issue('period')
            required.append(label(year))
    if op=='absent_year':
        required.append(label(c['year']))
    if any(not q or any(not literal(v,q) for v in variants) for q in required):
        return issue('binding')
    claim={key:c[key] for key in ('op','refs','loc','year','span')}
    if op=='passage':
        desc=field(r,'Description')
        val=c['span']
        if val!=c['answer'] or not text(val) or desc.count(val)!=1:
            return issue('span')
        if any(contains(words(v),words(val)) for v in variants):
            return issue('answer_cue')
        start=desc.index(val)
        claim['span']=[start,start+len(val)]
    elif c['span']!='':
        return issue('span')
    else:
        for val in c['answer'] if op=='supplier_pair' else [c['answer']]:
            if day(val):
                y,m,d=val.split('-')
                if any(x in v for v in variants for x in (val,f'{d}/{m}/{y}',f'{int(d)}/{int(m)}/{y}')):
                    return issue('answer_cue')
            if number(val):
                amount=f'{abs(val)//100}.{abs(val)%100:02}'
                if any(amount in v.replace(',','') for v in variants):
                    return issue('answer_cue')
    return 'pending',claim


def limited(drafts):
    """Independent conservative size accounting, no requests in the report."""
    if len(drafts)>=64000:
        return True
    est=0
    for c in drafts:
        strings=c['requests']+[c['loc'][1],c['span'],str(c['answer'])]
        est+=384+sum(len(s)+s.count('"')+s.count('\\')+
                     11*len(re.findall(r'[^\x20-\x7e]',s)) for s in strings)
    return est>=89_900_000


def precheck(rows,drafts):
    statuses,indices,claims=[],[],[]
    for i,c in enumerate(drafts):
        status,claim=assess(rows,c)
        statuses.append(status)
        if claim is not None:
            indices.append(i)
            claims.append(claim)
    return statuses,indices,claims


def interpret(out,c):
    require(type(out) is dict and out.keys()=={'status','answer'})
    status=out['status']
    if status in ('ok','absence_pending'):
        require((status=='absence_pending')==(c['op']=='absent_year'))
        require(valid_answer(c['op'],out['answer']))
        if c['answer']!=out['answer']:
            return 'disagree'
        return status
    require(status in ('role','scope','collision','locator','term','format','arithmetic','period')
            and out['answer'] is None)
    return status


def normalized_day(raw):
    if '/' in raw:
        d=raw.split('/')
        if len(d)==3:
            raw='-'.join(x.zfill(2) for x in reversed(d))
    return raw if day(raw) else ''


def references(rows,keys):
    """Hold source conflicts across the original links, including excluded rows."""
    companies=collections.defaultdict(set)
    payments=collections.defaultdict(set)
    def lookup(i):
        return keys[i]['company_numbers']
    for i,row in enumerate(rows):
        for n in lookup(i):
            if row['source']=='company_register':
                companies[n].add(i)
            if row['source']=='payments':
                payments[n,fy(row)].add(i)

    def check(c):
        first=lookup(c['refs'][0])
        require(len(first)==1)
        n=first[0]
        for j in c['refs']:
            require(lookup(j)==first)
            r=rows[j]
            if r['source']=='company_register' and companies[n]!={j}:
                return 'official_ambiguity'
            if r['source']=='payments' and (payments[n,None] or payments[n,fy(r)]!={j}):
                return 'official_ambiguity'
        if c['op']=='absent_year' and (payments[n,None] or payments[n,c['year']]):
            return 'official_ambiguity'
        # A claimed payment preceding a known incorporation day needs
        # individual tracing (e.g. a predecessor whose business was sold).
        for j in companies[n]:
            raw=normalized_day(field(rows[j],'Formed on'))
            if not raw:
                if c['op']=='absent_year':
                    return 'time_unclear'
                continue
            first_row=rows[c['refs'][0]]
            if first_row['source'] in {'contracts_register','contracts_finder','find_a_tender'}:
                name='Start date' if first_row['source']=='contracts_register' else 'Published'
                starts=normalized_day(field(first_row,name))
                if starts and starts<raw:
                    return 'anchor_predates_formation'
            years=[fy(rows[q]) for q in c['refs'] if rows[q]['source']=='payments']
            if c['op']=='absent_year':
                years.append(c['year'])
            if any(raw>f'{y+1:04}-03-31' for y in years):
                return 'time_conflict'
        return 'ok'
    return check


def reconcile(rows,drafts,pre,checked,reference):
    statuses,indices,claims=pre
    require(len(statuses)==len(drafts) and len(set(indices))==len(indices))
    require(len(indices)==len(claims)==len(checked))
    report={'drafts':len(drafts),'routed':len(indices),'small_checked':0,'sizes_differ':0,
            'stream_limit_reached':limited(drafts)}
    eligible=[]
    history=[dict(pre=s) for s in statuses]
    outcomes=collections.Counter()
    for i,reply in zip(indices,checked,strict=True):
        c=drafts[i]
        require(type(reply) is dict and reply.keys()=={'main','practice'})
        inside=all(rows[j]['practice'] for j in c['refs'])
        require((reply['practice'] is not None)==inside)
        big=interpret(reply['main'],c)
        small=interpret(reply['practice'],c) if inside else None
        history[i].update(review=reply,main=big,practice=small)
        report['small_checked']+=int(inside)
        report['sizes_differ']+=int(inside and small!=big)
        if big not in ('ok','absence_pending'):
            statuses[i]='main_'+big
        elif inside and small!=big:
            # Quarantine the entire proposal. Never turn a practice conflict
            # into a new hidden observation in this check.
            statuses[i]='both_'+str(small)
        else:
            status=reference(c)
            if status!='ok':
                statuses[i]=status
                continue
            statuses[i]=big
            ok={k:v for k,v in c.items() if k!='requests'}
            eligible.append(dict(ok,small=inside))
    require(len(history)==len(statuses)==len(drafts))
    for row,s in zip(history,statuses,strict=True):
        require(s!='pending')
        row['decision']=s
        outcomes[s]+=1
    require(sum(outcomes.values())==len(drafts) and
            len(eligible)==outcomes['ok']+outcomes['absence_pending'])
    report['outcomes']=dict(outcomes)
    report['written_by_op']=dict(collections.Counter(c['op'] for c in drafts))
    report['accepted_by_op']=dict(collections.Counter(c['op'] for c in eligible))
    report['locators']=dict(collections.Counter(c['loc'][0] for c in eligible))
    return eligible,history,report
