"""Independent structural check for two paired hidden slots. Counts only."""
from collections import Counter, defaultdict

if __package__:
    from .capacity_check import _maximum
else:
    from capacity_check import _maximum


_ORIGINAL = {
    'practice': dict(field=8, prose=10, two=16, longer=8, collection=8, missing=10),
    'hidden': dict(field=25, prose=30, two=65, longer=30, collection=20, missing=30),
}
_NOTICES = {'find_a_tender', 'contracts_finder'}
_ANCHORS = _NOTICES | {'contracts_register'}


def _paired(histogram):
    # Removing a notice consumes one anchor. A valid linked pair then exists
    # iff an anchor remains and some other source is still represented.
    if sum(histogram[s] for s in _ANCHORS) < 2:
        return False
    return any(len(histogram) - (histogram[s] == 1) >= 2
               for s in _NOTICES if histogram[s])


def independently(rows, keys, near, changed, mix, *, expected_pairs=None):
    """Return 13 supplier counts and the joint maximum over 258 slots.

    Inputs are verified main metadata and the original, unmodified mix.
    The optional private comparison never returns candidate identities.
    """
    if mix != _ORIGINAL or any(type(n) is not int for counts in mix.values() for n in counts.values()):
        raise ValueError('unexpected original question mix')
    demand = {(s, k): n for s, counts in mix.items() for k, n in counts.items()}
    demand['hidden', 'prose'] -= 2
    demand['hidden', 'two'] -= 2
    demand['hidden', 'pair'] = 2

    by_id = {key['id']: key for key in keys}
    if len(by_id) != len(keys) or len(rows) != len(keys) or {r['id'] for r in rows} != by_id.keys():
        raise ValueError('inconsistent row or key identities')
    skip = set(changed)
    for group in near:
        ids = set(group['ids'])
        if len(ids) < 2 or len(ids) != len(group['ids']) or not ids <= by_id.keys():
            raise ValueError('invalid near-copy references')
        skip.update(ids)

    sources = defaultdict(Counter)
    for row in rows:
        if row['set'] not in ('main only', 'practice'):
            raise ValueError('invalid record pool')
        key = by_id[row['id']]
        numbers = key['company_numbers']
        if (row['id'] in skip or key['suppliers_named'] != 1 or len(numbers) != 1
                or not key['all_linked'] or key['linked_by_same_name'] or key['doubtful']):
            continue
        firm = numbers[0]
        if not isinstance(firm, str) or not firm:
            raise ValueError('invalid firm identifier')
        sources['hidden', firm][row['source']] += 1
        if row['set'] == 'practice':
            sources['practice', firm][row['source']] += 1

    firms = {}
    pairs = set()
    masks = dict.fromkeys(demand, 0)
    for (split, firm), hist in sources.items():
        bit = 1 << firms.setdefault(firm, len(firms))
        masks[split, 'missing'] |= bit
        if hist.keys() - _NOTICES:
            masks[split, 'field'] |= bit
        if hist.keys() & _NOTICES:
            masks[split, 'prose'] |= bit
        if sum(hist.values()) >= 2:
            masks[split, 'collection'] |= bit
        if hist.keys() & _ANCHORS:
            if len(hist) >= 2:
                masks[split, 'two'] |= bit
            if len(hist) >= 3:
                masks[split, 'longer'] |= bit
        if split == 'hidden' and _paired(hist):
            masks[split, 'pair'] |= bit
            pairs.add(firm)
    if expected_pairs is not None and pairs != expected_pairs:
        raise ValueError('composite opportunity mismatch')
    counts = {group: mask.bit_count() for group, mask in masks.items()}
    # The same Hall deficiency argument now covers 2**13 group subsets.
    return counts, _maximum((n, masks[group]) for group, n in demand.items())
