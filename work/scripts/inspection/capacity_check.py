"""Independent, aggregate-only check of checkpoint 2 supplier capacity.

Call with verified main records and their keys. This module reads no files,
constructs no assignment and makes no claim about question feasibility.
"""
from collections import defaultdict


_NOTICES = {'contracts_finder', 'find_a_tender'}
_ANCHORS = _NOTICES | {'contracts_register'}
_KINDS = {'field', 'prose', 'two', 'longer', 'collection', 'missing'}


def _maximum(groups):
    """Exact matching size by Hall deficiency. Each bit represents one firm."""
    # Slots in a group have identical neighbors. Including all remaining slots
    # of a represented group increases demand without enlarging its neighborhood.
    # Thus the largest shortfall occurs among the 2**12 whole-group subsets,
    # including the empty subset. Hall's theorem with that many extra universal
    # firms proves the shortfall is both necessary and sufficient.
    subsets = [(0, 0)]
    total = 0
    for demand, mask in groups:
        total += demand
        subsets += [(n + demand, firms | mask) for n, firms in subsets]
    return total - max(n - firms.bit_count() for n, firms in subsets)


def _eligible(sources, distinct_sources):
    kinds = set()
    seen = set(sources)
    if seen:
        kinds.add('missing')
    if seen - _NOTICES:
        kinds.add('field')
    if seen & _NOTICES:
        kinds.add('prose')
    if len(sources) >= 2:
        kinds.add('collection')
    if seen & _ANCHORS:
        size = len(seen) if distinct_sources else len(sources)
        if size >= 2:
            kinds.add('two')
        if size >= 3:
            kinds.add('longer')
    return kinds


def independently(rows, keys, near, changed, mix, *, cautious, distinct_sources):
    """Return available firm counts by (split, category) and joint maximum."""
    demand = {(split, kind): n for split, counts in mix.items() for kind, n in counts.items()}
    if not set(mix) <= {'practice', 'hidden'} or any(
            kind not in _KINDS or type(n) is not int or n < 0 for (_, kind), n in demand.items()):
        raise ValueError('invalid split, category or demand')
    main = {r['id']: (r['set'], r['source']) for r in rows}
    if (len(main) != len(rows) or len(keys) != len(rows)
            or {key['id'] for key in keys} != main.keys()
            or any(label not in {'practice', 'main only'} for label, _ in main.values())):
        raise ValueError('inconsistent main rows or keys')
    excluded = set(changed)
    for group in near:
        ids = group['ids']
        if len(set(ids)) != len(ids) or len(ids) < 2 or not set(ids) <= main.keys():
            raise ValueError('inconsistent near-copy references')
        excluded.update(ids)

    by_firm = defaultdict(list)
    for key in keys:
        numbers = key['company_numbers']
        if len(set(numbers)) != len(numbers):
            raise ValueError('repeated firm in a row')
        if cautious and (key['id'] in excluded or key['suppliers_named'] != 1
                         or len(numbers) != 1 or not key['all_linked']
                         or key['linked_by_same_name'] or key['doubtful']):
            continue
        for number in numbers:
            by_firm[number].append(main[key['id']])

    masks = dict.fromkeys(demand, 0)
    for index, entries in enumerate(by_firm.values()):
        for split, counts in mix.items():
            sources = [source for label, source in entries if split == 'hidden' or label == 'practice']
            for kind in _eligible(sources, distinct_sources) & counts.keys():
                masks[split, kind] |= 1 << index
    available = {group: mask.bit_count() for group, mask in masks.items()}
    return available, _maximum((demand[group], mask) for group, mask in masks.items())
