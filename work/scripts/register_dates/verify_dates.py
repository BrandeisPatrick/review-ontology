"""Independently certify a placement and its four-part resource optimum.

Only structural eligibility is checked here. The caller establishes source
meaning and agreement across required views. No inputs or answers are read
from storage or returned in diagnostics.
"""

import check_options
import confirm


_REGISTER = {'register_end': 0, 'register_gap': 5}


def _entry(rows, claim):
    """Bind one offer to its actual firm, quota, resources and eligible sides."""
    check = confirm._check
    check(type(claim) is dict and claim.keys() == check_options._FIELDS)
    op, refs = claim['op'], claim['refs']
    small, described = claim['small'], claim['described']
    check(type(op) is str and type(small) is bool and type(described) is bool)
    check(type(refs) is list and all(confirm._integer(i) and 0 <= i < len(rows)
                                     for i in refs))
    check(all(type(rows[i]['source']) is str for i in refs))
    if op in _REGISTER:
        check(described and len(refs) == 1)
        row = rows[refs[0]]
        firm, kind = row['firm'], _REGISTER[op]
        check(confirm._integer(firm) and firm > 0)
        check(confirm._integer(row['flags']) and row['flags'] == 0)
        check(row['source'] == 'contracts_register' and row['practice'] is small)
    else:
        check(not described or op in check_options._DESCRIBABLE)
        firm, kind, _, _ = confirm._contribution(rows, claim)
        check(small == all(rows[i]['practice'] for i in refs))

    # The company row for absent_year is only a lead. A register gap also
    # consumes the actual contract, shared with field and linked offers.
    firm = int(firm)
    tokens = set() if op == 'absent_year' else {('row', int(i)) for i in refs}
    if op in ('absent_year', 'register_gap'):
        tokens.add(('absence', firm))
    return (firm, kind, frozenset(tokens), small), (kind, op == 'age', described)


def _inputs(rows, claims, selected, floor, cap, objective):
    check = confirm._check
    check(type(rows) is list and type(claims) in (list, tuple))
    check(all(type(r) is dict and check_options._ROW_FIELDS <= r.keys() for r in rows))
    check(type(selected) is tuple and len(selected) <= check_options._SIZE)
    check(all(type(pair) is tuple and len(pair) == 2 and type(pair[0]) is str
              and confirm._integer(pair[1]) for pair in selected))
    check(type(objective) is tuple and len(objective) == 4)
    check(all(confirm._integer(n) for n in (*objective, floor, cap)))
    entries, subtypes = [], []
    for claim in claims:
        entry, subtype = _entry(rows, claim)
        entries.append(entry)
        subtypes.append(subtype)
    check(confirm._linked(entries) == int(cap))
    check(int(floor) == (50 if int(cap) >= 50 else 0))
    confirm._witness(entries, selected, int(floor), len(selected))
    p = sum(subtypes[i][1] for side, i in selected if side == 'practice')
    h = sum(subtypes[i][1] for side, i in selected if side == 'hidden')
    d = sum(subtypes[i][2] for _, i in selected)
    measured = (len(selected), p + h, abs(65 * p - 16 * h), d)
    check(measured == tuple(map(int, objective)))
    return entries, subtypes, measured


def verify(rows, claims, selected, floor, cap, objective):
    """Return True only for a feasible witness attaining the certified optimum."""
    try:
        entries, subtypes, measured = _inputs(rows, claims, selected, floor, cap, objective)
    except Exception:
        raise ValueError('Invalid register inputs or placement') from None
    try:
        # The profile formulation works for arbitrary sets of at most three
        # tokens. Its two exact integer stages use no hint from the witness.
        best = check_options._optimum(entries, subtypes, int(floor), int(cap))
    except Exception:
        raise RuntimeError('Register optimum could not be certified') from None
    if best != measured:
        raise ValueError('Nonoptimal register placement')
    return True
