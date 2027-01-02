"""Synthetic capacity tests. Run directly with python3 -I -B."""
import importlib.util
from itertools import product
from pathlib import Path
import unittest


spec = importlib.util.spec_from_file_location('confirm', Path(__file__).with_name('confirm.py'))
confirm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(confirm)

P, H = 'practice', 'hidden'
C, N, T, A = 'company_register', 'contracts_finder', 'payments', 'contracts_register'


class Check(unittest.TestCase):
    def setUp(self):
        self.rows = []
        self.claims = []

    def row(self, firm, source, small=True):
        self.rows.append(dict(firm=firm, source=source, flags=0, practice=small, text=''))
        return len(self.rows) - 1

    def add(self, op, *refs, small=True):
        self.claims.append(dict(op=op, refs=list(refs), small=small, loc=['firm', ''],
                                year=None, span='', answer=None))
        return len(self.claims) - 1

    def check(self, selected, linked=0):
        self.assertIs(confirm.verify(self.rows, self.claims, iter(selected),
                                     50 if linked >= 50 else 0, len(selected), linked), True)

    def reject(self, selected, linked=0, floor=0):
        with self.assertRaises(ValueError) as failure:
            confirm.verify(self.rows, self.claims, selected, floor, len(selected), linked)
        self.assertEqual(failure.exception.args, ())

    def test_empty_and_suboptimal(self):
        self.check([])
        self.add('formed', self.row(1, C))
        self.reject([])
        self.check([(H, 0)])
        self.reject([(H, -1)])
        self.reject([(H, True)])
        self.reject([(H, 0), (H, 0)])
        self.reject([('other', 0)])
        with self.assertRaises(ValueError):
            confirm.verify(self.rows, self.claims, [(H, 0)], 0, 2, 0)

    def test_repeated_absence_and_shared_target(self):
        c = self.row(1, C)
        self.add('absent_year', c)
        self.add('absent_year', c)
        self.claims[0]['year'], self.claims[1]['year'] = 1, 2
        self.add('formed', c)
        self.check([(P, 1), (P, 2)])
        self.check([(H, 0), (H, 2)])
        self.reject([(P, 1), (P, 0)])
        self.reject([(H, 0), (P, 2)])

    def test_mixed_roles_and_equivalent_variants(self):
        a, c, p, q = [self.row(1, source) for source in (N, C, T, T)]
        self.add('supplier_pair', a, c, p)
        self.add('supplier_total', a, p, q)
        self.add('supplier_spend', a, p)
        self.add('supplier_date', a, c)
        self.add('passage', a)
        self.add('fiscal_total', p, q)
        for _ in range(2500):
            self.add('supplier_pair', a, c, p)
        self.check([(H, 3), (H, 5)], 1)
        self.reject([(P, 0), (P, 6)], 1)
        self.reject([(H, 1), (H, 5)], 1)
        self.reject([(P, 2), (P, 4)], 1)
        self.reject([(P, 0), (P, 1)], 1)

    def test_hard_split_and_hidden_cap(self):
        for _ in range(3):
            self.add('paid', self.row(1, T))
        self.check([(P, i) for i in range(3)])
        self.reject([(H, i) for i in range(3)])
        self.reject([(H, 0), (P, 1), (P, 2)])
        self.claims[0]['small'] = False
        self.check([(H, 0), (H, 1)])
        self.reject([(P, 0), (P, 1)])
        self.rows[0]['practice'] = False
        self.check([(P, 1), (P, 2)])
        self.claims[0]['small'] = True
        self.reject([(H, 1), (H, 2)])

    def test_reject_invalid_pool(self):
        n, t = self.row(1, N), self.row(1, T)
        self.add('supplier_spend', n, t)
        self.check([(P, 0)], 1)
        for key, value in [('firm', 2), ('firm', None), ('firm', True), ('flags', 1),
                           ('flags', 2), ('flags', 4), ('source', A)]:
            old = self.rows[t][key]
            self.rows[t][key] = value
            self.reject([(P, 0)], 1)
            self.rows[t][key] = old
        for bad in ([n, n], [n, -1], [n, 2], [n, True], [n], []):
            self.claims[0]['refs'] = bad
            self.reject([(P, 0)], 1)

    def test_floor_boundary_and_lost_practice_capacity(self):
        # Firm one can give three practice items or a hidden pair.
        # At exactly 50 available, all firms must supply a hidden link.
        chosen = []
        for i in range(1, 51):
            n, c = self.row(i, N), self.row(i, C)
            chosen.append((H, self.add('supplier_date', n, c)))
            if i == 1:
                other = [(P, self.add('passage', n)), (P, self.add('formed', c)),
                         (P, self.add('paid', self.row(i, T)))]
            if i == 49:
                self.check(chosen[1:] + other, 49)
        self.check(chosen + [(H, other[-1][1])], 50)
        self.reject(chosen, 50, 0)
        self.reject(chosen[1:] + other, 50, 50)
        self.reject(chosen, 49, 0)

    def test_linked_distinct_firms_not_hidden_count(self):
        chosen = []
        for i in range(1, 51):
            chosen.append((H, self.add('supplier_spend', self.row(i, A), self.row(i, T))))
        duplicate = (H, self.add('supplier_spend', self.row(1, A), self.row(1, T)))
        self.check(chosen + [duplicate], 50)
        self.reject(chosen[:-1] + [duplicate], 50, 50)

    def test_linked_cut_with_overlapping_firms_and_many_longer_only(self):
        chosen = []
        for i in range(1, 81):
            a, p, q = (self.row(i, s, False) for s in (N, T, T))
            idx = self.add('supplier_total', a, p, q, small=False)
            if i <= 24:
                chosen.append((H, self.add('supplier_spend', a, p, small=False)))
            elif i <= 54:
                chosen.append((H, idx))
        self.check(chosen, 54)
        self.reject(chosen + [(H, len(self.claims) - 1)], 54, 50)

    def test_linked_cut_with_two_only(self):
        for i in range(1, 81):
            self.add('supplier_spend', self.row(i, A), self.row(i, T), small=False)
        self.check([(H, i) for i in range(65)], 65)
        self.reject([(H, i) for i in range(66)], 65, 50)

    def test_all_twelve_quotas(self):
        patterns = (('paid', [T]), ('passage', ['find_a_tender']),
                    ('supplier_date', [A, C]), ('supplier_pair', [A, C, T]),
                    ('fiscal_total', [T, T]), ('absent_year', [C]))
        selected = []
        for side, limits in [(P, (8, 10, 16, 8, 8, 10)), (H, (25, 30, 65, 30, 20, 30))]:
            for (op, roles), count in zip(patterns, limits, strict=True):
                for _ in range(count):
                    firm = len(selected) + 1
                    refs = [self.row(firm, role, side == P) for role in roles]
                    selected.append((side, self.add(op, *refs, small=side == P)))
        self.check(selected, 95)
        self.reject([(H, 0)] + selected[1:], 95, 50)
        self.reject(selected[:-1], 95, 50)

    def test_tiny_exhaustive_differential(self):
        # Fewer than eight items, so quota ceilings never bind. Enumerate
        # unused/practice/hidden independently of the profile construction.
        c, n, p, q = [self.row(1, s) for s in (C, N, T, T)]
        a, t = self.row(2, A), self.row(2, T)
        self.add('formed', c)
        self.add('absent_year', c)
        self.add('passage', n)
        self.add('supplier_date', n, c)
        self.add('supplier_total', n, p, q)
        self.add('fiscal_total', p, q)
        self.add('supplier_spend', a, t)
        for mask in (0, 5, 7, 25, 38, 60, 79, 105, 127):
            for i, claim in enumerate(self.claims):
                claim['small'] = bool(mask & (1 << i))
            best = []
            for sides in product((None, P, H), repeat=7):
                if any(P in s and H in s or s.count(H) > 2 for s in (sides[:6], sides[6:])):
                    continue
                if any(s == P and not c['small'] for s, c in zip(sides, self.claims)):
                    continue
                chosen = [(s, i) for i, s in enumerate(sides) if s]
                used = [r for _, i in chosen if i != 1 for r in self.claims[i]['refs']]
                if len(set(used)) == len(used) and len(chosen) > len(best):
                    best = chosen
            self.check(best, 2)

    def test_large_combined_pool(self):
        chosen = []
        for firm in range(1, 401):
            small = firm <= 180
            c, n, a, p, q = [self.row(firm, s, small) for s in (C, N, A, T, T)]
            cases = [('formed', c), ('passage', n), ('supplier_spend', n, p),
                     ('supplier_pair', a, c, q), ('fiscal_total', p, q), ('absent_year', c),
                     ('paid', p), ('paid', q), ('supplier_date', a, c), ('supplier_total', n, p, q),
                     ('supplier_spend', a, q), ('supplier_pair', n, c, p)]
            ids = [self.add(*parts, small=small) for parts in cases]
            pos = firm - (1 if small else 181)
            ends = (8, 18, 34, 42, 50, 60) if small else (25, 55, 120, 150, 170, 200)
            for k, end in enumerate(ends):
                if pos < end:
                    chosen.append((P if small else H, ids[k]))
                    break
        self.check(chosen, 95)


if __name__ == '__main__':
    unittest.main()
