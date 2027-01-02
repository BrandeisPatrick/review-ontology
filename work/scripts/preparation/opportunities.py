"""Construct internal-only opportunities. The public output is aggregate counts."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations

from positions import QUOTAS, require

MODES = ('reference', 'visible', 'numeric')
NOTICE = {'contracts_finder','find_a_tender'}
START = NOTICE | {'contracts_register'}


@dataclass(frozen=True, repr=False)
class Entry:
    ordinal: int
    practice: bool
    source: str
    firm: int | None
    party: str
    start: str
    prose: bool
    quantity: bool
    year: int | None
    pence: int | None
    formed: str
    usable: bool
    target: bool
    anchor: bool


def project(rows, keys, parsed, near, edited):
    """Pseudonymize in memory and index collisions before applying exclusions."""
    require(len(rows)==len(keys)==len(parsed))
    require(len({row['id'] for row in rows}) == len(rows))
    party = defaultdict(set)
    dates, years, starts = Counter(), Counter(), Counter()
    identity, firms = [], {}
    for row, key, f in zip(rows, keys, parsed, strict=True):
        require(key['id'] == row['id'])
        numbers = key['company_numbers']
        require(len(numbers)==len(set(numbers)))
        clear = (len(numbers)==1 and key['suppliers_named']==1
                 and key['all_linked'] is True and not key['doubtful'])
        ids = [firms.setdefault(n,len(firms)) for n in numbers]
        firm = ids[0] if clear else None
        identity.append(firm)
        if f['party']:
            party[f['party']].add(firm)
        if f['start']:
            starts[f['start']] += 1
        for index in ids:
            if row['source']=='company_register':
                dates[index] += 1
            if row['source']=='payments':
                years[index,f['year']] += 1
    counts = Counter()
    output = []
    for j,(r,k,f,n) in enumerate(zip(rows,keys,parsed,identity,strict=True)):
        conflict = bool(f['party']) and (len(party[f['party']])!=1 or None in party[f['party']])
        flags = dict(not_single_clear=n is None, name_only=bool(k['linked_by_same_name']),
                     edited=r['id'] in edited, near=r['id'] in near,
                     party_unparsed=not f['party'], ambiguous_party=conflict,
                     doubtful=bool(k['doubtful']))
        ok = not any(flags.values())
        anchor = bool(f['start']) and starts[f['start']]==1 and r['source'] in START
        formation = r['source']=='company_register' and bool(f['formed']) and dates[n]==1
        payment = (r['source']=='payments' and f['year'] is not None and f['pence'] is not None
                   and years[n,f['year']]==1 and not years[n,None])
        target = formation or payment
        counts.update({key:int(value) for key,value in flags.items()})
        counts.update(usable=int(ok), excluded=int(not ok), unique_anchors=int(ok and anchor),
                      notice_passage=int(ok and anchor and f['prose']),
                      notice_quantity=int(ok and anchor and f['quantity']),
                      payment_targets=int(ok and payment), formation_targets=int(ok and formation),
                      repeated_start=int(bool(f['start']) and not anchor))
        output.append(Entry(j,r['set']=='practice',r['source'],n,**f,
                            usable=ok,anchor=anchor,target=target))
    require(counts['usable']+counts['excluded']==len(rows))
    return tuple(output), dict(counts)


def combinations_for_firm(records, mode):
    """No claim that a unique start or matching name verifies a question."""
    require(mode in MODES)
    variants = defaultdict(list)
    for e in records:
        variants[None if mode=='reference' else e.party].append(e)
    for group in variants.values():
        anchors = [e for e in group if e.anchor]
        targets = [e for e in group if e.target]
        for e in group:
            yield 'missing', (e.ordinal,)
        for e in targets:
            yield 'field', (e.ordinal,)
        for e in anchors:
            if e.source in NOTICE and e.prose and (mode!='numeric' or e.quantity):
                yield 'prose', (e.ordinal,)
            for t in targets:
                yield 'two', (e.ordinal,t.ordinal)
        for a,b in combinations(targets,2):
            if a.year is not None and b.year is not None:
                total = abs(a.pence + b.pence)
                if not total or min(abs(a.pence),abs(b.pence))*100 <= total or a.year==b.year:
                    continue
                yield 'collection', (a.ordinal,b.ordinal)
            elif a.year is None and b.year is None:
                continue
            for e in anchors:
                yield 'longer', (e.ordinal,a.ordinal,b.ordinal)


def profiles(entries, mode):
    """Keep one private witness per feasible package per firm, in memory only."""
    require(mode in MODES)
    result = defaultdict(dict)
    counts = dict.fromkeys(QUOTAS,0)
    for side in ('practice','hidden'):
        table = defaultdict(list)
        for e in entries:
            if e.usable and (side=='hidden' or e.practice):
                require(e.firm is not None)
                table[e.firm].append(e)
        for firm,batch in table.items():
            choices = defaultdict(list)
            for kind, bundle in combinations_for_firm(batch,mode):
                choices[kind].append(bundle)
            for k,rows in choices.items():
                counts[side,k] += 1
                result[firm][side,(k,)] = (rows[0],)
            if side=='practice':
                continue
            for left in sorted(choices):
                for right in sorted(choices):
                    if left>right:
                        continue
                    example = next(((a,b) for a in choices[left] for b in choices[right]
                                    if set(a).isdisjoint(b)),None)
                    if example:
                        result[firm][side,(left,right)] = example
    return dict(result), counts
