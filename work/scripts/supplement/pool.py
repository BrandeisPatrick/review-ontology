"""Projection and audit of resource counts only. No reader receives old material."""
import json
import re
from collections import Counter
from itertools import product
from channels import require
import control as prior
from admission import (references, words, field, fy, label, literal,
                       text, unsafe, normalized_day, contains)
from summary import summarize
from fit import CATEGORY, QUOTAS


ORIGINAL='a4bf3c5adc8f95f6e7302bd815f180407c9acd9e'
INDEX='2891d7b7767564e5f35269371a830c5d59368be4065e0cd9a1675ac07689b009'


def prior_bundles(rows,keys):
    """Use private checksummed references from the closed attempt. No redraw."""
    index=prior.sealed_index()
    require(index['commit']==ORIGINAL and index['index']['report.json']['sha256']==INDEX)
    def read(name):
        raw=prior.source.local.read_local(prior.HISTORY/name,134217728)
        require(prior.digest(raw)==index['index'][name])
        return json.loads(raw)
    meta=read('drafts.json')
    ledger=read('validation.json')
    seal=prior.source.local.read_local(prior.source.local.base()/prior.source.seal_local.NAME,8192)
    require(meta['seal']==prior.digest(seal))
    require(meta['source']==ledger['source']==prior.digest(prior.encode(rows)))
    require(meta['keys']==prior.digest(prior.encode(keys)))
    require(ledger['proposal']==index['index']['drafts.json'])
    prior_pool=[]
    submitted=set()
    for draft,resolution in zip(meta['ordered_proposals'],ledger['ordered_decisions'],strict=True):
        if draft['op']=='passage':
            submitted.add(draft['refs'][0])
        if resolution['decision'] in ('ok','absence_pending'):
            refs=draft['refs']
            small=all(rows[i]['practice'] for i in refs)
            require((resolution['practice'] is not None)==small)
            prior_pool.append(dict(op=draft['op'],refs=refs,small=small))
    require(len(meta['ordered_proposals'])==3036 and len(prior_pool)==3007)
    require(sum(c['op']=='absent_year' for c in prior_pool)==314)
    require(len(submitted)==18)
    return prior_pool,submitted


def assess(rows,d,submitted,labels):
    require(type(d) is dict and d.keys()=={'op','refs','loc','group','answer','requests'})
    op,refs=d['op'],d['refs']
    require(op in ('term','age') and type(refs) is list and len(refs)==(1 if op=='term' else 2))
    require(all(type(i) is int and 0<=i<len(rows) for i in refs))
    value=d['answer']
    require(type(d['requests']) is list and len(d['requests'])==3 and
            all(type(q) is str and 0<len(q)<=1200 for q in d['requests']))
    require(type(d['loc']) is str and 0<len(d['loc'])<=1500)
    if op=='term':
        require(type(d['group']) is int and 0<=d['group']<len(labels)
                and type(value) is str and 0<len(value)<=64)
    else:
        require(d['group'] is None and len(set(refs))==2 and type(value) is list and len(value)==2
                and type(value[0]) is str and re.fullmatch(r'[0-9]{4}-(0[1-9]|1[0-2])',value[0])
                and type(value[1]) is int and value[1]>=0)
    x=rows[refs[0]]
    if op=='term' and refs[0] in submitted:
        return 'earlier_notice'
    if not x['firm'] or any(rows[q]['flags'] or rows[q]['firm']!=x['firm'] for q in refs):
        return 'scope'
    variants=d['requests']
    if (type(variants) is not list or len(variants)!=3
        or any(not text(v) or len(v)>1200 or unsafe(v) for v in variants)
        or len({words(v) for v in variants})<3):
        return 'wording'
    locator=d['loc']
    if not text(locator) or any(not literal(v,locator) for v in variants):
        return 'locator'
    answer=d['answer']
    if op=='term':
        group=d['group']
        require(type(group) is int and 0<=group<len(labels))
        if not text(answer) or unsafe(answer):
            return 'term'
        platform={'contracts_finder':'Contracts Finder','find_a_tender':'Find a Tender'}.get(x['source'])
        day=field(x,'Published')
        if not platform or locator!=field(x,'Title') or not normalized_day(day):
            return 'locator'
        for v in variants:
            if not (literal(v,day) and literal(v,platform) and literal(v.casefold(),labels[group])):
                return 'binding'
            if contains(words(v.replace('&',' and ')),words(answer.replace('&',' and '))):
                return 'answer_cue'
    else:
        require(d['group'] is None)
        y=fy(rows[refs[1]])
        if y is None or locator!=field(x,'Name'):
            return 'locator'
        if not (type(answer) is list and len(answer)==2 and type(answer[0]) is str and
                type(answer[1]) is int and answer[1]>=0):
            return 'format'
        for v in variants:
            if not literal(v,label(y)):
                return 'binding'
            # Ignore the two parts of the required fiscal-year label and
            # the zero convention, but guard literal counts elsewhere.
            stripped=v.replace(label(y),' ')
            if answer[1]==0 or literal(stripped,str(answer[1])) or literal(v,answer[0]):
                return 'answer_cue'
    return 'pending'


def prepare(rows,drafts,submitted,labels):
    unique=set()
    state=[]
    indices=[]
    stripped=[]
    for i,d in enumerate(drafts):
        status=assess(rows,d,submitted,labels)
        state.append(status)
        signature=(d['op'],tuple(d['refs']),d['group'])
        require(signature not in unique)
        unique.add(signature)
        if status=='pending':
            indices.append(i)
            stripped.append({k:d[k] for k in ('op','refs','loc','group')})
    return state,indices,stripped


def classify(r,d):
    require(type(r) is dict and r.keys()=={'answer','status'})
    a=r['answer']
    if r['status']=='ok':
        if d['op']=='age':
            require(type(a) is list and len(a)==2 and type(a[0]) is str and
                    re.fullmatch(r'[0-9]{4}-(0[1-9]|1[0-2])',a[0]) and a[0][:4]!='0000'
                    and type(a[1]) is int and a[1]>=0)
        else:
            require(text(a) and len(a)<=(120 if d['op'] in ('continuation','named','expansion') else 64))
        return 'ok' if d['answer']==a else 'disagree'
    require(r['status'] in ('role','scope','collision','locator','term','format','arithmetic','period'))
    require(a is None)
    return r['status']


def check(rows,keys,drafts,pre,results):
    state,indices,stripped=pre
    require(len(stripped)==len(indices)==len(results) and len(state)==len(drafts))
    verify=references(rows,keys)
    accepted=[]
    audits=[dict(precheck=s) for s in state]
    smaller=conflicts=0
    for i,v in zip(indices,results,strict=True):
        require(type(v) is dict and v.keys()=={'main','practice'})
        d=drafts[i]
        feasible=all(rows[j]['practice'] for j in d['refs'])
        require((v['practice'] is not None)==feasible)
        main=classify(v['main'],d)
        small=classify(v['practice'],d) if feasible else None
        audits[i].update(review=v,main=main,practice=small)
        smaller+=int(feasible)
        conflicts+=int(feasible and small!=main)
        if main!='ok':
            status='main_'+main
        elif feasible and small!='ok':
            status='small_'+small
        else:
            status=verify(d)
        if status=='ok':
            accepted.append(dict(op=d['op'],refs=d['refs'],small=feasible))
        state[i]=status
    for a,s in zip(audits,state,strict=True):
        require(s!='pending')
        a['decision']=s
    require(len(audits)==len(drafts) and state.count('ok')==len(accepted))
    report=dict(drafts=len(drafts),written=dict(Counter(d['op'] for d in drafts)),
                routed=len(results),small=smaller,different=conflicts,
                reasons=dict(Counter(state)),retained=dict(Counter(d['op'] for d in accepted)))
    return accepted,audits,report


def single_firm(sets):
    """Maximum distinct-firm matching and independent cut test over twelve groups."""
    left=[k for k,n in QUOTAS.items() for _ in range(n)]
    owners={}
    def occupy(k,visited):
        for f in sorted(sets[k]):
            if f in visited:
                continue
            visited.add(f)
            if f not in owners or occupy(owners[f],visited):
                owners[f]=k
                return True
        return False
    for k in left:
        occupy(k,set())
    shortage=0
    for bits in product((0,1),repeat=len(sets)):
        keys=[k for k,b in zip(sets,bits,strict=True) if b]
        if keys:
            shortage=max(shortage,sum(QUOTAS[k] for k in keys)-len(set().union(*(sets[k] for k in keys))))
    require(len(owners)==260-shortage)
    return len(owners)


def joint(rows,old,new):
    pools={k:set() for k in QUOTAS}
    prev_links={rows[x['refs'][0]]['firm'] for x in old if CATEGORY[x['op']] in ('two','longer')}
    new_links={rows[x['refs'][0]]['firm'] for x in new if x['op']=='age'}
    for d in old+new:
        for side in ('practice','hidden') if d['small'] else ('hidden',):
            pools[side,CATEGORY[d['op']]].add(rows[d['refs'][0]]['firm'])
    combined=summarize(rows,old+new)
    one=single_firm(pools)
    if combined['required_floor']==50 and one==260:
        require(combined['filled']==260)
    combined.update(one_firm_screen=one,additional_linked_firms=len(new_links-prev_links),
        additional_notice_rows=len({c['refs'][0] for c in new if c['op']=='term'}))
    return combined
