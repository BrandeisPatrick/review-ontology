"""Read-only supplier capacity diagnostic. Never materialize an allocation.

The local seal and original manifest must verify first. The only CLI output
is the aggregate count table, or a generic stop on failure. A matched supplier
is only a single possible anchor. No business claim or answer is checked.
"""
import argparse
import collections
import json
import os
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'scoring')]
import conditions
import local_source
import records
import seal_local
from records import ensure

MIX={'practice':dict(field=8,prose=10,two=16,longer=8,collection=8,missing=10),
     'hidden':dict(field=25,prose=30,two=65,longer=30,collection=20,missing=30)}
NOTICES={'contracts_finder','find_a_tender'}
ANCHORS=NOTICES|{'contracts_register'}
GROUPS=tuple((s,k) for s in MIX for k in MIX[s])
DEMAND={g:MIX[g[0]][g[1]] for g in GROUPS}


def pool(rows,keys,near,changed,*,cautious,distinct_sources):
    ensure(len(rows)==len(keys) and len({r['id'] for r in rows})==len(rows),'record inventory')
    row_ids={r['id'] for r in rows}
    excluded=set(changed)
    for group in near:
        ids=group['ids']
        ensure(len(ids)==len(set(ids))>=2 and set(ids)<=row_ids,'near-copy endpoints')
        excluded.update(ids)
    seen={s:collections.defaultdict(dict) for s in MIX}
    for r,key in zip(rows,keys):
        rid=r['id']
        ensure(key['id']==rid and r['set'] in {'practice','main only'}
               and r['source'] in records.SOURCES,'row/key mismatch')
        companies=key['company_numbers']
        ensure(len(companies)==len(set(companies)) and
               all(isinstance(n,str) and n and n==n.strip() for n in companies),'company identifier')
        if cautious and (rid in excluded or len(companies)!=1 or key['suppliers_named']!=1
                         or key['all_linked'] is not True or key['linked_by_same_name'] or key['doubtful']):
            continue
        for n in companies:
            seen['hidden'][n][rid]=r['source']
            if r['set']=='practice':
                seen['practice'][n][rid]=r['source']
    eligible={g:set() for g in GROUPS}
    for split,table in seen.items():
        for n,available in table.items():
            kinds=set(available.values())
            depth=len(kinds) if distinct_sources else len(available)
            flags={'field':bool(kinds-NOTICES),'prose':bool(kinds&NOTICES),
                   'collection':len(available)>=2,'missing':True,
                   'two':bool(kinds&ANCHORS) and depth>=2,
                   'longer':bool(kinds&ANCHORS) and depth>=3}
            for k,exists in flags.items():
                if exists:
                    eligible[split,k].add(n)
    for k in MIX['practice']:
        ensure(eligible['practice',k]<=eligible['hidden',k],'practice not nested')
    return eligible


def maximum(eligible,demands,*,verify_complete=None):
    """Unit-capacity augmenting paths plus a joint deficiency certificate."""
    ensure(set(eligible)==set(demands) and
           all(type(n) is int and n>=0 for n in demands.values()),'bad demand')
    slots=[(g,i) for g,n in demands.items() for i in range(n)]
    choices={g:tuple(sorted(ns)) for g,ns in eligible.items()}
    owners={}
    def place(slot,visited):
        for supplier in choices[slot[0]]:
            if supplier in visited:
                continue
            visited.add(supplier)
            if supplier not in owners or place(owners[supplier],visited):
                owners[supplier]=slot
                return True
        return False
    for slot in slots:
        place(slot,set())
    occupied=set(owners.values())
    ensure(len(occupied)==len(owners) and occupied<=set(slots) and
           all(n in eligible[g] for n,(g,i) in owners.items()),'invalid matching')
    # Every supplier adjacent to a reachable slot must be occupied. Include
    # those suppliers' groups until no new group can be reached.
    left={slot[0] for slot in slots if slot not in occupied}
    while True:
        right=set().union(*(eligible[g] for g in left))
        ensure(right<=owners.keys(),'augmenting path remains')
        bigger=left|{owners[n][0] for n in right}
        if left==bigger:
            break
        left=bigger
    demand=sum(demands[g] for g in left)
    ensure(demand-len(right)==len(slots)-len(owners),'invalid deficiency witness')
    if not left and verify_complete is not None:
        verify_complete(owners)
    return len(owners),dict(groups=sorted(left),demand=demand,available=len(right))


def diagnostic(rows,keys,near,changed):
    from capacity_check import independently
    ensure(conditions.MIX==MIX and sum(DEMAND.values())==260,'question mix drift')
    pools={}
    results={}
    for cautious in (False,True):
        for distinct in (False,True):
            p=pool(rows,keys,near,changed,cautious=cautious,distinct_sources=distinct)
            total,witness=maximum(p,DEMAND)
            counts={g:len(v) for g,v in p.items()}
            check,other=independently(rows,keys,near,changed,MIX,cautious=cautious,
                                      distinct_sources=distinct)
            ensure(counts==check and total==other,'independent disagreement')
            if cautious:
                ensure(all(p[g]<=pools[False,distinct][g] for g in GROUPS),'cautious scope')
            if distinct:
                ensure(all(p[g]<=pools[cautious,False][g] for g in GROUPS),'source scope')
            pools[cautious,distinct]=p
            label=('cautious' if cautious else 'broad')+'_'+('sources' if distinct else 'rows')
            results[label]=dict(matched=total,shortfall=260-total,joint_bottleneck=witness,
                                counts={s:{k:counts[s,k] for k in MIX[s]} for s in MIX})
    return results


def inspect(*,analysis=diagnostic):
    folder=seal_local.verify()
    original=local_source.original()
    def read(name):
        data=local_source.read_local(folder/name,16_000_000)
        expected=json.loads(local_source.read_local(folder/'manifest.json',65536))['files'][name]
        ensure([len(data),records.sha(data)]==expected,'incorrect local review material')
        return [json.loads(b) for b in data.splitlines()]
    raw=read('records.jsonl')
    rows=[{k:r[k] for k in ('id','source','set')} for r in raw]
    ensure(len(rows)==2717 and sum(r['set']=='practice' for r in rows)==1242
           and rows==[{k:r[k] for k in ('id','source','set')} for r in original['records.jsonl']],
           'frozen inventory changed')
    ids={r['id'] for r in rows}
    keys=original['keys/record_keys.jsonl']
    fields=('id','company_numbers','suppliers_named','all_linked','linked_by_same_name','doubtful')
    main=[{k:r[k] for k in fields} for r in keys if r['id'] in ids]
    others=[r for r in keys if r['id'] not in ids]
    ensure(len(others)==190 and {k['id'] for k in others}=={r['id'] for r in original['update_records.jsonl']},
           'update isolation')
    ensure(not {n for k in main for n in k['company_numbers']}&
           {n for k in others for n in k['company_numbers']},'update supplier overlap')
    changed={e['id'] for e in read('edits.jsonl')}
    ensure(len(changed)==9 and changed<=ids,'edited row inventory')
    result=analysis(rows,main,original['keys/near_copies.jsonl'],changed)
    ensure(seal_local.verify()==folder,'seal drift')
    return result


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--counts',action='store_true',required=True)
    p.parse_args()
    os.umask(0o077)
    print(json.dumps(inspect(),sort_keys=True))


if __name__=='__main__':
    try:
        main()
    except Exception as error:
        import traceback
        marks=[x.lineno for x in traceback.extract_tb(error.__traceback__)][-3:]
        sys.exit('HOLD capacity check '+type(error).__name__+' '+str(marks))
