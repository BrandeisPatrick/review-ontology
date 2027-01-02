"""Only the trusted controller reads previous private bindings."""
import json
from collections import Counter

from date_gate import require
import service_once
import prior_scope
import ledger_once
import history
import control
from evidence import crosswalk, SOURCE, IDENTITY, CAUTION

STAMP='15fbdf4898bf8ac1a118ceb48b76e479f3f451e7'
LAST='0ca238e8567c7a75693e3d68ea9fa7fbe6085a5798b8bb818e385b6e581f9104'
MARKS=prior_scope.MARKS+(LAST,)
EXCLUDE=SOURCE | IDENTITY | (CAUTION-{'earlier_history'})


def histories():
    indices=prior_scope.verified()
    report=service_once.sealed()
    require(report['commit']==STAMP and report['index']['report.json']['sha256']==LAST)
    return indices+[report['index']]


def load_choices(rows,indices):
    data=prior_scope.contents(service_once.HISTORY,indices[5],'drafts.json')
    require(data['source']==control.digest(control.encode(rows)) and data['parents']==indices[:5])
    picks=dict(data['choices'])
    require(len(picks)==len(data['choices'])==1002 and sum(bool(x) for x in picks.values())==449)
    require(set(picks)=={i for i,r in enumerate(rows)
                         if r['source'] in {'contracts_register','find_a_tender','contracts_finder'}})
    return picks


def existing(rows,keys,indices):
    old=history.proposals(rows,keys,indices[:4])
    bank=prior_scope.contents(service_once.HISTORY,indices[5],'validation.json')
    require(bank['source']==control.digest(control.encode(rows)) and
            bank['proposal']==indices[5]['drafts.json'])
    retained=[]
    attrs=[]
    for c,x,level,details in zip(old,bank['bindings'],bank['levels'],bank['properties'],strict=True):
        require(c['origin']==x['origin'])
        if level['last_level']!=3:
            continue
        require(details['open_period'] is False)
        retained.append(dict(op=c['op'],refs=c['refs'],small=c['small'],
                             described=x['service']=='available'))
        attrs.append(details)
    require(len(retained)==2201 and len({c['refs'][0] for c in retained if c['described']})==82)
    return retained,attrs


def source_risks(private,rows,keys,indices,dates,picks):
    # Reuse existing row findings. Extend the fixed comparisons only to
    # register rows needing an assessment for this particular purpose.
    data=prior_scope.contents(ledger_once.HISTORY,indices[4],'drafts.json')
    validation=prior_scope.contents(ledger_once.HISTORY,indices[4],'validation.json')
    require(data['parents']==indices[:4])
    require(data['source']==validation['source']==control.digest(control.encode(rows)))
    require(validation['proposal']==indices[4]['drafts.json'])
    fields=data['readings']
    alias=prior_scope.former_conflicts(fields,keys)
    firms,seal=history.registry(private,keys)
    require(seal==validation['reference'])
    sites={j for j,x in dates.items() if x['eligible'] and picks[j] and rows[j]['flags']==0}
    flags={j:set() for j in sites}
    counts=Counter()
    for size in ('main','practice'):
        applicable=sorted(sites) if size=='main' else sorted(j for j in sites if rows[j]['practice'])
        checked=dict(validation['views'][size])
        view=[j for j,r in enumerate(rows) if size=='main' or r['practice']]
        inspect=crosswalk(rows,keys,fields,firms,view)
        for j in applicable:
            require(fields[j]['basis']==dates[j]['dates'][0])
            if j in checked:
                counts[size+'_prior']+=1
                trouble=set(checked[j])
            else:
                counts[size+'_additional']+=1
                trouble=inspect(j)
            require(trouble<=SOURCE|IDENTITY|CAUTION)
            flags[j].update(trouble)
    for j in sites & alias:
        flags[j].add('other_former')
    return flags,dict(counts),seal
