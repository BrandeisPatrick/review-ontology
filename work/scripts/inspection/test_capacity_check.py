"""Invented records only. No files, credentials, providers or project data."""
import itertools
import unittest
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))

if __package__:
    from .capacity_check import _maximum, independently
else:
    from capacity_check import _maximum, independently


MIX = {
    'practice': dict(field=8, prose=10, two=16, longer=8, collection=8, missing=10),
    'hidden': dict(field=25, prose=30, two=65, longer=30, collection=20, missing=30),
}


class CapacityCheck(unittest.TestCase):
    def setUp(self):
        self.rows = []
        self.keys = []
        self.near = []
        self.changed = set()

    def add(self, source, *firms, practice=False, **changes):
        rid = 'row-' + str(len(self.rows))
        self.rows.append(dict(id=rid, source=source, set='practice' if practice else 'main only'))
        key = dict(id=rid, company_numbers=list(firms), suppliers_named=len(firms),
                   all_linked=True, linked_by_same_name=[], doubtful=[])
        key.update(changes)
        self.keys.append(key)
        return rid

    def result(self, mix=MIX, *, cautious=True, distinct=True):
        return independently(self.rows, self.keys[::-1], self.near, self.changed, mix,
                             cautious=cautious, distinct_sources=distinct)

    def test_full_sizes_and_main_includes_practice(self):
        for i in range(260):
            for source in ('contracts_register', 'contracts_finder', 'find_a_tender'):
                self.add(source, f'firm-{i}', practice=i < 60)
        available, maximum = self.result()
        self.assertEqual(maximum, 260)
        self.assertEqual(available, {(s, k): 60 if s == 'practice' else 260
                                     for s, counts in MIX.items() for k in counts})

    def test_joint_bottleneck_despite_enough_firms_and_individual_counts(self):
        self.add('find_a_tender', 'a', practice=True)
        self.add('payments', 'b')
        self.add('payments', 'c')
        mix = {'practice': {'prose': 1}, 'hidden': {'prose': 1, 'field': 1}}
        counts, maximum = self.result(mix)
        self.assertEqual(counts, {('practice', 'prose'): 1, ('hidden', 'prose'): 1,
                                  ('hidden', 'field'): 2})
        self.assertEqual(maximum, 2)

    def test_same_source_repeated_only_changes_links(self):
        for _ in range(3):
            self.add('contracts_finder', 'a', practice=True)
        for source in ('payments', 'ownership', 'company_register'):
            self.add(source, 'b', practice=True)
        self.add('contracts_register', 'c', practice=True)
        self.add('payments', 'c')
        strict, _ = self.result()
        relaxed, _ = self.result(distinct=False)
        for split in MIX:
            hidden = int(split == 'hidden')
            self.assertEqual({k: strict[split, k] for k in MIX[split]},
                             dict(field=2, prose=1, two=hidden, longer=0,
                                  collection=2 + hidden, missing=3))
            for k in MIX[split]:
                self.assertEqual(relaxed[split, k] - strict[split, k], int(k in ('two', 'longer')))

    def test_caution_filters_rows_and_keeps_other_links_of_same_firm(self):
        self.add('payments', 'a', 'b')
        self.add('payments', 'c', linked_by_same_name=['c'])
        self.add('payments', 'd', doubtful=[{'number': 'untrusted'}])
        self.add('payments', 'e', all_linked=False)
        self.add('payments', 'f', suppliers_named=2)
        self.add('payments', 'g', 'h', suppliers_named=1)
        self.changed.add(self.add('contracts_finder', 'i'))
        self.near.append({'ids': [self.add('payments', 'j'), self.add('payments', 'k')]})
        self.add('payments', 'i')
        self.add('payments', suppliers_named=1, all_linked=False)
        broad, _ = self.result(cautious=False)
        safe, _ = self.result()
        self.assertEqual([broad['hidden', k] for k in ('missing', 'two', 'field')], [11, 1, 11])
        self.assertEqual([safe['hidden', k] for k in ('missing', 'two', 'field')], [1, 0, 1])

    def test_empty_data_or_zero_demand(self):
        counts, maximum = self.result()
        self.assertEqual(len(counts), 12)
        self.assertEqual(sum(counts.values()) + maximum, 0)
        self.add('payments', 'a')
        self.assertEqual(self.result({'hidden': {'field': 0}}), ({('hidden', 'field'): 1}, 0))

    def test_invalid_references_and_duplicate_links_stop(self):
        rid = self.add('payments', 'a')
        self.near.append({'ids': [rid, 'absent']})
        with self.assertRaises(ValueError):
            self.result(cautious=False)
        self.near.clear()
        self.keys[0]['company_numbers'].append('a')
        with self.assertRaises(ValueError):
            self.result(cautious=False)
        self.keys.clear()
        with self.assertRaises(ValueError):
            self.result()

    def test_invalid_split_category_and_count_stop(self):
        for mix in ({'update': {'two': 1}}, {'hidden': {'unknown': 1}}, {'practice': {'field': -1}}):
            with self.assertRaises(ValueError):
                self.result(mix)
        self.add('payments', 'a')
        self.rows[0]['set'] = 'update'
        with self.assertRaises(ValueError):
            self.result()

    def test_all_small_neighborhoods_against_exhaustive_assignments(self):
        # Three firms, three groups, four slots. None means an unfilled slot.
        for masks in itertools.product(range(8), repeat=3):
            choices = [[None] + [i for i in range(3) if mask & (1 << i)]
                       for mask in (*masks, masks[-1])]
            best = 0
            for assignment in itertools.product(*choices):
                used = [i for i in assignment if i is not None]
                if len(set(used)) == len(used):
                    best = max(best, len(used))
            self.assertEqual(_maximum(zip((1, 1, 2), masks)), best)


if __name__ == '__main__':
    unittest.main()
