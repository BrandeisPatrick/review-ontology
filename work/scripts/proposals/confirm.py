"""Independent capacity proof for the trusted process, after source checks.

Uses only operation, references and scope. The caller retains responsibility
for source meaning, eligibility at both sizes, and the separate proof checks.
"""
from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement
from numbers import Integral

from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix


# Independent transcription: field, prose, two, longer, collection, missing.
_LIMITS = (8, 10, 16, 8, 8, 10, 25, 30, 65, 30, 20, 30)
_COMPANY = ('company_register',)
_PAY = ('payments',)
_NOTICE = ('contracts_finder', 'find_a_tender')
_START = _NOTICE + ('contracts_register',)
_ROLES = {
    'formed': (0, _COMPANY),
    'paid': (0, _PAY),
    'passage': (1, _NOTICE),
    'supplier_date': (2, _START, _COMPANY),
    'supplier_spend': (2, _START, _PAY),
    'supplier_pair': (3, _START, _COMPANY, _PAY),
    'supplier_total': (3, _START, _PAY, _PAY),
    'fiscal_total': (4, _PAY, _PAY),
    'absent_year': (5, _COMPANY),
    'term': (1, _NOTICE),
    'continuation': (1, _NOTICE),
    'expansion': (1, _NOTICE),
    'named': (1, _NOTICE),
    'age': (2, _COMPANY, _PAY),
}


def _check(ok):
    if not ok:
        raise ValueError


def _integer(value):
    return isinstance(value, Integral) and not isinstance(value, bool)


def _contribution(rows, claim):
    kind, *roles = _ROLES[claim['op']]
    refs, small = claim['refs'], claim['small']
    _check(type(small) is bool and type(refs) is list and len(refs) == len(roles))
    _check(all(_integer(i) and 0 <= i < len(rows) for i in refs))
    _check(len(set(refs)) == len(refs))
    firm = rows[refs[0]]['firm']
    for i, allowed in zip(refs, roles, strict=True):
        row = rows[i]
        _check(_integer(row['firm']) and row['firm'] == firm and firm > 0)
        _check(_integer(row['flags']) and row['flags'] == 0 and row['source'] in allowed)
        _check(type(row['practice']) is bool and (not small or row['practice']))
    tokens = frozenset([('absence', firm)] if kind == 5 else refs)
    return firm, kind, tokens, small


def _witness(entries, selected, floor, maximum):
    used, tokens, linked = set(), set(), set()
    counts, sides, hidden = Counter(), {}, Counter()
    for side, i in selected:
        _check(side in ('practice', 'hidden') and _integer(i) and 0 <= i < len(entries))
        _check(i not in used)
        used.add(i)
        firm, kind, contribution, small = entries[i]
        _check(sides.setdefault(firm, side) == side and tokens.isdisjoint(contribution))
        tokens.update(contribution)
        if side == 'hidden':
            hidden[firm] += 1
            _check(hidden[firm] <= 2)
            if kind in (2, 3):
                linked.add(firm)
            kind += 6
        else:
            _check(small)
        counts[kind] += 1
        _check(counts[kind] <= _LIMITS[kind])
    _check(len(used) == maximum and len(linked) >= floor)


def _linked(entries):
    # The four cuts of a flow through two slot types to unit-capacity firms.
    two = {f for f, k, _, _ in entries if k == 2}
    longer = {f for f, k, _, _ in entries if k == 3}
    a, b = _LIMITS[8:10]
    return min(a + b, len(two | longer), a + len(longer), b + len(two))


def _subsets(tokens):
    for n in range(1, len(tokens) + 1):
        for group in combinations(tokens, n):
            yield frozenset(group), (-1) ** n


def _profiles(groups):
    """All feasible hidden category multisets for one firm, with no row reuse."""
    kinds = sorted(groups)
    singles = [(k,) for k in kinds]
    # Count compatible partners by inclusion-exclusion over at most 3 tokens.
    # This avoids a quadratic join between two large sets of variants.
    counts = {k: Counter(t for item in groups[k] for t, _ in _subsets(item)) for k in kinds}
    for a, b in combinations_with_replacement(kinds, 2):
        for left in groups[a]:
            partners = len(groups[b]) + sum(s * counts[b][t] for t, s in _subsets(left))
            if partners:
                singles.append((a, b))
                break
    return tuple(singles)


def _optimal(entries, floor):
    if not entries:
        return 0
    # Equal category and token set are interchangeable within each size.
    # An item eligible for practice is also a hidden candidate.
    pool = defaultdict(lambda: defaultdict(set))
    practice = defaultdict(dict)
    for firm, k, tokens, small in entries:
        pool[firm][k].add(tokens)
        if small:
            practice[firm][k, tokens] = None

    # Rows 0..11 count quotas. Row 12 counts hidden firms with any link.
    low = [0] * 12 + [floor]
    high = list(_LIMITS) + [len(pool)]
    costs, bounds, rr, cc, vv = [], [], [], [], []

    def constraint(limit):
        low.append(0)
        high.append(limit)
        return len(low) - 1

    def column(keys, gain, bound):
        for r, coefficient in Counter(keys).items():
            rr.append(r)
            cc.append(len(costs))
            vv.append(coefficient)
        costs.append(-gain)
        bounds.append(bound)

    def hidden_columns(profiles, limits, multiplicity):
        for profile in profiles:
            keys = [k + 6 for k in profile]
            if 2 in profile or 3 in profile:
                keys.append(12)
            column(keys + limits, len(profile), multiplicity)

    hidden_only = Counter()
    for firm, groups in pool.items():
        profiles = _profiles(groups)
        if firm not in practice:
            hidden_only[profiles] += 1
            continue
        # Every hidden profile occupies ALL practice tokens of that firm.
        # Therefore at most one profile, or any disjoint practice subset.
        token_rows = defaultdict(lambda: constraint(1))
        for kind, tokens in practice[firm]:
            column([kind] + [token_rows[t] for t in tokens], 1, 1)
        hidden_columns(profiles, list(token_rows.values()), 1)
    for profiles, multiplicity in hidden_only.items():
        hidden_columns(profiles, [constraint(multiplicity)], multiplicity)

    matrix = csc_matrix((vv, (rr, cc)), shape=(len(low), len(costs)), dtype=float)
    result = milp(costs, integrality=1, bounds=Bounds(0, bounds),
                  constraints=LinearConstraint(matrix, low, high),
                  options={'mip_rel_gap': 0.0, 'time_limit': 180., 'disp': False})
    if not result.success or result.status != 0:
        raise RuntimeError
    best = round(-result.fun)
    if not (abs(result.fun + best) < 1e-6 and abs(result.mip_dual_bound + best) < 1e-6):
        raise RuntimeError
    return best


def verify(rows, claims, selected, floor, maximum, linked_bound):
    """Confirm a witness and both exact maxima. No evidence leaves this function."""
    try:
        _check(all(_integer(n) for n in (floor, maximum, linked_bound)))
        entries = [_contribution(rows, c) for c in claims]
        _check(_linked(entries) == linked_bound)
        _check(floor == (50 if linked_bound >= 50 else 0))
        _witness(entries, selected, floor, maximum)
        _check(_optimal(entries, floor) == maximum)
    except (KeyError, ValueError, TypeError, IndexError, OverflowError):
        raise ValueError from None
    except Exception:
        raise RuntimeError from None
    return True
