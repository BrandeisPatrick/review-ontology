"""Artificial fixtures only. The tiny oracle enumerates item assignments."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
from scipy.sparse import csc_matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'proposals'))
sys.path.insert(0, str(HERE))
import check_options as check


_COMPANY, _PAY, _NOTICE = 'company_register', 'payments', 'contracts_finder'
_ROLES = {
    'formed': (0, _COMPANY), 'paid': (0, _PAY), 'passage': (1, _NOTICE),
    'term': (1, _NOTICE), 'expansion': (1, _NOTICE), 'named': (1, _NOTICE),
    'continuation': (1, _NOTICE), 'age': (2, _COMPANY, _PAY),
    'supplier_date': (2, _NOTICE, _COMPANY), 'supplier_spend': (2, _NOTICE, _PAY),
    'supplier_pair': (3, _NOTICE, _COMPANY, _PAY),
    'supplier_total': (3, _NOTICE, _PAY, _PAY),
    'fiscal_total': (4, _PAY, _PAY), 'absent_year': (5, _COMPANY),
}
_QUOTAS = (8, 10, 16, 8, 8, 10, 25, 30, 65, 30, 20, 30)


class Pool:
    def __init__(self):
        self.rows, self.claims = [], []

    def row(self, firm, source, small=True):
        self.rows.append(dict(firm=firm, source=source, flags=0, practice=small))
        return len(self.rows) - 1

    def claim(self, op, *refs, described=False):
        small = all(self.rows[i]['practice'] for i in refs)
        self.claims.append(dict(op=op, refs=list(refs), small=small, described=described))
        return len(self.claims) - 1

    def add(self, firm, op, small=False, described=False):
        refs = [self.row(firm, source, small) for source in _ROLES[op][1:]]
        return self.claim(op, *refs, described=described)

    def verify(self, selected, objective, cap=0, floor=0):
        return check.verify(self.rows, self.claims, selected, floor, cap, objective)


def _tiny(pool):
    """Independent search for pools smaller than the smallest quota."""
    assert len(pool.claims) < 8
    best = None
    choices = [(None, 'practice', 'hidden') if c['small'] else (None, 'hidden')
               for c in pool.claims]
    for assignment in product(*choices):
        selected = tuple((s, i) for i, s in enumerate(assignment) if s)
        sides, tokens, hidden, ages = {}, set(), Counter(), Counter()
        described = 0
        for side, i in selected:
            item = pool.claims[i]
            firm = pool.rows[item['refs'][0]]['firm']
            if firm in sides and sides[firm] != side:
                break
            sides[firm] = side
            hidden[firm] += side == 'hidden'
            resources = {-firm} if item['op'] == 'absent_year' else set(item['refs'])
            if hidden[firm] > 2 or resources & tokens:
                break
            tokens |= resources
            ages[side] += item['op'] == 'age'
            described += item['described']
        else:
            distance = abs(65 * ages['practice'] - 16 * ages['hidden'])
            rank = (len(selected), -sum(ages.values()), -distance, described)
            if best is None or rank > best[0]:
                best = rank, selected
    (filled, negative_age, negative_distance, descriptions), witness = best
    cap = len({pool.rows[c['refs'][0]]['firm'] for c in pool.claims
               if _ROLES[c['op']][0] in (2, 3)})
    return witness, (filled, -negative_age, -negative_distance, descriptions), cap


class VerificationTests(unittest.TestCase):
    def exhaustive(self, pool, expected):
        witness, objective, cap = _tiny(pool)
        self.assertEqual(objective, expected)
        self.assertIs(pool.verify(witness, objective, cap), True)

    def test_empty(self):
        pool = Pool()
        self.exhaustive(pool, (0, 0, 0, 0))
        with self.assertRaises(ValueError):
            pool.verify((), (260, 0, 0, 0))

    def test_duplicate_flags_disjoint_and_overlapping_hidden_pairs(self):
        pool = Pool()
        a = pool.add(1, 'supplier_spend')
        n, p = pool.claims[a]['refs']
        b = pool.claim('supplier_spend', n, p, described=True)
        c = pool.add(1, 'supplier_date', described=True)
        pool.claim('term', n, described=True)
        pool.claim('paid', p)
        self.exhaustive(pool, (2, 0, 0, 2))
        self.assertTrue(pool.verify((('hidden', b), ('hidden', c)), (2, 0, 0, 2), 1))
        with self.assertRaisesRegex(ValueError, 'Nonoptimal'):
            pool.verify((('hidden', a), ('hidden', c)), (2, 0, 0, 1), 1)
        with self.assertRaises(ValueError):
            pool.verify((('hidden', a), ('hidden', b)), (2, 0, 0, 1), 1)

    def test_only_overlapping_hidden_offers(self):
        pool = Pool()
        n = pool.row(1, _NOTICE, False)
        p = pool.row(1, _PAY)
        pool.claim('supplier_spend', n, p, described=True)
        pool.claim('term', n, described=True)
        pool.claim('named', n, described=True)
        self.exhaustive(pool, (1, 0, 0, 1))

    def test_age_minimization_beats_description(self):
        pool = Pool()
        a = pool.add(1, 'age', True)
        company, payment = pool.claims[a]['refs']
        b = pool.add(1, 'supplier_pair', True, True)
        n, _, p = pool.claims[b]['refs']
        pool.claim('supplier_date', n, company)
        pool.claim('fiscal_total', payment, p)
        self.exhaustive(pool, (2, 0, 0, 0))
        with self.assertRaisesRegex(ValueError, 'Nonoptimal'):
            pool.verify((('hidden', a), ('hidden', b)), (2, 1, 16, 1), 1)

    def test_balance_beats_description(self):
        pool = Pool()
        pool.add(1, 'age', True)
        n, p = pool.row(1, _NOTICE, False), pool.row(1, _PAY, True)
        pool.claim('supplier_spend', n, p, described=True)
        pool.claim('paid', p)
        for firm in range(2, 6):
            pool.add(firm, 'age')
        self.exhaustive(pool, (6, 5, 1, 0))
        with self.assertRaisesRegex(ValueError, 'Nonoptimal'):
            pool.verify(tuple(('hidden', i) for i in (0, 1, 3, 4, 5, 6)), (6, 5, 80, 1), 5)

    def test_partial_fit_uses_original_denominators(self):
        pool = Pool()
        for firm in range(1, 6):
            pool.add(firm, 'age', True)
        self.exhaustive(pool, (5, 5, 1, 0))
        with self.assertRaisesRegex(ValueError, 'Nonoptimal'):
            pool.verify(tuple(('hidden', i) for i in range(5)), (5, 5, 80, 0), 5)

    def test_unlimited_practice_and_absence_token(self):
        pool = Pool()
        a = pool.add(1, 'absent_year', True)
        b = pool.add(1, 'absent_year', True)
        pool.claim('formed', *pool.claims[a]['refs'])
        c = pool.add(1, 'continuation', True, True)
        pool.add(1, 'paid', True)
        pool.add(1, 'expansion', True, True)
        self.exhaustive(pool, (5, 0, 0, 2))
        for assignment in ((('practice', a), ('practice', b)),
                           (('practice', a), ('hidden', c)),
                           (('hidden', a), ('hidden', 2), ('hidden', c)),
                           (('practice', a), ('practice', a))):
            with self.subTest(assignment=assignment), self.assertRaisesRegex(ValueError, 'Invalid'):
                pool.verify(assignment, (len(assignment), 0, 0, int(('hidden', c) in assignment)))

    def test_same_resource_different_sides_and_subtypes(self):
        pool = Pool()
        a = pool.add(1, 'absent_year')
        b = pool.add(1, 'absent_year', True)
        pool.add(1, 'named', True, True)
        pool.add(1, 'supplier_total', True, True)
        self.exhaustive(pool, (3, 0, 0, 2))
        with self.assertRaisesRegex(ValueError, 'Invalid'):
            pool.verify((('practice', a),), (1, 0, 0, 0), 1)
        self.assertTrue(pool.verify((('practice', b), ('practice', 2), ('practice', 3)),
                                    (3, 0, 0, 2), 1))

    def test_floor_forces_hidden_links(self):
        pool, witness = Pool(), []
        for f in range(1, 51):
            age = pool.add(f, 'age', True)
            a, b = pool.claims[age]['refs']
            pool.claim('formed', a)
            pool.claim('paid', b)
            witness.append(('hidden', age))
        self.assertTrue(pool.verify(tuple(witness), (50, 50, 800, 0), 50, 50))
        with self.assertRaisesRegex(ValueError, 'Invalid'):
            pool.verify(tuple(witness), (50, 50, 800, 0), 50, 0)
        with self.assertRaisesRegex(ValueError, 'Invalid'):
            pool.verify(tuple(witness[:-1]), (49, 49, 784, 0), 50, 50)

    def test_longer_cut_and_slot_limit(self):
        pool = Pool()
        for firm in range(1, 52):
            pool.add(firm, 'supplier_pair', described=True)
        witness = tuple(('hidden', i) for i in range(30))
        self.assertTrue(pool.verify(witness, (30, 0, 0, 30), 30))
        with self.assertRaisesRegex(ValueError, 'Invalid'):
            pool.verify(witness + (('hidden', 30),), (31, 0, 0, 31), 30)
        with self.assertRaisesRegex(ValueError, 'Invalid'):
            pool.verify(witness, (30, 0, 0, 30), 51, 50)

    def test_full_fit_at_floor_with_both_hidden_pair_types(self):
        pool, witness = Pool(), []
        for slot, quota in enumerate(_QUOTAS):
            op = ('paid', 'term', 'age', 'supplier_pair', 'fiscal_total', 'absent_year')[slot % 6]
            for i in range(quota):
                # 31 pairs + 3 singleton age firms, 14 pairs + 2 longer
                # singletons. Exactly 50 distinct hidden linked firms.
                pairs = {8: 31, 9: 14}.get(slot, 0)
                firm = 100 * (slot + 1) + (i // 2 if i < 2 * pairs else i - pairs)
                index = pool.add(firm, op, slot < 6, op in ('term', 'supplier_pair'))
                witness.append(('practice' if slot < 6 else 'hidden', index))
        self.assertTrue(pool.verify(tuple(witness), (260, 81, 0, 78), 74, 50))

    def test_malformed_inputs_and_witness(self):
        pool = Pool()
        pool.add(1, 'supplier_date', True, True)
        rows, claim = pool.rows, pool.claims[0]
        selected, objective = (('practice', 0),), (1, 0, 0, 1)
        valid = [rows, [claim], selected, 0, 1, objective]
        self.assertTrue(check.verify(*valid))
        bad = [(0, [dict(rows[0], **delta), rows[1]]) for delta in
               ({'firm': 2}, {'flags': 1}, {'source': 'payments'}, {'practice': 1})]
        bad.extend((1, [dict(claim, **delta)]) for delta in
                   ({'refs': [0, 0]}, {'refs': [1, 0]}, {'refs': [0, True]},
                    {'small': False}, {'extra': 'private-example'}, {'described': 1},
                    {'op': 'private-example'}, {'op': 'age', 'refs': [1, 0]}))
        bad.extend([(2, (('hidden', False),)), (2, (('other', 0),)), (2, [('practice', 0)]),
                    (3, False), (4, 1.0), (5, (1, 0, 0, True)), (5, (1, 0, 0, 0)),
                    (5, (1, 0, 0)), (5, (0, 0, 0, 1)), (5, (1, 1, 0, 1))])
        for field, value in bad:
            args = valid.copy()
            args[field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, '^Invalid service inputs or placement$'):
                check.verify(*args)
        for op in ('paid', 'formed', 'age', 'fiscal_total', 'passage', 'absent_year'):
            pool = Pool()
            pool.add(1, op, described=True)
            with self.subTest(op=op), self.assertRaisesRegex(ValueError, 'Invalid'):
                pool.verify((), (0, 0, 0, 0), int(op == 'age'))

    def test_solver_rejects_bad_certificates(self):
        good = dict(success=True, status=0, x=[1., 0.], fun=-1.,
                    mip_dual_bound=-1., mip_gap=0.)
        matrix = csc_matrix([[1, 1]], dtype=np.int64)

        def solve(**delta):
            result = SimpleNamespace(**dict(good, **delta))
            with patch.object(check, 'milp', return_value=result) as solver:
                score = check._solve([-1, -1], [1, 1], matrix, [1], [1])
                options = solver.call_args.kwargs['options']
                self.assertEqual(options['mip_rel_gap'], 0.)
                self.assertLessEqual(options['time_limit'], 180.)
                return score

        self.assertEqual(solve(x=[1 + 1e-9, 0.], fun=-1 + 1e-8), -1)
        for delta in ({'success': False}, {'status': 1}, {'x': None}, {'x': [np.nan, 0.]},
                      {'x': [0.999999, 0.000001]}, {'x': [-1., 2.]}, {'x': [1.]},
                      {'x': [1., 1.], 'fun': -2., 'mip_dual_bound': -2.},
                      {'fun': -2.}, {'fun': np.nan}, {'mip_dual_bound': -2.},
                      {'mip_gap': np.inf}, {'mip_gap': 0.1}, {'mip_dual_bound': np.inf}):
            with self.subTest(delta=delta), self.assertRaises(RuntimeError):
                solve(**delta)
