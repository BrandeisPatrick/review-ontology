"""Full-quota synthetic balance tests using invented ordinal records only."""
from itertools import product
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np


here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent / 'proposals')]
import check_balance as checker


P, H = 'practice', 'hidden'
C, N, T, A = 'company_register', 'contracts_finder', 'payments', 'contracts_register'
SOURCES = {
    'formed': [C], 'paid': [T], 'passage': [N], 'age': [C, T],
    'supplier_date': [A, C], 'supplier_spend': [A, T], 'supplier_pair': [A, C, T],
    'supplier_total': [A, T, T], 'fiscal_total': [T, T], 'absent_year': [C],
    'term': [N], 'named': [N], 'continuation': [N], 'expansion': [N],
}


class Balance(unittest.TestCase):
    def add(self, op, firm, small, described=False, refs=None):
        if refs is None:
            refs = []
            for source in SOURCES[op]:
                refs.append(len(self.rows))
                self.rows.append(dict(firm=firm, source=source, practice=small, flags=0))
        self.claims.append(dict(op=op, refs=list(refs), small=small, described=described))
        return len(self.claims) - 1

    def fill(self, p=6, h=24, firms=95):
        self.rows, self.claims, self.chosen = [], [], []
        self.slots = {}
        for side, ages, sizes in [(P, p, (8, 10, 16, 8, 8, 10)),
                                  (H, h, (25, 30, 65, 30, 20, 30))]:
            groups = (['formed'] * sizes[0], ['passage'] * sizes[1],
                      ['age'] * ages + ['supplier_date'] * (sizes[2] - ages),
                      ['supplier_pair'] * sizes[3], ['fiscal_total'] * sizes[4],
                      ['absent_year'] * sizes[5])
            linked = 0
            for kind, group in enumerate(groups):
                self.slots[side, kind] = []
                for op in group:
                    firm = len(self.chosen) + 1
                    if side == H and kind in (2, 3):
                        firm = 500 + linked % firms
                        linked += 1
                    i = self.add(op, firm, side == P)
                    self.slots[side, kind].append(i)
                    self.chosen.append((side, i))

    def replace(self, i, op, described=False, refs=None):
        side = self.chosen[i][0]
        firm = self.rows[self.claims[i]['refs'][0]]['firm']
        j = self.add(op, firm, side == P, described, refs)
        if refs is None:
            # A slot's alternatives share a row so they cannot coexist.
            a, b = SOURCES[self.claims[i]['op']], SOURCES[op]
            for source in a:
                if source in b:
                    self.claims[j]['refs'][b.index(source)] = self.claims[i]['refs'][a.index(source)]
                    break
        return side, j

    def assign_firm(self, i, firm):
        for ref in self.claims[i]['refs']:
            self.rows[ref]['firm'] = firm

    def verify(self, chosen=None, **overrides):
        if chosen is None:
            chosen = self.chosen
        ages = [s for s, i in chosen if self.claims[i]['op'] == 'age']
        counts = dict(practice_age=ages.count(P), hidden_age=ages.count(H),
                      described=sum(self.claims[i]['described'] for _, i in chosen))
        counts.update(overrides)
        return checker.verify(self.rows, iter(self.claims), iter(chosen), **counts)

    def test_full_fit_one_solve_and_no_description_floor(self):
        self.fill()
        original = checker.milp

        def inspect(*args, **kwargs):
            self.assertEqual(kwargs['options'],
                             {'time_limit': 180., 'mip_rel_gap': 0., 'disp': False})
            return original(*args, **kwargs)

        with patch.object(checker, 'milp', side_effect=inspect) as solve:
            self.assertIs(self.verify(described=0), True)
            self.assertEqual(solve.call_count, 1)
        # The closest feasible split is not necessarily the unconstrained one.
        for p in (0, 5, 7, 16):
            self.fill(p, 30 - p)
            self.assertIs(self.verify(), True)

    def test_ordered_objective_against_complete_enumeration(self):
        self.fill(firms=50)
        # Four slots with two choices each. Only these choices can change the
        # counts. All alternatives have the same firm, quota and permitted side.
        # One extra description cannot compensate for an inferior age split.
        choices = {}
        for side in (P, H):
            a, b = self.slots[side, 2][0], self.slots[side, 2][-1]
            choices[a] = (self.chosen[a], self.replace(a, 'supplier_spend', side == P))
            choices[b] = (self.chosen[b], self.replace(b, 'age'))
        feasible = []
        for variants in product(*choices.values()):
            chosen = self.chosen.copy()
            for i, variant in zip(choices, variants, strict=True):
                chosen[i] = variant
            ages = [s for s, i in chosen if self.claims[i]['op'] == 'age']
            if len(ages) == 30:
                score = (abs(65 * ages.count(P) - 16 * ages.count(H)),
                         -sum(self.claims[i]['described'] for _, i in chosen))
                feasible.append((score, chosen))
        best = min(score for score, _ in feasible)
        self.assertEqual(best, (6, -1))
        self.assertEqual(len(feasible), 6)
        for score, chosen in feasible:
            if score == best:
                self.assertIs(self.verify(chosen), True)
            else:
                with self.assertRaisesRegex(ValueError, 'Nonoptimal'):
                    self.verify(chosen)

    def test_balance_precedes_even_a_description_gain(self):
        self.fill()
        w = self.chosen.copy()
        p, h = self.slots[P, 2][0], self.slots[H, 2][-1]
        w[p] = self.replace(p, 'supplier_date', True)
        w[h] = self.replace(h, 'age')
        self.assertIs(self.verify(), True)
        with self.assertRaisesRegex(ValueError, 'Nonoptimal'):
            self.verify(w)

    def test_description_variants_ties_and_shared_tokens(self):
        self.fill(firms=50)
        best = self.chosen.copy()
        alternatives = []
        for side in (P, H):
            n = self.slots[side, 1][0]
            refs = self.claims[n]['refs']
            ties = [self.replace(n, op, True, refs)
                    for op in ('named', 'expansion', 'continuation', 'term')]
            best[n] = ties[0]
            alternatives.append((n, ties))
            for kind, ops in [(2, ('supplier_date', 'supplier_spend')),
                              (3, ('supplier_pair', 'supplier_total'))]:
                for i, op in zip(self.slots[side, kind][-2:], ops, strict=True):
                    best[i] = self.replace(i, op, True)
        self.assertIs(self.verify(best, described=10), True)
        for n, ties in alternatives:
            for variant in ties:
                best[n] = variant
                self.assertIs(self.verify(best), True)
            worse = best.copy()
            worse[n] = self.chosen[n]
            with self.assertRaisesRegex(ValueError, 'Nonoptimal'):
                self.verify(worse)

    def test_shared_quota_and_count_claims(self):
        self.fill()
        for kwargs in [dict(practice_age=6.0), dict(hidden_age=True), dict(described=False),
                       dict(practice_age=7, hidden_age=23), dict(described=1),
                       dict(hidden_age=23), dict(described=-1)]:
            with self.assertRaisesRegex(ValueError, 'Invalid'):
                self.verify(**kwargs)
        i = self.slots[H, 0][0]
        wrong = self.chosen.copy()
        wrong[i] = self.replace(i, 'supplier_spend', True)
        for bad in (self.chosen[:-1], wrong, self.chosen + [(H, 260)],
                    [self.chosen[1]] + self.chosen[1:]):
            with self.assertRaisesRegex(ValueError, 'Invalid'):
                self.verify(bad)
        for h in (23, 25):
            self.fill(h=h)
            with self.assertRaisesRegex(ValueError, 'Invalid'):
                self.verify()

    def test_invalid_unselected_claims_and_indices(self):
        self.fill()
        for op in ['age', 'formed', 'paid', 'passage', 'fiscal_total', 'absent_year']:
            self.add(op, 800, False, True)
            with self.assertRaisesRegex(ValueError, 'Invalid'):
                self.verify()
            self.claims.pop()
        i = self.add('supplier_date', 801, False)
        for bad in (1, 0, 'true', None):
            self.claims[i]['described'] = bad
            with self.assertRaisesRegex(ValueError, 'Invalid'):
                self.verify()
        del self.claims[i]['described']
        with self.assertRaisesRegex(ValueError, 'Invalid'):
            self.verify()
        self.claims[i]['described'] = True
        refs = self.claims[i]['refs']
        for bad in ([refs[0], refs[0]], refs[::-1], [-1, refs[1]], [True, refs[1]]):
            self.claims[i]['refs'] = bad
            with self.assertRaisesRegex(ValueError, 'Invalid'):
                self.verify()
        self.claims[i]['refs'] = refs
        for invalid in ([('other', 0)], [(P, True)], [(P, -1)], [(P, 500)], [(P, 0, 1)]):
            with self.assertRaisesRegex(ValueError, 'Invalid'):
                checker.verify(self.rows, self.claims, invalid + self.chosen[1:], 6, 24, 0)

    def test_overlap_firm_split_cap_and_distinct_floor(self):
        self.fill(firms=49)
        with self.assertRaisesRegex(ValueError, 'Invalid'):
            self.verify()
        self.fill(firms=50)
        self.assertIs(self.verify(), True)
        self.assign_firm(self.slots[H, 0][0], 500)  # Three hidden items.
        with self.assertRaisesRegex(ValueError, 'Invalid'):
            self.verify()
        self.fill()
        self.assign_firm(self.slots[H, 0][0], 1)  # Same firm on both sides.
        with self.assertRaisesRegex(ValueError, 'Invalid'):
            self.verify()
        for side in (P, H):
            self.fill()
            i, j = self.slots[side, 0][:2]
            self.claims[j]['refs'] = self.claims[i]['refs']
            with self.assertRaisesRegex(ValueError, 'Invalid'):
                self.verify()
            self.fill()
            i, j = self.slots[side, 5][:2]
            self.assign_firm(j, i + 1)  # Repeated absence uses one firm token.
            with self.assertRaisesRegex(ValueError, 'Invalid'):
                self.verify()

    def test_profile_constraints_rule_out_false_gains(self):
        for side in (P, H):
            self.fill(firms=50)
            # A described alternative overlaps a required passage of the same
            # firm. The hidden variant still has room for two claims.
            i, n = self.slots[side, 2][49 if side == H else -1], self.slots[side, 1][0]
            firm = self.rows[self.claims[i]['refs'][0]]['firm']
            self.assign_firm(n, firm)
            refs = [self.claims[n]['refs'][0], self.claims[i]['refs'][1]]
            other = self.replace(i, 'supplier_date', True, refs)
            self.assertIs(self.verify(), True)
            wrong = self.chosen.copy()
            wrong[i] = other
            with self.assertRaisesRegex(ValueError, 'Invalid'):
                self.verify(wrong)

    def test_solver_must_enforce_floor_cap_and_split(self):
        self.fill(firms=50)
        # The sole undescribed non-age hidden link is its firm's only link.
        # Dropping it to add a second link at another firm would leave 49.
        for i in self.slots[H, 2][24:]:
            self.claims[i]['described'] = True
        last = self.slots[H, 2][49]
        self.claims[last]['described'] = False
        self.add('supplier_spend', 545, False, True)
        self.assertIs(self.verify(), True)
        # The first firm is required in practice. Firm 500 has two mandatory
        # hidden claims. Neither can supply a new described hidden passage.
        self.fill(firms=50)
        self.add('named', 1, False, True)
        self.add('term', 500, False, True)
        self.assertIs(self.verify(), True)

    def test_mixed_firm_can_supply_a_hidden_pair(self):
        self.fill(firms=50)
        # Add a spare practice choice to a firm with two hidden links.
        # It can still supply a disjoint hidden profile, including an age.
        self.add('formed', 500, True)
        self.assertIs(self.verify(), True)
        # One ordinary link and its described variant share the only row
        # available to the practice choice at a different mixed firm.
        i = self.slots[H, 2][45]
        refs = self.claims[i]['refs']
        self.rows[refs[1]]['practice'] = True
        self.add('formed', 545, True, refs=[refs[1]])
        best = self.chosen.copy()
        best[i] = self.replace(i, 'supplier_date', True, refs)
        self.assertIs(self.verify(best), True)
        with self.assertRaisesRegex(ValueError, 'Nonoptimal'):
            self.verify()

    def test_solver_certificate_failures(self):
        self.fill()
        original = checker.milp
        results = []

        def capture(*args, **kwargs):
            results.append(original(*args, **kwargs))
            return results[-1]

        with patch.object(checker, 'milp', side_effect=capture):
            self.assertIs(self.verify(), True)
        good = results[0]
        changes = [('success', False), ('status', 1), ('status', False), ('mip_gap', 0.1),
                   ('mip_gap', -1), ('fun', float('nan')), ('fun', good.fun + 1),
                   ('mip_dual_bound', good.fun - 1), ('mip_dual_bound', float('inf')),
                   ('x', []), ('x', good.x + 0.25), ('x', good.x * np.nan),
                   ('x', good.x + 10000), ('x', np.zeros_like(good.x))]
        # The exact same objective and bound can mask a zero-quota vector
        # unless the integer primal is rechecked against every constraint.
        only_deviation = np.zeros_like(good.x)
        only_deviation[0] = good.x[0]
        changes.append(('x', only_deviation))
        for key, bad in changes:
            result = SimpleNamespace(**{**good, key: bad})
            with patch.object(checker, 'milp', return_value=result):
                with self.assertRaisesRegex(RuntimeError, 'certified'):
                    self.verify()


if __name__ == '__main__':
    unittest.main()
