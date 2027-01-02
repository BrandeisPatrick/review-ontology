"""Controller-only template binding. One deterministic option, never a roster."""
from collections import Counter
import re

from service_gate import require, groups_ok, NAMES, REGISTER
from prior_inputs import OPS, PROSE
from evidence import core
import wording
from admission import supplier_words, contains, normalized_day, label, field, literal, fy, party

MONEY={'paid','supplier_spend','supplier_pair','supplier_total','fiscal_total','age','absent_year'}
TOPIC=('first','second')
CODES={'single':{'source','window','first'},'pair':{'source','window','first','second'}}
QUARTERS=('','first','second','third','fourth')
PARAM=re.compile(r'\{([a-z]+)\}')


def render(s,parts):
    require(set(PARAM.findall(s))==set(parts))
    return PARAM.sub(lambda m:parts[m[1]],s)


def pattern(s,tags):
    require(type(s) is str and 15<=len(s)<=380 and
            sorted(PARAM.findall(s))==sorted(tags) and not re.search(r'[0-9]',s))
    require(wording.safe(PARAM.sub('label',s)))


def check_topics(topics):
    require(type(topics) is list and 120<=len(topics)<=350)
    groups=[]
    labels=[]
    for item in topics:
        require(type(item) is dict and item.keys()=={'label','terms'})
        tag=item['label']
        terms=item['terms']
        require(type(tag) is str and 2<=len(tag)<=65 and re.fullmatch('[a-z]+(?: [a-z]+){0,6}',tag))
        require(type(terms) is list and 2<=len(terms)<=15 and all(2<=len(t)<=65 for t in terms))
        labels.append(tag)
        groups.append(terms)
    groups_ok(groups)
    require(len(labels)==len(set(labels)) and set(labels).isdisjoint(t for g in groups for t in g))
    return labels,groups


def check_patterns(data):
    require(type(data) is dict and data.keys()=={'single','pair','requests','scope'})
    require(type(data['requests']) is dict and data['requests'].keys()==OPS)
    for name,seq in dict(single=data['single'],pair=data['pair'],**data['requests']).items():
        require(type(seq) is list and len(seq)==3)
        for p in seq:
            pattern(p,CODES[name] if name in CODES else wording.fields(name)-{'start'})
            if name in MONEY:
                require(all(literal(p,t) for t in ('Trafford Council','GBP','net','summaries')))
        require(len({wording.norm(p) for p in seq})==3)
    pattern(data['scope'],set())
    require(all(literal(data['scope'],t) for t in
                ('Trafford Council','net','summaries','credits','contract','zero')))


def choice(options,small):
    # Require at least one dated competitor on the same platform in the
    # window. A pair must still need both topics in the smaller view.
    def usable(items):
        return {(y,q,tuple(g)):(y,q,g,count,unknown,b,t)
                for y,q,g,count,unknown,b,t in items if count>=2}
    possible=usable(options)
    if small is not None:
        smaller=usable(small)
        possible={k:v for k,v in possible.items() if k in smaller}
        for k,v in possible.items():
            second=smaller[k]
            require(v[3]>=second[3] and v[4]>=second[4] and v[5:]==second[5:])
    def rank(c):
        year,quarter,topics,count,unknown,body,title=c
        # Prefer a broad time window, fewer concepts, body support, fixed order.
        return (bool(quarter),len(topics),-body,topics)
    return min(possible.values(),key=rank,default=None)


def window(row,y,q):
    reg=row['source']==REGISTER
    val=normalized_day(field(row,'Start date' if reg else 'Published'))
    require(val and int(val[:4])==y and (not q or (int(val[5:7])-1)//3+1==q))
    return (('starting in ' if reg else 'published in ')+
            (('the '+QUARTERS[q]+' quarter of ') if q else '')+str(y))


def scope(rows,c,patterns):
    if c['op'] not in MONEY:
        return 'na',[]
    base=c['base']
    require(len(base)==3 and all(type(q) is str for q in base))
    parts=[label(fy(rows[j])) for j in c['refs'] if rows[j]['source']=='payments']
    if c['op']=='absent_year':
        parts.append(label(c['year']))
    require(parts)
    versions=[text+' '+patterns['scope'] for text in base]
    if len({wording.norm(q) for q in versions})!=3:
        return 'scope_hold',versions
    ok=all(len(q)<=1700 and wording.safe(q) and all(literal(q,x) for x in parts)
           for q in versions)
    if not ok:
        return 'scope_hold',versions
    return 'attached',versions


def service(rows,c,pick,labels,templates):
    if c['op'] not in OPS:
        return 'outside',[],False
    if pick is None:
        return 'no_service_start',[],False
    y,q,group,n,unknown,b,t=pick
    row=rows[c['refs'][0]]
    title=field(row,'Contract' if row['source']==REGISTER else 'Title')
    require(title and len(group) in (1,2) and n>=2)
    spec='pair' if len(group)==2 else 'single'
    args=dict(source='the '+NAMES[REGISTER] if row['source']==REGISTER else NAMES[row['source']],
              window=window(row,y,q))
    args.update({name:labels[idx] for name,idx in zip(TOPIC,group)})
    starts=[render(text,args) for text in templates[spec]]
    body=c['material']
    require(body and len(starts)==3 and body['origin']==c['origin'])
    if not all(wording.safe(v) for v in body['args'].values()):
        return 'unsafe_cue',[],False
    forms=templates['requests'][c['op']]
    posts=[render(f,body['args']) for f in forms]
    candidate=[one+' '+two for one,two in zip(starts,posts,strict=True)]
    if c['op'] in MONEY:
        candidate=[v+' '+templates['scope'] for v in candidate]
    tokens=wording.norm(title)
    require(tokens)
    overlap=any(contains(wording.norm(text),tokens[i:i+2])
                for text in candidate for i in range(len(tokens)-1))
    names=wording.aliases(rows,c['refs'])
    names.update(core(name) for name in list(names))
    if not names or not all(names):
        return 'party',candidate,overlap
    def disposition():
        if len({wording.norm(v) for v in candidate})!=3:
            return 'variants'
        for text in candidate:
            if len(text)>1700 or not wording.safe(text):
                return 'unsafe'
            if any(not literal(text,x) for x in [*args.values(),*body['args'].values()]):
                return 'binding'
            normalized=wording.norm(text)
            if contains(normalized,tokens) or set(tokens)<=set(normalized):
                return 'title'
            if any(contains(supplier_words(text),name) for name in names):
                return 'party'
            if wording.cues(text,body['answer'],c['op']):
                return 'answer'
        return 'available'
    return disposition(),candidate,overlap


def select(rows,results):
    choices={j:choice(options,results['small'].get(j)) for j,options in results['main'].items()}
    require(set(results['small'])=={j for j in choices if rows[j]['practice']})
    return choices


def bind(rows,claims,choices,labels,templates):
    logs=[]
    for c in claims:
        j=c['refs'][0]
        pick=choices.get(j) if c['op'] in OPS else None
        status,requests,overlap=service(rows,c,pick,labels,templates)
        reason,base=scope(rows,c,templates)
        logs.append(dict(origin=c['origin'],scope=reason,qualified=base,
                         choice=pick,service=status,requests=requests,overlap=overlap))
    which=[i for i,x in enumerate(logs) if x['service']=='available']
    return logs,dict(dispositions=dict(Counter(x['service'] for x in logs)),
        qualified=dict(Counter(x['scope'] for x in logs)),
        choices=sum(v is not None for v in choices.values()),
        offered=len(which),start_rows=len({claims[i]['refs'][0] for i in which}),
        scope_and_service=sum(logs[i]['scope']=='attached' for i in which),
        overlapping_pairs=sum(logs[i]['overlap'] for i in which))
