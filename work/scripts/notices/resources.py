"""Prior receipts read only for checksummed resource projections. No writer access."""
import json
from collections import Counter

from notice_view import MOTIFS, require, clue
import dispatch
import control
import pool
from admission import field, text, words, unsafe, normalized_day, literal, contains

SECOND='89309e99c6b52f47ece7261ac02f50f836c18c38'
CHAIN='8998e3142eb5c45b5d9990ae7c0c9575e60709c65b459babc07791ba88c5a8c0'


def previous(rows,keys):
    prior,held=pool.prior_bundles(rows,keys)
    check=dispatch.sealed()
    require(check['commit']==SECOND and check['index']['report.json']['sha256']==CHAIN)

    def read(name):
        raw=control.source.local.read_local(dispatch.HISTORY/name,134217728)
        require(control.digest(raw)==check['index'][name])
        return json.loads(raw)

    items=read('drafts.json')
    resolutions=read('validation.json')
    require(items['source']==resolutions['source']==control.digest(control.encode(rows)))
    require(items['keys']==control.digest(control.encode(keys)))
    require(items['parent_report']==pool.INDEX)
    require(resolutions['proposal']==check['index']['drafts.json'])
    recent=[]
    for item,record in zip(items['ordered_proposals'],resolutions['ordered_decisions'],strict=True):
        if item['op']=='term':
            held.add(item['refs'][0])
        if record['decision']=='ok':
            refs=item['refs']
            small=all(rows[i]['practice'] for i in refs)
            require((record['practice'] is not None)==small)
            recent.append(dict(op=item['op'],refs=refs,small=small))
    require(len(items['ordered_proposals'])==599 and
            Counter(x['op'] for x in recent)=={'age':564,'term':19})
    require(len({v['refs'][0] for v in recent if v['op']=='term'})==17)
    require(len(held)>=35)
    return prior+recent,held


def norm(s):
    return words(s.replace('&',' and '))


def assess(rows,d,held,labels):
    require(type(d) is dict and d.keys()=={'op','refs','loc','cue','answer','requests'})
    op,refs,cue=d['op'],d['refs'],d['cue']
    require(op in MOTIFS and clue(op,cue,len(labels)))
    require(type(refs) is list and len(refs)==1 and type(refs[0]) is int and 0<=refs[0]<len(rows))
    require(text(d['loc']) and text(d['answer']) and len(d['answer'])<=120)
    requests=d['requests']
    require(type(requests) is list and len(requests)==3 and
            all(type(q) is str and 0<len(q)<=1200 for q in requests))
    row=rows[refs[0]]
    if refs[0] in held:
        return 'earlier_notice'
    if not row['firm'] or row['flags']:
        return 'scope'
    platform={'contracts_finder':'Contracts Finder','find_a_tender':'Find a Tender'}.get(row['source'])
    if not platform or d['loc']!=field(row,'Title') or unsafe(d['loc']):
        return 'locator'
    day=field(row,'Published')
    if not normalized_day(day) or not field(row,'Awarded to'):
        return 'locator'
    if any(not text(q) or unsafe(q) for q in requests) or len({norm(q) for q in requests})!=3:
        return 'wording'
    answer=d['answer']
    a=norm(answer)
    tokens=norm(row['text'])
    if (not a or unsafe(answer) or answer not in row['text'] or
            sum(tokens[i:i+len(a)]==a for i in range(len(tokens)-len(a)+1))!=1):
        return 'term'
    hint=labels[cue] if op=='continuation' else cue
    for q in requests:
        if not all(literal(q,t) for t in (d['loc'],day,platform)):
            return 'binding'
        if not literal(q.casefold(),hint.casefold()):
            return 'binding'
        if contains(norm(q),a):
            return 'answer_cue'
    return 'pending'


def prepare(rows,drafts,held,labels):
    signatures=set()
    states=[]
    routes=[]
    claims=[]
    for i,d in enumerate(drafts):
        state=assess(rows,d,held,labels)
        signature=(d['op'],d['refs'][0],d['cue'])
        require(signature not in signatures)
        signatures.add(signature)
        states.append(state)
        if state=='pending':
            routes.append(i)
            claims.append({k:d[k] for k in ('op','refs','loc','cue')})
    return states,routes,claims


def review(rows,keys,drafts,pre,results,held):
    accepted,audits,info=pool.check(rows,keys,drafts,pre,results)
    require(all(x['op'] in MOTIFS and x['refs'][0] not in held for x in accepted))
    def count(values):
        return len({d['refs'][0] for d in values})
    info['distinct_offered']=count(drafts)
    info['distinct_previous']=len(held)
    info['distinct_new']=count(accepted)
    info['new_by_operation']={op:count(c for c in accepted if c['op']==op)
                              for op in sorted(MOTIFS)}
    info['distinct_practice_new']=count(c for c in accepted if c['small'])
    return accepted,audits,info
