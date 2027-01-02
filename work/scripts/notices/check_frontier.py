"""Independent profile proof of capacity and both age minima.

The caller checks source meaning and eligibility before this step. This
checker uses only role, scope and reference membership. It emits no witness.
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
_AGE = 6  # Internal subtype only. Its quota and link eligibility are kind 2.
_AGE_WEIGHT = _LIMITS[8] + 1
_SLOT_WEIGHT = (_LIMITS[2] + _LIMITS[8] + 1) * _AGE_WEIGHT
_TOL = 1e-6


def _loss(total, age, hidden_age):
    # At most 65 hidden ages and 81 ages overall. Each weight is strictly
    # greater than the maximum cumulative penalty from all lower priorities.
    return -_SLOT_WEIGHT * total + _AGE_WEIGHT * age + hidden_age


def _quota(kind):
    return 2 if kind == _AGE else kind


def _certified_loss(result, costs, bounds, matrix, low, high):
    """Check the integral primal and matching dual certificate independently."""
    if (not isinstance(result.success, (bool, np.bool_)) or not result.success or
            not confirm._integer(result.status) or result.status != 0):
        raise RuntimeError
    for value in (result.fun, result.mip_dual_bound, result.mip_gap):
        if not isinstance(value, Real) or isinstance(value, bool) or not isfinite(value):
            raise RuntimeError
    x = np.asarray(result.x)
    if x.shape != (len(costs),) or x.dtype.kind not in 'fiu' or not np.isfinite(x).all():
        raise RuntimeError
    integers = np.rint(x)
    if (np.any(np.abs(x - integers) >= _TOL) or
            np.any(integers < 0) or np.any(integers > bounds)):
        raise RuntimeError
    activity = matrix @ integers
    if np.any(activity < low) or np.any(activity > high):
        raise RuntimeError
    loss = sum(c * int(n) for c, n in zip(costs, integers, strict=True))
    if not (0 <= result.mip_gap < _TOL and abs(result.fun - loss) < _TOL and
            abs(result.mip_dual_bound - loss) < _TOL):
        raise RuntimeError
    return loss


def _minimum(entries, ages, floor):
    if not entries:
        return 0
    pool = defaultdict(lambda: defaultdict(set))
    practice = defaultdict(dict)
    for (firm, kind, tokens, small), age in zip(entries, ages, strict=True):
        subtype = _AGE if age else kind
        pool[firm][subtype].add(tokens)
        if small:
            practice[firm][subtype, tokens] = None

    # The first twelve rows are the unmodified quotas. The next counts
    # distinct hidden firms with at least one two-source or longer link.
    low, high = [0] * 12 + [floor], list(_LIMITS) + [len(pool)]
    costs, bounds, rr, cc, vv = [], [], [], [], []

    def row(limit):
        low.append(0)
        high.append(limit)
        return len(low) - 1

    def column(coefficients, loss, bound=1):
        for index, coefficient in coefficients.items():
            rr.append(index)
            cc.append(len(costs))
            vv.append(coefficient)
        costs.append(loss)
        bounds.append(bound)

    def hidden(profiles, group_row, count):
        for profile in profiles:
            coeff = Counter(6 + _quota(k) for k in profile)
            if 8 in coeff or 9 in coeff:
                coeff[12] = 1
            coeff[group_row] = 1
            age = profile.count(_AGE)
            column(coeff, _loss(len(profile), age, age), count)

    hidden_only = Counter()
    for firm, groups in pool.items():
        profiles = confirm._profiles(groups)
        if firm not in practice:
            hidden_only[profiles] += 1
            continue
        # One binary switch equals the sum of hidden profiles. With it on,
        # all practice tokens of this firm become unavailable. With it off,
        # every subset of disjoint practice claims remains feasible.
        switch = row(0)
        token_rows = defaultdict(lambda: row(1))
        for kind, tokens in practice[firm]:
            coeff = {token_rows[t]: 1 for t in tokens}
            coeff[_quota(kind)] = 1
            column(coeff, _loss(1, int(kind == _AGE), 0))
        column({switch: -1, **dict.fromkeys(token_rows.values(), 1)}, 0)
        hidden(profiles, switch, 1)
    # With no practice options, equal profile sets are interchangeable.
    for profiles, count in hidden_only.items():
        hidden(profiles, row(count), count)

    matrix = csc_matrix((vv, (rr, cc)), shape=(len(low), len(costs)), dtype=float)
    result = milp(costs, integrality=1, bounds=Bounds(0, bounds),
                  constraints=LinearConstraint(matrix, low, high),
                  options={'mip_rel_gap': 0.0, 'time_limit': 180., 'disp': False})
    return _certified_loss(result, costs, bounds, matrix, low, high)


def verify(rows, claims, selected, floor, maximum, linked_bound, age, hidden_age):
    """Check a feasible witness and the exact ordered optimum in one solve."""
    try:
        numbers = (floor, maximum, linked_bound, age, hidden_age)
        confirm._check(all(confirm._integer(n) for n in numbers))
        floor, maximum, linked_bound, age, hidden_age = map(int, numbers)
        confirm._check(0 <= hidden_age <= age <= maximum <= sum(_LIMITS))
        confirm._check(isinstance(rows, Sequence))
        confirm._check(not any(isinstance(v, (str, bytes, bytearray, Mapping))
                               for v in (rows, claims, selected)))
        entries, ages = [], []
        for claim in claims:
            entries.append(confirm._contribution(rows, claim))
            ages.append(claim['op'] == 'age')
        confirm._check(confirm._linked(entries) == linked_bound)
        confirm._check(floor == (50 if linked_bound >= 50 else 0))
        chosen = [(s, i) for s, i in selected]
        confirm._witness(entries, chosen, floor, maximum)
        confirm._check(sum(ages[i] for _, i in chosen) == age)
        confirm._check(sum(ages[i] for s, i in chosen if s == 'hidden') == hidden_age)
    except Exception:
        raise ValueError from None
    try:
        optimum = _minimum(entries, ages, floor)
    except Exception:
        raise RuntimeError from None
    confirm._check(optimum == _loss(maximum, age, hidden_age))
    return True
