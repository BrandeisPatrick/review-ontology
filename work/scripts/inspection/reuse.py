"""A structural existence check after a two-slot diagnostic shortfall.

No record contents, supplier IDs, slot assignments or question text may
be returned or retained. Only a complete, expanded witness is informative.
"""
import collections
import json
import os
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import capacity
from records import ensure

PAIR=('hidden','pair')
SINGLES=(('hidden','prose'),('hidden','two'))


def triples(rows,keys,near,changed):
    """For each suitable firm find a notice and a disjoint two-source pair."""
    excluded=set(changed)|{x for group in near for x in group['ids']}
    seen=collections.defaultdict(dict)
    for row,key in zip(rows,keys):
        rid=row['id']
        if (rid in excluded or key['suppliers_named']!=1 or not key['all_linked']
                or key['linked_by_same_name'] or key['doubtful'] or len(key['company_numbers'])!=1):
            continue
        supplier=key['company_numbers'][0]
        seen[supplier][rid]=row['source']
    answer={}
    for firm,items in seen.items():
        for notice in items:
            if items[notice] not in capacity.NOTICES:
                continue
            # A repeated notice source is allowed only on a different row.
            rest={kind:rid for rid,kind in items.items() if rid!=notice}
            if len(rest)<2 or not rest.keys()&capacity.ANCHORS:
                continue
            anchor=min(rest.keys()&capacity.ANCHORS)
            other=min(rest.keys()-{anchor})
            a,b=rest[anchor],rest[other]
            ensure(len({notice,a,b})==3 and items[a]!=items[b] and
                   items[a] in capacity.ANCHORS,'invalid distinct triple')
            answer[firm]=(notice,a,b)
            break
    return answer


def verify_expansion(owners,eligible,pairs):
    totals=collections.Counter()
    used={s:collections.Counter() for s in capacity.MIX}
    linked=set()
    rowset=set()
    for firm,(group,_) in owners.items():
        units=SINGLES if group==PAIR else (group,)
        if group==PAIR:
            triple=pairs[firm]
            ensure(len(set(triple))==3 and not rowset.intersection(triple),'shared pair records')
            rowset.update(triple)
        for unit in units:
            ensure(firm in eligible[unit],'incorrect expanded role')
            totals[unit]+=1
            used[unit[0]][firm]+=1
            if unit[0]=='hidden' and unit[1] in ('two','longer'):
                linked.add(firm)
    ensure(dict(totals)==capacity.DEMAND and sum(totals.values())==260,'changed quota')
    ensure(not used['practice'].keys()&used['hidden'].keys(),'supplier overlap')
    ensure(max(used['practice'].values())==1 and max(used['hidden'].values())==2
           and sum(n==2 for n in used['hidden'].values())==2 and len(linked)==95,
           'incorrect anchor coverage')


def followup(rows,keys,near,changed):
    from reuse_check import independently
    baseline=capacity.diagnostic(rows,keys,near,changed)
    original=baseline['cautious_sources']
    ensure(original['matched']==258 and original['joint_bottleneck']['demand']==159
           and original['joint_bottleneck']['available']==157,'changed diagnostic')
    allowed=capacity.pool(rows,keys,near,changed,cautious=True,distinct_sources=True)
    pairs=triples(rows,keys,near,changed)
    ensure(pairs.keys()<=allowed[SINGLES[0]]&allowed[SINGLES[1]],'invalid pair pool')
    allowed[PAIR]=set(pairs)
    demands=dict(capacity.DEMAND)
    for unit in SINGLES:
        demands[unit]-=2
    demands[PAIR]=2
    ensure(len(demands)==13 and sum(demands.values())==258,'invalid composite demand')
    checked=[]
    def verify(owners):
        verify_expansion(owners,allowed,pairs)
        checked.append(True)
    total,witness=capacity.maximum(allowed,demands,verify_complete=verify)
    counts,other=independently(rows,keys,near,changed,capacity.MIX,expected_pairs=set(pairs))
    ensure(other==total and counts=={g:len(v) for g,v in allowed.items()},'independent mismatch')
    ensure(checked==([True] if total==258 else []),'missing expansion')
    return dict(composite_candidates=len(pairs),distinct_matched=total,
                expanded_verified=bool(checked),covered_slots=260 if checked else None,
                joint_bottleneck=witness)


if __name__=='__main__':
    try:
        ensure(sys.argv[1:]==['--counts'],'explicit invocation required')
        os.umask(0o077)
        print(json.dumps(capacity.inspect(analysis=followup),sort_keys=True))
    except Exception as error:
        import traceback
        marks=[x.lineno for x in traceback.extract_tb(error.__traceback__)][-3:]
        sys.exit('HOLD local follow-up '+type(error).__name__+' '+str(marks))
