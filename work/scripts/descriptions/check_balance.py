"""Independent proof of the ordered balance and description optimum.

The caller authenticates source meaning, scope and the description flags.
Only ordinal references, roles and flags are needed for this check.
"""
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from math import isfinite
from numbers import Real

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

import confirm


_LIMITS = confirm._LIMITS
_FULL = sum(_LIMITS)
_FLOOR = 50
_AGES = 30
_ELIGIBLE = frozenset(('supplier_date', 'supplier_pair', 'supplier_total',
                       'supplier_spend', 'named', 'expansion', 'continuation', 'term'))
# Losing one integer unit of balance costs more than even 260 descriptions.
_WEIGHT = _FULL + 1
_TOL = 1e-6  # Solver roundoff only. All count and witness checks are exact.


def _loss(practice_age, hidden_age, described):
    return _WEIGHT * abs(65 * practice_age - 16 * hidden_age) - described


def _certify(result, costs, bounds, matrix, lower, upper):
    """Certify an integer primal and a matching bound, or fail closed."""
    if (not isinstance(result.success, (bool, np.bool_)) or not result.success or
            not confirm._integer(result.status) or result.status != 0):
        raise RuntimeError
    for value in (result.fun, result.mip_dual_bound, result.mip_gap):
        if not isinstance(value, Real) or isinstance(value, bool) or not isfinite(value):
            raise RuntimeError
    x = np.asarray(result.x)
    if x.shape != (len(costs),) or x.dtype.kind not in 'fiu' or not np.isfinite(x).all():
        raise RuntimeError
    rounded = np.rint(x)
    if (np.any(np.abs(x - rounded) >= _TOL) or
            np.any(rounded < 0) or np.any(rounded > bounds)):
        raise RuntimeError
    integers = rounded.astype(np.int64)
    counts = matrix @ integers
    if np.any(counts < lower) or np.any(counts > upper):
        raise RuntimeError
    exact = sum(c * int(n) for c, n in zip(costs, integers, strict=True))
    if not (0 <= result.mip_gap < _TOL and abs(result.fun - exact) < _TOL and
            abs(result.mip_dual_bound - exact) < _TOL):
        raise RuntimeError
    return exact


def _minimum(entries, subtypes):
    pool = defaultdict(lambda: defaultdict(set))
    practice = defaultdict(dict)
    for (firm, _, tokens, small), subtype in zip(entries, subtypes, strict=True):
        pool[firm][subtype].add(tokens)
        if small:
            practice[firm][subtype, tokens] = None

    # Twelve equalities enforce the full quotas. All subtypes of a category
    # use its original quota, including both age and ordinary two-source links.
    lower, upper = list(_LIMITS), list(_LIMITS)
    costs, bounds, rr, cc, vv = [], [], [], [], []

    def row(lo, hi):
        lower.append(lo)
        upper.append(hi)
        return len(lower) - 1

    def column(coeff, cost, limit=1):
        for i, value in coeff.items():
            rr.append(i)
            cc.append(len(costs))
            vv.append(value)
        costs.append(cost)
        bounds.append(limit)

    linked = row(_FLOOR, len(pool))
    ages = row(_AGES, _AGES)
    # For a nonnegative deviation d, the two rows enforce
    # d >= 65*p - 16*h and d >= 16*h - 65*p respectively.
    max_gap = 65 * 16
    plus, minus = row(-2 * max_gap, 0), row(-2 * max_gap, 0)
    column({plus: -1, minus: -1}, _WEIGHT, max_gap)

    def item(profile, coeff, hidden=False, limit=1):
        offset = 6 if hidden else 0
        coeff.update(offset + kind for kind, _, _ in profile)
        if hidden and (8 in coeff or 9 in coeff):
            coeff[linked] = 1
        count = sum(age for _, age, _ in profile)
        if count:
            coeff[ages] = count
            coeff[plus] = (-16 if hidden else 65) * count
            coeff[minus] = -coeff[plus]
        column(coeff, -sum(flag for _, _, flag in profile), limit)

    hidden_only = Counter()
    for firm, groups in pool.items():
        profiles = confirm._profiles(groups)
        if firm not in practice:
            hidden_only[profiles] += 1
            continue
        # The binary switch equals the number of chosen hidden profiles for
        # this firm. It blocks every practice token when a profile is chosen.
        switch = row(0, 0)
        token_rows = defaultdict(lambda: row(0, 1))
        for subtype, tokens in practice[firm]:
            item((subtype,), Counter(token_rows[t] for t in tokens))
        column({switch: -1, **dict.fromkeys(token_rows.values(), 1)}, 0)
        for profile in profiles:
            item(profile, Counter({switch: 1}), hidden=True)
    # A profile is one singleton or one disjoint pair. Firms with the same
    # hidden choices and no practice options can be counted together.
    for profiles, count in hidden_only.items():
        group = row(0, count)
        for profile in profiles:
            item(profile, Counter({group: 1}), hidden=True, limit=count)

    matrix = csc_matrix((vv, (rr, cc)), shape=(len(lower), len(costs)), dtype=np.int64)
    result = milp(costs, integrality=1, bounds=Bounds(0, bounds),
                  constraints=LinearConstraint(matrix, lower, upper),
                  options={'mip_rel_gap': 0.0, 'time_limit': 180., 'disp': False})
    return _certify(result, costs, bounds, matrix, lower, upper)


def verify(rows, claims, selected, practice_age, hidden_age, described):
    """Check a full witness and both priorities in one independent solve."""
    try:
        numbers = (practice_age, hidden_age, described)
        confirm._check(all(confirm._integer(n) for n in numbers))
        practice_age, hidden_age, described = map(int, numbers)
        confirm._check(practice_age + hidden_age == _AGES)
        confirm._check(isinstance(rows, Sequence))
        confirm._check(not any(isinstance(v, (str, bytes, bytearray, Mapping))
                               for v in (rows, claims, selected)))
        entries, subtypes = [], []
        for claim in claims:
            op, flag = claim['op'], claim['described']
            confirm._check(type(flag) is bool and (not flag or op in _ELIGIBLE))
            entry = confirm._contribution(rows, claim)
            entries.append(entry)
            subtypes.append((entry[1], op == 'age', flag))
        chosen = [(side, i) for side, i in selected]
        confirm._witness(entries, chosen, _FLOOR, _FULL)
        for side, target in [('practice', practice_age), ('hidden', hidden_age)]:
            confirm._check(sum(subtypes[i][1] for s, i in chosen if s == side) == target)
        confirm._check(sum(subtypes[i][2] for _, i in chosen) == described)
    except Exception:
        raise ValueError('Invalid balance inputs or witness') from None
    try:
        optimum = _minimum(entries, subtypes)
    except Exception:
        raise RuntimeError('Balance optimum could not be certified') from None
    if optimum != _loss(practice_age, hidden_age, described):
        raise ValueError('Nonoptimal balance witness')
    return True
