"""Synthetic resource checks. No research input, answer files or network."""

from collections import Counter
from copy import deepcopy
from itertools import product
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

_HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(_HERE), str(_HERE.parent / 'service_scope'),
                str(_HERE.parent / 'proposals')]
import check_options
from verify_dates import verify


R, C, P, N = 'contracts_register', 'company_register', 'payments', 'contracts_finder'
SIDES = ('practice', 'hidden')
LIMITS = (8, 10, 16, 8, 8, 10, 25, 30, 65, 30, 20, 30)
KIND = {'register_end': 0, 'formed': 0, 'paid': 0, 'term': 1,
        'supplier_date': 2, 'age': 2, 'supplier_pair': 3,
        'fiscal_total': 4, 'absent_year': 5, 'register_gap': 5}


def row(source=R, firm=1, practice=True):
    return dict(source=source, firm=firm, practice=practice, flags=0)


def claim(op, *refs, small=True, described=None):
    if described is None:
        described = op in ('register_end', 'register_gap')
    return dict(op=op, refs=list(refs), small=small, described=described)


def measure(claims, selected):
    ages = Counter(side for side, i in selected if claims[i]['op'] == 'age')
    return (len(selected), sum(ages.values()), abs(65 * ages['practice'] - 16 * ages['hidden']),
            sum(claims[i]['described'] for _, i in selected))


def exhaustive(rows, claims):
    """Tiny pools below the floor. Enumerate placements without profiles or MILP."""
    options = [(None, *SIDES) if c['small'] else (None, 'hidden') for c in claims]
    best, placements, cap = None, [], 0
    for choices in product(*options):
        selected = tuple((s, i) for i, s in enumerate(choices) if s)
        splits, occupied, absent, links = {}, set(), set(), set()
        slots, hidden = Counter(), Counter()
        for side, i in selected:
            op, refs = claims[i]['op'], claims[i]['refs']
            firm = rows[refs[0]]['firm']
            if splits.setdefault(firm, side) != side:
                break
            if op != 'absent_year':
                if occupied.intersection(refs):
                    break
                occupied.update(refs)
            if op in ('register_gap', 'absent_year'):
                if firm in absent:
                    break
                absent.add(firm)
            if side == 'hidden':
                hidden[firm] += 1
                if hidden[firm] > 2:
                    break
                if KIND[op] in (2, 3):
                    links.add(firm)
            k = KIND[op] + (6 if side == 'hidden' else 0)
            slots[k] += 1
            if slots[k] > LIMITS[k]:
                break
        else:
            cap = max(cap, len(links))
            total, age, distance, described = measure(claims, selected)
            rank = total, -age, -distance, described
            placements.append((rank, selected))
            if best is None or best < rank:
                best = rank
    return cap, best, placements


class RegisterVerifier(unittest.TestCase):
    def reject(self, rows, claims, selected, floor=0, cap=0, objective=None):
        if objective is None:
            objective = measure(claims, selected)
        # Structural errors must fail even before attempting optimization.
        with patch.object(check_options, '_optimum', side_effect=AssertionError) as solver:
            with self.assertRaises(ValueError):
                verify(rows, claims, selected, floor, cap, objective)
            solver.assert_not_called()

    def test_exhaustive_mixed_profiles(self):
        cases = [
            ([], []),
            ([row(), row(), row(C), row(P)],
             [claim('register_gap', 0), claim('register_end', 0),
              claim('register_gap', 1), claim('absent_year', 2),
              claim('supplier_pair', 1, 2, 3, described=True), claim('formed', 2)]),
            ([row(practice=False), row(C), row(P), row()],
             [claim('register_end', 0, small=False), claim('register_gap', 0, small=False),
              claim('absent_year', 1), claim('age', 1, 2), claim('register_gap', 3),
              claim('supplier_date', 0, 1, small=False, described=True)]),
            ([row(), row(C), row(P)],
             [claim('supplier_date', 0, 1), claim('supplier_date', 0, 1, described=True),
              claim('age', 1, 2), claim('register_end', 0), claim('absent_year', 1)]),
            ([row(C, i) for i in range(1, 5)] + [row(P, i) for i in range(1, 5)],
             [claim('age', i, i + 4) for i in range(4)] + [claim('formed', 0)]),
            ([row(practice=False), row(practice=False), row(C, practice=False)],
             [claim('register_gap', 0, small=False), claim('register_end', 1, small=False),
              claim('register_gap', 1, small=False), claim('absent_year', 2, small=False)]),
        ]
        for n, (rows, claims) in enumerate(cases):
            with self.subTest(pool=n):
                original = deepcopy((rows, claims))
                cap, best, placements = exhaustive(rows, claims)
                # One witness per attainable score checks all objective priorities.
                for rank, selected in dict(placements).items():
                    args = rows, claims, selected, 0, cap, measure(claims, selected)
                    if rank == best:
                        self.assertIs(verify(*args), True)
                    else:
                        with self.assertRaisesRegex(ValueError, 'Nonoptimal'):
                            verify(*args)
                self.assertEqual(original, (rows, claims))

    def test_resource_conflicts(self):
        rows = [row(), row(), row(C), row(C), row(P)]
        claims = [claim('register_end', 0), claim('register_gap', 0),
                  claim('register_gap', 1), claim('absent_year', 2),
                  claim('supplier_date', 0, 3), claim('formed', 2), claim('paid', 4)]
        for side in SIDES:
            for a, b in [(0, 1), (1, 2), (1, 3), (0, 4), (1, 4), (0, 0)]:
                self.reject(rows, claims, ((side, a), (side, b)), cap=1)
        self.reject(rows, claims, (('practice', 0), ('hidden', 2)), cap=1)
        self.reject(rows, claims, (('hidden', 0), ('hidden', 2), ('hidden', 5)), cap=1)
        # The same company record can supply an absence lead and an ordinary field.
        pair = (('hidden', 0), ('hidden', 1))
        self.assertTrue(verify(rows, claims[3:4] + claims[5:6], pair, 0, 0, (2, 0, 0, 0)))

    def test_gap_changes_optimum_for_both_eligible_and_hidden_only_firms(self):
        for small in (True, False):
            rows = [row(src, practice=small) for src in (R, R, C)]
            gap = claim('register_gap', 0, small=small)
            shared = claim('supplier_date', 0, 2, small=small, described=True)
            disjoint = shared | dict(refs=[1, 2])
            old = claim('absent_year', 2, small=small)
            pair = (('hidden', 0), ('hidden', 1))
            for rival, cap in [(shared, 1), (old, 0)]:
                self.assertTrue(verify(rows, [gap, rival], pair[:1], 0, cap, (1, 0, 0, 1)))
            self.assertTrue(verify(rows, [gap, disjoint], pair, 0, 1, (2, 0, 0, 2)))

    def test_invalid_inputs_including_unselected_offers(self):
        for op in ('register_gap', 'register_end'):
            offer = claim(op, 0)
            for change in [dict(firm=0), dict(firm=True), dict(firm=1.0), dict(flags=1),
                           dict(flags=False), dict(practice=1), dict(practice=False),
                           dict(source=N), dict(source=C)]:
                self.reject([row() | change], [offer], ())
            for change in [dict(refs=[]), dict(refs=[False]), dict(refs=[0.0]),
                           dict(refs=[0, 0]), dict(refs=[-1]), dict(refs=[1]),
                           dict(refs=(0,)), dict(described=False), dict(described=1),
                           dict(op='unknown'), dict(small=1), dict(small=False), dict(extra=1)]:
                self.reject([row()], [offer | change], ())
            self.reject([row(practice=False)], [offer | dict(small=False)], (('practice', 0),))
        self.reject([row(), {}], [claim('register_end', 0)], ())
        self.reject([row(), row(C, 2)], [claim('supplier_date', 0, 1)], (), cap=1)
        self.reject([row(C)], [claim('absent_year', 0, described=True)], ())
        self.reject([row(C)], [claim('formed', 0, small=False)], ())
        rows, claims = [row()], [claim('register_end', 0)]
        for selected in [(('hidden', False),), (('hidden', 1),), (('other', 0),),
                         [('practice', 0)], (['practice', 0],)]:
            self.reject(rows, claims, selected, objective=(1, 0, 0, 1))
        for floor, cap in [(False, 0), (0, False), (0, 0.), (0, 1), (50, 0)]:
            self.reject(rows, claims, (), floor, cap)
        for bad in [(True, 0, 0, 1), (1, 0., 0, 1), (1, 0, 0, 0), (1, 0, 1, 1),
                    (1, 1, 0, 1), (0, 0, 0, 1), [1, 0, 0, 1], (1, 0, 0)]:
            self.reject(rows, claims, (('hidden', 0),), objective=bad)

    def test_conditional_floor_counts_unique_linked_firms(self):
        rows, claims = [], []
        for firm in list(range(1, 51)) + [1]:
            i = len(rows)
            rows.extend([row(C, firm, False), row(P, firm, False)])
            claims.append(claim('age', i, i + 1, small=False))
        selected = tuple(('hidden', i) for i in range(51))
        for n, floor, cap in [(49, 0, 49), (50, 50, 50), (51, 50, 50)]:
            self.assertTrue(verify(rows, claims[:n], selected[:n], floor, cap,
                                   measure(claims, selected[:n])))
        self.reject(rows, claims, selected, 0, 50)
        self.reject(rows, claims, selected, 50, 51)
        self.reject(rows, claims, selected[:49] + selected[-1:], 50, 50)

    def test_full_fit_and_all_quota_overflows(self):
        types = [('register_end', [R]), ('term', [N]), ('age', [C, P]),
                 ('supplier_pair', [R, C, P]), ('fiscal_total', [P, P]),
                 ('register_gap', [R])]
        rows, claims, selected, spare = [], [], [], []
        for slot, count in enumerate(LIMITS):
            op, sources = types[slot % 6]
            small = slot < 6
            for j in range(count + 1):
                i, k = len(rows), len(claims)
                rows.extend(row(src, k + 1, small) for src in sources)
                claims.append(claim(op, *range(i, len(rows)), small=small,
                                    described=op not in ('age', 'fiscal_total')))
                (selected if j < count else spare).append((SIDES[slot // 6], k))
        self.assertTrue(verify(rows, tuple(claims), tuple(selected), 50, 95, (260, 81, 0, 151)))
        for slot, extra in enumerate(spare):
            swapped = selected.copy()
            swapped[sum(LIMITS[:(slot + 1) % 12])] = extra
            self.reject(rows, claims, tuple(swapped), 50, 95)

    def test_both_milp_certificates_and_limits(self):
        args = [row()], [claim('register_gap', 0)], (('hidden', 0),), 0, 0, (1, 0, 0, 1)
        real = check_options.milp
        with patch.object(check_options, 'milp', wraps=real) as solver:
            self.assertTrue(verify(*args))
            self.assertEqual(solver.call_count, 2)
            for call in solver.call_args_list:
                self.assertEqual(call.kwargs['options']['time_limit'], 180.)
                self.assertEqual(call.kwargs['options']['mip_rel_gap'], 0.)
                self.assertEqual(call.kwargs['integrality'], 1)
        for stage, corruption in product((1, 2), ('success', 'status', 'dual', 'primal',
                                                  'gap', 'fractional', 'nonfinite', 'bounds',
                                                  'infeasible')):
            def altered(*a, **kwargs):
                result = real(*a, **kwargs)
                if solver.call_count == stage:
                    if corruption == 'success':
                        result.success = False
                    elif corruption == 'status':
                        result.status = 1
                    elif corruption == 'dual':
                        result.mip_dual_bound += 1
                    elif corruption == 'primal':
                        result.fun -= 1
                    elif corruption == 'gap':
                        result.mip_gap = float('nan')
                    elif corruption == 'fractional':
                        result.x[0] = 0.5
                    elif corruption == 'nonfinite':
                        result.x[0] = float('inf')
                    elif corruption == 'bounds':
                        result.x[0] = -1
                    else:
                        result.x[:] = 1
                return result

            with self.subTest(stage=stage, corruption=corruption):
                with patch.object(check_options, 'milp', side_effect=altered) as solver:
                    with self.assertRaises(RuntimeError):
                        verify(*args)
                    self.assertEqual(solver.call_count, stage)
