"""Read-only bindings from the completed local ledgers. No role replay."""
import json

from service_gate import require
import ledger_once as audit
from history import histories, MARKS as EARLIER, proposals
import prior_inputs as prior
import control
import dispatch
from admission import supplier_words

STAMP='a7764c6dd2b21118324d64e5c1c633d2c57af311'
REPORT='e6ff5e907b7df129dbf14830ce7bd7b3bbffe92e25945830c8cbe7368edc5580'
MARKS=EARLIER+(REPORT,)


def verified():
    idx=histories()
    info=audit.sealed()
    require(info['commit']==STAMP and info['index']['report.json']['sha256']==REPORT)
    return idx+[info['index']]


def contents(folder,index,filename):
    raw=control.source.local.read_local(folder/filename,134217728)
    require(control.digest(raw)==index[filename])
    return json.loads(raw)


def former_conflicts(fields,keys):
    # Former names that never appeared among primary supplier fields can
    # point to a second firm. A missing key also makes the match uncertain.
    owners={}
    for item,k in zip(fields,keys,strict=True):
        for term,until in item['former']:
            name=supplier_words(term)
            if not name:
                continue
            dubious=k['doubtful'] or k['linked_by_same_name'] or not k['all_linked']
            ns=k['company_numbers']
            owners.setdefault(name,set()).update(ns if len(ns)==1 and not dubious else [None])
    relevant=set()
    for j,(item,k) in enumerate(zip(fields,keys,strict=True)):
        for term in item['parties']+item['also']:
            if owners.get(supplier_words(term),set())-set(k['company_numbers']):
                relevant.add(j)
    return relevant


def project(rows,keys,indices):
    claims=proposals(rows,keys,indices[:4])
    public=control.digest(control.encode(rows))
    recorded=contents(audit.HISTORY,indices[4],'drafts.json')
    validation=contents(audit.HISTORY,indices[4],'validation.json')
    require(recorded['parents']==indices[:4] and recorded['source']==validation['source']==public)
    require(validation['proposal']==indices[4]['drafts.json'])
    require(len(recorded['readings'])==len(rows) and len(validation['checks'])==len(claims))
    old_aliases=former_conflicts(recorded['readings'],keys)
    for c,v in zip(claims,validation['checks'],strict=True):
        require(c['origin']==v['origin'])
        require(v['all']==sorted(set(v['main'])|set(v['practice'] or ())))
        c['flags']=set(v['all'])
        c['extra_alias']=not old_aliases.isdisjoint(c['refs'])
    _,_,_,labels,_=dispatch.inputs()
    cursor=0
    for n,(module,_,_,offered,retained) in enumerate(prior.HISTORY):
        source=contents(module.HISTORY,indices[n],'drafts.json')['ordered_proposals']
        decisions=contents(module.HISTORY,indices[n],'validation.json')['ordered_decisions']
        require(len(source)==len(decisions)==offered)
        plain,values=prior.components(rows,n,source,decisions,labels)
        require(len(plain)==retained)
        for k,x in enumerate(plain):
            claim=claims[cursor]
            require(all(claim[name]==v for name,v in x.items()))
            seq,idx=claim['origin']
            require(seq==n)
            original=source[idx]
            require(original['op']==claim['op'] and original['refs']==claim['refs'])
            claim['base']=original['requests']
            claim['material']=values.get(k)
            if claim['material'] is not None:
                require(claim['material']['origin']==claim['origin'])
            cursor+=1
    require(cursor==3626)
    return claims
