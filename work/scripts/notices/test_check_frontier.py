"""Invented profiles only. Run directly with python3 -I -B."""
from itertools import product
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch


here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent / 'proposals')]
import check_frontier as checker


P, H = 'practice', 'hidden'
C, N, T, A = 'company_register', 'contracts_finder', 'payments', 'contracts_register'
LINKED = {'age', 'supplier_spend', 'supplier_date', 'supplier_pair', 'supplier_total'}


def exhaustive(rows, claims):
    """Enumerate all assignments directly. No quota can bind below 8 items."""
    assert len(claims) < 8
    firms = [rows[c['refs'][0]]['firm'] for c in claims]
    linked = len({f for f, c in zip(firms, claims) if c['op'] in LINKED})
    best, winner = (0, 0, 0), []
    for sides in product((None, P, H), repeat=len(claims)):
        picked = [(s, i) for i, s in enumerate(sides) if s]
        if any(s == P and not claims[i]['small'] for s, i in picked):
            continue
        practice = {firms[i] for s, i in picked if s == P}
        hidden = [firms[i] for s, i in picked if s == H]
        if practice.intersection(hidden) or any(hidden.count(f) > 2 for f in hidden):
            continue
        tokens = []
        for _, i in picked:
            if claims[i]['op'] == 'absent_year':
                tokens.append(('absent', firms[i]))
            else:
                tokens.extend(claims[i]['refs'])
        if len(tokens) != len(set(tokens)):
            continue
        ages = [s for s, i in picked if claims[i]['op'] == 'age']
        score = (len(picked), -len(ages), -ages.count(H))
        if score > best:
            best, winner = score, picked
    return winner, linked


class Check(unittest.TestCase):
    def setUp(self):
        self.rows, self.claims = [], []

    def row(self, firm, source, small=True):
        self.rows.append(dict(firm=firm, source=source, flags=0, practice=small))
        return len(self.rows) - 1

    def add(self, op, *refs, small=True):
        self.claims.append(dict(op=op, refs=list(refs), small=small))
        return len(self.claims) - 1

    def verify(self, selected, linked, **overrides):
        ages = [s for s, i in selected if self.claims[i]['op'] == 'age']
        values = dict(floor=50 if linked >= 50 else 0, maximum=len(selected),
                      linked_bound=linked, age=len(ages), hidden_age=ages.count(H))
        values.update(overrides)
        return checker.verify(self.rows, iter(self.claims), iter(selected), **values)

    def check(self, selected, linked=0):
        self.assertIs(self.verify(selected, linked), True)

    def reject(self, selected, linked=0, **overrides):
        with self.assertRaises(ValueError) as err:
            self.verify(selected, linked, **overrides)
        self.assertEqual(err.exception.args, ())

    def test_empty_and_invalid(self):
        with patch.object(checker, 'milp') as solve:
            self.check([])
            solve.assert_not_called()
        c, t = self.row(1, C), self.row(1, T)
        self.add('age', c, t)
        chosen = [(P, 0)]
        self.check(chosen, 1)
        for key, wrong in [('age', 0), ('age', 2), ('hidden_age', 1), ('hidden_age', -1),
                           ('maximum', True), ('age', True), ('floor', False),
                           ('linked_bound', 1.0), ('hidden_age', False),
                           ('linked_bound', 2), ('floor', 50)]:
            self.reject(chosen, 1, **{key: wrong})
        for invalid in ([('other', 0)], [(P, True)], [(H, -1)], [(P, 1)], [(P, 0, 1)]):
            with self.assertRaises(ValueError):
                checker.verify(self.rows, self.claims, invalid, 0, 1, 1, 1, 0)
        for key, bad in [('firm', 2), ('firm', True), ('flags', 1),
                         ('source', C), ('practice', False)]:
            old = self.rows[t][key]
            self.rows[t][key] = bad
            self.reject(chosen, 1)
            self.rows[t][key] = old
        for refs in ([t, c], [c, c], [c, False], [c, -1], [], (c, t)):
            self.claims[0]['refs'] = refs
            self.reject(chosen, 1)

    def test_three_priorities_and_single_solve(self):
        c, t = self.row(1, C), self.row(1, T)
        self.add('age', c, t)
        with patch.object(checker, 'milp', wraps=checker.milp) as solve:
            self.check([(P, 0)], 1)
            self.assertEqual(solve.call_count, 1)
        self.reject([(H, 0)], 1)
        self.reject([], 1)
        d, u = self.row(1, C), self.row(1, T)
        self.add('age', d, u)
        self.add('fiscal_total', t, u)
        self.check([(P, 0), (P, 1)], 1)
        self.reject([(P, 2)], 1)
        # One hidden age beats two practice ages at equal size.
        self.add('supplier_spend', self.row(1, N), t, small=False)
        self.check([(H, 1), (H, 3)], 1)
        self.reject([(P, 0), (P, 1)], 1)

    def test_ties_tokens_and_split(self):
        c, t = self.row(1, C), self.row(1, T)
        self.add('age', c, t)
        self.add('absent_year', c)
        self.add('absent_year', c)
        self.add('age', c, t)
        self.check([(P, 0), (P, 1)], 1)
        self.check([(P, 2), (P, 3)], 1)
        for bad in ([(P, 0), (P, 3)], [(P, 0), (P, 0)], [(H, 1), (H, 2)],
                    [(P, 0), (H, 1)]):
            self.reject(bad, 1)
        self.add('paid', self.row(1, T))
        self.check([(P, 0), (P, 1), (P, 4)], 1)
        self.reject([(H, 0), (H, 1), (H, 4)], 1)
        self.claims[4]['small'] = False
        self.check([(H, 1), (H, 4)], 1)
        self.reject([(P, 1), (P, 4)], 1)

    def test_new_operations_share_notice(self):
        n = self.row(1, 'find_a_tender')
        for op in ('continuation', 'expansion', 'named'):
            self.add(op, n)
        for i in range(3):
            self.check([(H, i)])
            self.check([(P, i)])
        self.reject([(P, 0), (P, 2)])
        self.rows[n]['source'] = A
        self.reject([(H, 1)])

    def test_floor_and_distinct_firms(self):
        c, t = self.row(1, C), self.row(1, T)
        first = self.add('age', c, t)
        other = [(P, self.add('formed', c)), (P, self.add('paid', t))]
        chosen = []
        for f in range(2, 51):
            chosen.append((H, self.add('age', self.row(f, C), self.row(f, T), small=False)))
            if f == 49:
                self.check(chosen + other, 49)
                self.reject(chosen + [(H, first)], 49)
        self.check(chosen + [(H, first)], 50)
        self.reject(chosen + other, 50)
        self.reject(chosen + [(H, first)], 50, floor=0)
        extra = (H, self.add('age', self.row(2, C), self.row(2, T), small=False))
        self.check(chosen + [extra, (H, first)], 50)
        self.reject(chosen + [extra], 50)

    def test_shared_quotas_and_full_capacity(self):
        chosen = []
        patterns = [('formed', C), ('named', N), ('age', C, T),
                    ('supplier_pair', A, C, T), ('fiscal_total', T, T), ('absent_year', C)]
        for side, sizes in [(P, (8, 10, 16, 8, 8, 10)), (H, (25, 30, 65, 30, 20, 30))]:
            for (op, *roles), count in zip(patterns, sizes, strict=True):
                for i in range(count):
                    firm = len(chosen) + 1
                    code, sources = op, roles
                    if side == H and op == 'age' and i < 5:
                        code, sources = 'supplier_date', (A, C)
                        replace = len(chosen)
                    refs = [self.row(firm, s, side == P) for s in sources]
                    chosen.append((side, self.add(code, *refs, small=side == P)))
        extra = (H, self.add('age', self.row(261, C), self.row(261, T), small=False))
        self.check(chosen, 95)
        self.reject(chosen[:-1] + [extra], 95)
        chosen[replace] = extra
        self.reject(chosen, 95)

    def test_hidden_profile_multiplicities_with_shared_quota(self):
        regular, ages = [], []
        for firm in range(1, 41):
            n, c, d, t = (self.row(firm, s, False) for s in (N, C, C, T))
            regular.append((H, self.add('supplier_date', n, c, small=False)))
            ages.append((H, self.add('age', d, t, small=False)))
            for _ in range(60):
                self.add('age', d, t, small=False)
        self.check(regular + ages[:25], 40)
        self.check(regular + ages[-25:], 40)
        self.reject(regular + ages[:26], 40)
        self.reject(regular[1:] + ages[:26], 40)

    def test_exact_small_enumerations(self):
        c, n, t, q = (self.row(1, source) for source in (C, N, T, T))
        d, m, u = (self.row(2, source) for source in (C, N, T))
        for cases in [
                [('age', c, t), ('supplier_date', n, c), ('supplier_spend', n, t),
                 ('continuation', n), ('absent_year', c), ('paid', q), ('age', d, u)],
                [('age', c, t), ('age', c, q), ('supplier_total', n, t, q),
                 ('expansion', n), ('fiscal_total', t, q), ('age', d, u), ('named', m)],
                [('age', c, t), ('age', c, t), ('absent_year', c), ('absent_year', c),
                 ('supplier_pair', m, d, u), ('age', d, u), ('term', m)]]:
            self.claims.clear()
            for case in cases:
                self.add(*case)
            for mask in (0, 1, 5, 19, 42, 61, 85, 103, 123, 127):
                for i, item in enumerate(self.claims):
                    item['small'] = bool(mask & (1 << i))
                self.check(*exhaustive(self.rows, self.claims))

    def test_uncertified_solver_fails_closed(self):
        self.add('age', self.row(1, C), self.row(1, T), small=False)
        loss = checker._loss(1, 1, 1)
        valid = dict(success=True, status=0, fun=loss, mip_dual_bound=loss, mip_gap=0, x=[1])
        for key, bad in [('status', 1), ('success', False), ('success', 'invalid'),
                         ('mip_gap', 0.01),
                         ('mip_dual_bound', loss - 1), ('fun', loss + 1),
                         ('fun', float('nan')), ('x', [1.5]), ('x', [0]), ('x', [2]),
                         ('x', [float('inf')]), ('x', []), ('x', [[1]])]:
            result = SimpleNamespace(**{**valid, key: bad})
            with patch.object(checker, 'milp', return_value=result):
                with self.assertRaises(RuntimeError) as err:
                    self.check([(H, 0)], 1)
                self.assertEqual(err.exception.args, ())
        # Both singleton profiles are within their individual bounds but
        # violate the group limit. A fabricated equal dual must not suffice.
        self.add('formed', 0, small=False)
        loss = checker._loss(2, 1, 1)
        result = SimpleNamespace(success=True, status=0, fun=loss, mip_dual_bound=loss,
                                 mip_gap=0, x=[1, 1])
        with patch.object(checker, 'milp', return_value=result):
            with self.assertRaises(RuntimeError):
                self.check([(H, 1)], 1)


if __name__ == '__main__':
    unittest.main()
