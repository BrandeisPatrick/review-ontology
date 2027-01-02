"""Independent capacity and service-option check. No source or answer I/O.

Caller supplies lexical flags only. No claim of source meaning or equivalence.
Here a supplier's hidden alternatives are singletons or disjoint pairs of
category subtypes. Practice uses a separate token-packing model.
"""
from collections import Counter, defaultdict
from math import isfinite
from numbers import Real

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

import confirm


_DESCRIBABLE = frozenset(('supplier_date', 'supplier_pair', 'supplier_spend',
                          'supplier_total', 'term', 'expansion', 'named',
                          'continuation'))
_LIMITS = confirm._LIMITS
_SIZE = sum(_LIMITS)
_P, _H = _LIMITS[2], _LIMITS[8]
_AGES = _P + _H
_DISTANCE = _P * _H
_FIELDS = {'op', 'refs', 'small', 'described'}
_ROW_FIELDS = {'firm', 'flags', 'practice', 'source'}


def _inputs(rows, claims, selected, floor, cap, objective):
    check = confirm._check
    check(type(rows) is list and type(claims) in (list, tuple))
    check(all(type(r) is dict and _ROW_FIELDS <= r.keys() for r in rows))
    check(type(selected) is tuple and len(selected) <= _SIZE)
    check(all(type(pair) is tuple and len(pair) == 2 and type(pair[0]) is str
              for pair in selected))
    check(type(objective) is tuple and len(objective) == 4)
    check(all(confirm._integer(n) for n in (*objective, floor, cap)))
    entries, types = [], []
    for claim in claims:
        check(type(claim) is dict and claim.keys() == _FIELDS)
        op, described = claim['op'], claim['described']
        check(type(op) is str and type(described) is bool)
        check(not described or op in _DESCRIBABLE)
        entry = confirm._contribution(rows, claim)
        check(entry[3] == all(rows[i]['practice'] for i in claim['refs']))
        entries.append(entry)
        types.append((entry[1], op == 'age', described))

    check(confirm._linked(entries) == int(cap))
    check(int(floor) == (50 if int(cap) >= 50 else 0))
    confirm._witness(entries, selected, int(floor), len(selected))
    p = sum(types[i][1] for side, i in selected if side == 'practice')
    h = sum(types[i][1] for side, i in selected if side == 'hidden')
    d = sum(types[i][2] for _, i in selected)
    measured = (len(selected), p + h, abs(_H * p - _P * h), d)
    check(tuple(map(int, objective)) == measured)
    return entries, types, measured


def _solve(costs, bounds, matrix, lower, upper):
    """Check all integer constraints and the dual against the rounded primal."""
    result = milp(costs, integrality=1, bounds=Bounds(0, bounds),
                  constraints=LinearConstraint(matrix, lower, upper),
                  options={'time_limit': 180., 'mip_rel_gap': 0., 'disp': False})
    if (not isinstance(result.success, (bool, np.bool_)) or not result.success
            or not confirm._integer(result.status) or result.status != 0):
        raise RuntimeError
    for value in (result.fun, result.mip_dual_bound, result.mip_gap):
        if not isinstance(value, Real) or isinstance(value, bool) or not isfinite(value):
            raise RuntimeError
    x = np.asarray(result.x)
    if x.shape != (len(costs),) or x.dtype.kind not in 'fiu' or not np.isfinite(x).all():
        raise RuntimeError
    nearest = np.rint(x)
    if (np.any(np.abs(x - nearest) >= 5e-7) or np.any(nearest < 0)
            or np.any(nearest > bounds)):
        raise RuntimeError
    solution = nearest.astype(np.int64)
    counts = matrix @ solution
    if np.any(counts < lower) or np.any(counts > upper):
        raise RuntimeError
    score = sum(c * int(v) for c, v in zip(costs, solution, strict=True))
    if not (0 <= result.mip_gap < 1e-6 and abs(result.fun - score) < 1e-5
            and abs(result.mip_dual_bound - score) < 1e-5):
        raise RuntimeError
    return score


def _optimum(entries, types, floor, cap):
    if not entries:
        return (0, 0, 0, 0)
    hidden = defaultdict(lambda: defaultdict(set))
    practice = defaultdict(dict)
    for (firm, _, tokens, small), subtype in zip(entries, types, strict=True):
        hidden[firm][subtype].add(tokens)
        if small:
            practice[firm][subtype, tokens] = None

    lower, upper = [0] * len(_LIMITS), list(_LIMITS)
    first, second, bounds = [], [], []
    rr, cc, vv = [], [], []

    def row(lo, hi):
        lower.append(lo)
        upper.append(hi)
        return len(lower) - 1

    def column(coefficients, cost1, cost2, bound=1):
        for i, coefficient in coefficients.items():
            rr.append(i)
            cc.append(len(first))
            vv.append(coefficient)
        first.append(cost1)
        second.append(cost2)
        bounds.append(bound)

    links = row(floor, cap)
    filled = row(0, _SIZE)
    named = row(0, _AGES)
    # Epigraph of |65*p - 16*h|. The slack is minimized in stage two.
    plus, minus = row(-2 * _DISTANCE, 0), row(-2 * _DISTANCE, 0)
    column({plus: -1, minus: -1}, 0, _SIZE + 1, _DISTANCE)

    def offer(profile, coeff, is_hidden, limit=1):
        coeff[filled] = len(profile)
        age_count = sum(age for _, age, _ in profile)
        descriptions = sum(flag for _, _, flag in profile)
        for kind, _, _ in profile:
            coeff[kind + (6 if is_hidden else 0)] += 1
            if is_hidden and kind in (2, 3):
                coeff[links] = 1  # once, even if both items are links
        if age_count:
            coeff[named] = age_count
            coeff[plus] = (-_P if is_hidden else _H) * age_count
            coeff[minus] = -coeff[plus]
        column(coeff, age_count - (_AGES + 1) * len(profile), -descriptions, limit)

    groups = Counter()
    for firm, alternatives in hidden.items():
        profiles = confirm._profiles(alternatives)
        if firm not in practice:
            groups[profiles] += 1
            continue
        # One chosen hidden profile consumes all practice tokens for this
        # supplier. With no profile, disjoint practice uses are unrestricted.
        switch = row(0, 0)
        resources = defaultdict(lambda: row(0, 1))
        for subtype, tokens in practice[firm]:
            offer((subtype,), Counter(resources[t] for t in tokens), False)
        column({switch: -1, **dict.fromkeys(resources.values(), 1)}, 0, 0)
        for profile in profiles:
            offer(profile, Counter({switch: 1}), True)
    # A group with m indistinguishable hidden-only firms may use any m
    # profiles, with repetition. Distinct firms never share a token.
    for profiles, multiplicity in groups.items():
        group = row(0, multiplicity)
        for profile in profiles:
            offer(profile, Counter({group: 1}), True, multiplicity)

    matrix = csc_matrix((vv, (rr, cc)), shape=(len(lower), len(first)), dtype=np.int64)
    # Each radix is strictly greater than the range of the lower priority.
    # Decode without reference to the claimed solution or either split.
    score1 = _solve(first, bounds, matrix, lower, upper)
    negative_count, ages = divmod(score1, _AGES + 1)
    lower[filled] = upper[filled] = -negative_count
    lower[named] = upper[named] = ages
    score2 = _solve(second, bounds, matrix, lower, upper)
    negative_distance, descriptions = divmod(-score2, _SIZE + 1)
    return (-negative_count, ages, -negative_distance, descriptions)


def verify(rows, claims, selected, floor, cap, objective):
    """Return True only for a feasible witness at the exact four-part optimum."""
    try:
        entries, types, measured = _inputs(rows, claims, selected, floor, cap, objective)
    except Exception:
        raise ValueError('Invalid service inputs or placement') from None
    try:
        optimum = _optimum(entries, types, int(floor), int(cap))
    except Exception:
        raise RuntimeError('Service optimum could not be certified') from None
    if optimum != measured:
        raise ValueError('Nonoptimal service placement')
    return True
