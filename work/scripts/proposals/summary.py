"""Produce fixed aggregate counts. Nothing that identifies a source or a draft."""
from collections import Counter, defaultdict
from itertools import combinations
from admission import party
from fit import CATEGORY, LINKS, QUOTAS, optimize
from isolate import require
import confirm


def summarize(rows,claims):
    chosen,floor,maximum,cap=optimize(rows,claims)
    require(confirm.verify(rows,claims,chosen,floor,maximum,cap) is True)
    return describe(rows,claims,chosen,floor,maximum,cap)


def describe(rows,claims,chosen,floor,maximum,cap):
    """Count an independently verified solution without repeating optimization."""
    firms={slot:set() for slot in QUOTAS}
    bundles={slot:set() for slot in QUOTAS}
    signatures=set()
    links=defaultdict(set)
    overlaps=set()
    for c in claims:
        category=CATEGORY[c['op']]
        refs=tuple(c['refs'])
        f=rows[refs[0]]['firm']
        require(c['small']==all(rows[i]['practice'] for i in refs))
        # Targeting different gaps at a firm cannot manufacture capacity.
        ids=(f,) if category=='missing' else tuple(sorted(refs))
        for side in ('practice','hidden'):
            if side=='practice' and not c['small']:
                continue
            firms[side,category].add(f)
            bundles[side,category].add(ids)
        signatures.add((category,ids))
        if category in LINKS:
            names={party(rows[i]) for i in refs}
            links[refs].add('same' if len(names)==1 else 'variant')
        if category=='longer':
            for pair in combinations(refs,2):
                overlaps.add(tuple(sorted(pair)))

    verified_counts=Counter((s,CATEGORY[claims[i]['op']]) for s,i in chosen)
    require(maximum==sum(verified_counts.values()))
    require(all(verified_counts[key]<=limit for key,limit in QUOTAS.items()))
    n=sum(QUOTAS.values())
    if maximum==n:
        require(verified_counts==QUOTAS)
    def byside(vals):
        return {s:{k:len(vals[s,k]) for t,k in QUOTAS if s==t} for s in ('practice','hidden')}
    linked_classes=Counter()
    for values in links.values():
        require(len(values)==1)
        linked_classes.update(values)
    scope_maxima={k:len(v) for k,v in bundles.items()}
    absence_used=sum(verified_counts[s,'missing'] for s in ['practice','hidden'])
    mix={}
    for side in ('practice','hidden'):
        items=[claims[i] for s,i in chosen if s==side]
        counts=Counter(rows[c['refs'][0]]['firm'] for c in items)
        anchor=Counter(rows[c['refs'][0]]['firm'] for c in items if CATEGORY[c['op']] in LINKS)
        mix[side]=dict(quotas={k:verified_counts[s,k] for s,k in QUOTAS if s==side},
                       operations=dict(Counter(c['op'] for c in items)),
                       firms=len(counts),repeated_firms=sum(v>1 for v in counts.values()),
                       linked_firms=len(anchor),repeated_linked_firms=sum(v>1 for v in anchor.values()))
        require(sum(mix[side]['quotas'].values())==sum(mix[side]['operations'].values()))
    require(mix['hidden']['linked_firms']>=floor)
    return dict(firm_pools=byside(firms),resource_pools=byside(bundles),witness=mix,
                distinct_resources=len(signatures),linked_spelling=dict(linked_classes),
                shared_component_pairs=len(overlaps&{v for k,v in signatures if k=='two'}),
                isolated_linked_firms=cap,required_floor=floor,filled=maximum,gap=n-maximum,
                full_screen_fit=maximum==n and floor==50,
                witness_candidate_answers=maximum-absence_used,witness_unverified_absences=absence_used,
                quota_shortfall_lower_bound=sum(max(0,n0-scope_maxima[k]) for k,n0 in QUOTAS.items()))


def conditions(rows):
    return dict(records=len(rows),practice=sum(int(r['practice']) for r in rows),
                held=sum(bool(r['flags']) for r in rows),
                near=sum(bool(r['flags']&1) for r in rows),
                edited=sum(bool(r['flags']&2) for r in rows),
                unresolved_firm=sum(bool(r['flags']&4) for r in rows),
                firms=len({r['firm'] for r in rows if not r['flags']}))
