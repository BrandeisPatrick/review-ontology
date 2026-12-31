"""Synthetic-only tests for the two paired-slot diagnostic."""
from collections import Counter
from itertools import combinations_with_replacement, permutations
import unittest

if __package__:
    from .reuse_check import _paired, independently
else:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from reuse_check import _paired, independently


MIX = {
    'practice': dict(field=8, prose=10, two=16, longer=8, collection=8, missing=10),
    'hidden': dict(field=25, prose=30, two=65, longer=30, collection=20, missing=30),
}
FINDER, TENDER, CONTRACT = 'contracts_finder', 'find_a_tender', 'contracts_register'
PAY, OWNER = 'payments', 'ownership'


class ReuseCheck(unittest.TestCase):
    def setUp(self):
        self.rows, self.keys, self.near, self.changed = [], [], [], set()

    def add(self, firm, *sources, practice=False):
        for source in sources:
            rid = f'row-{len(self.rows)}'
            self.rows.append(dict(id=rid, source=source, set='practice' if practice else 'main only'))
            self.keys.append(dict(id=rid, suppliers_named=1, company_numbers=[firm],
                                  all_linked=True, linked_by_same_name=[], doubtful=[]))

    def result(self, pairs=None, mix=MIX):
        return independently(self.rows, self.keys[::-1], self.near, self.changed, mix,
                             expected_pairs=pairs)

    def test_composite_matches_direct_enumeration_of_record_triples(self):
        for length in range(6):
            for records in combinations_with_replacement((FINDER, TENDER, CONTRACT, PAY, OWNER), length):
                # Permutations pick distinct positions even for identical source types.
                feasible = any(a in (FINDER, TENDER) and b in (CONTRACT, FINDER, TENDER) and b != c
                               for a, b, c in permutations(records, 3))
                self.assertEqual(_paired(Counter(records)), feasible, records)

    def test_exact_quotas_and_two_distinct_firms(self):
        for i in range(60):
            self.add(f'p-{i}', FINDER, PAY, OWNER, practice=True)
        for n, sources in ((28, (FINDER,)), (63, (CONTRACT, PAY)), (30, (CONTRACT, OWNER, PAY)),
                           (20, (PAY, PAY)), (55, (PAY,))):
            for _ in range(n):
                self.add(f'h-{len(self.rows)}', *sources)
        self.add('01', FINDER, FINDER, PAY)
        self.add('1', TENDER, CONTRACT, PAY)
        counts, maximum = self.result({'01', '1'})
        self.assertEqual(len(counts), 13)
        self.assertEqual(counts['hidden', 'pair'], 2)
        self.assertEqual(maximum, 258)
        # Keep all the ordinary slots feasible, but remove the second pair.
        self.changed.add(self.rows[-1]['id'])
        self.assertEqual(self.result({'01'})[1], 257)

    def test_no_pair_firm_can_also_fill_a_practice_slot(self):
        for i in range(60):
            self.add(f'p-{i}', FINDER, PAY, OWNER, practice=True)
        for i in range(200):
            self.add(f'h-{i}', FINDER, PAY, OWNER)
        self.add('p-0', CONTRACT)
        self.add('p-1', CONTRACT)
        counts, maximum = self.result({'p-0', 'p-1'})
        self.assertEqual([counts['practice', k] for k in MIX['practice']], [60] * 6)
        self.assertEqual([counts['hidden', k] for k in MIX['hidden']], [260] * 6)
        self.assertEqual(maximum, 256)

    def test_cautious_filter_applies_to_every_record(self):
        for i, edits in enumerate((dict(suppliers_named=2), dict(company_numbers=['x', 'y']),
                                   dict(all_linked=False), dict(doubtful=[{'number': 'x'}]),
                                   dict(linked_by_same_name=['4']))):
            self.add(str(i), TENDER, CONTRACT, PAY)
            self.keys[-1].update(edits)
        self.add('changed', CONTRACT, PAY, FINDER)
        self.changed.add(self.rows[-1]['id'])
        self.add('near-a', FINDER, PAY, CONTRACT)
        self.add('near-b', FINDER, PAY, CONTRACT)
        self.near.append(dict(ids=[self.rows[-4]['id'], self.rows[-1]['id']]))
        counts, _ = self.result(set())
        self.assertEqual(counts['hidden', 'pair'], 0)
        self.assertEqual(counts['hidden', 'two'], 8)
        self.assertEqual(counts['practice', 'missing'], 0)

    def test_exact_identity_comparison_and_private_failure(self):
        self.add('first', FINDER, PAY, TENDER)
        for wrong in (set(), {'second'}, {'first', 'second'}):
            with self.assertRaisesRegex(ValueError, '^composite opportunity mismatch$'):
                self.result(wrong)
        self.assertEqual(self.result({'first'}), self.result())

    def test_empty_and_inconsistent_inputs(self):
        self.assertEqual(self.result(set())[1], 0)
        with self.assertRaises(ValueError):
            self.result(mix={**MIX, 'hidden': dict(MIX['hidden'], prose=28)})
        self.add('x', FINDER, PAY)
        self.rows[0]['id'] = self.rows[1]['id']
        with self.assertRaises(ValueError):
            self.result()


if __name__ == '__main__':
    unittest.main()
