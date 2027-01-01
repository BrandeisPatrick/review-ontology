"""Development checks on ordinal IDs only. No test questions or study records."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conditions import InvalidTrials
from omissions import Search, summarize
import test_proofs


class OmissionChecks(unittest.TestCase):
    def setUp(self):
        self.fixture(3)

    def fixture(self, length):
        f = self.f = test_proofs.Proofs()
        f.make_fixture(length)
        self.rows = {}
        self.bound = f.bind()
        for q in f.items:
            if not q.omit:
                continue
            sizes = ('practice', 'main') if q.split == 'practice' else ('main',)
            for size in sizes:
                for removed in q.omit:
                    k = q.item, size, removed
                    examined = f.source[size] - {removed}
                    self.rows[k] = Search(self.bound, *k, examined, True,
                                          frozenset(), 'v' + str(len(self.rows)))
        self.p = next(k for k in self.rows if k[1] == 'practice')
        self.pfull = self.p[0], 'main', self.p[2]
        self.h = next(k for k in self.rows if k[0] in f.cohort)
        self.long = next(k for k in self.rows if k[0] in f.cohort
                         and len(f.items[int(k[0])].omit) == length)

    def check(self, rows=None, previous=frozenset()):
        f = self.f
        return summarize(f.items, f.accounts.values(), f.reviews.values(),
                         self.rows.values() if rows is None else rows, **f.source,
                         expected_roster=f.roster, expected_allocation=self.bound,
                         previous_reviews=previous)

    def shortcut(self, k, value):
        n = int(k[0])
        self.f.items[n] = replace(self.f.items[n], shortcut=value)

    def alternate(self, k, value):
        reviews = self.f.reviews
        reviews[k[:2]] = replace(reviews[k[:2]], alternate_survives=value)

    def test_four_record_boundary(self):
        self.fixture(4)
        out = self.check()
        self.assertEqual(out['source_searches_required'], 378)
        self.assertEqual(out['incomplete_source_searches'], 0)
        self.assertEqual(out['hidden_linked_with_structural_checks'], 95)

    def test_complete_both_sizes(self):
        out = self.check()
        self.assertEqual(out['source_searches_required'], 332)
        self.assertEqual(out['incomplete_source_searches'], 0)
        self.assertEqual(out['items_with_surviving_proof'], 0)
        self.assertEqual(out['hidden_linked_with_structural_checks'], 95)
        self.assertTrue(all(type(x) in (bool, int) for x in out.values()))

    def test_missing_row_in_larger_view(self):
        del self.rows[self.pfull]
        with self.assertRaisesRegex(InvalidTrials, 'shortcut disagrees'):
            self.check()
        self.shortcut(self.p, None)
        with self.assertRaisesRegex(InvalidTrials, 'alternative disagrees'):
            self.check()
        self.alternate(self.pfull, None)
        out = self.check()
        for k in ('missing_source_searches', 'incomplete_source_searches',
                  'open_linked_source_items', 'unresolved_alternate_proofs'):
            self.assertEqual(out[k], 1)

    def test_partial_search_cannot_establish_no_alternative(self):
        k = self.h
        self.rows[k] = replace(self.rows[k], examined=frozenset(), complete=False)
        self.shortcut(k, None)
        self.alternate(k, None)
        out = self.check()
        self.assertEqual(out['incomplete_source_searches'], 1)
        self.assertEqual(out['missing_source_searches'], 0)
        self.assertEqual(out['hidden_linked_with_structural_checks'], 94)

    def test_known_single_survives_incomplete_search(self):
        k = self.pfull
        self.rows[k] = replace(self.rows[k], complete=False, examined=frozenset({'2716'}),
                               witness=frozenset({'2716'}))
        for other in self.rows:
            if other[:2] == k[:2] and other != k:
                self.rows[other] = replace(self.rows[other], witness=frozenset({'2716'}))
        self.alternate(k, True)
        self.shortcut(k, True)
        out = self.check()
        self.assertEqual(out['items_with_single_proof'], 1)
        self.assertEqual(out['items_with_surviving_proof'], 1)
        self.assertEqual(out['incomplete_source_searches'], 1)
        self.assertEqual(out['reported_alternate_proofs'], 1)

    def test_witness_lengths_and_distinct_failed_items(self):
        for n, label in [(1,'single'), (2,'shorter'), (3,'same_length'), (4,'longer')]:
            k = self.long
            for key in self.rows:
                if key[:2] == k[:2]:
                    self.rows[key] = replace(self.rows[key], witness=frozenset(str(i) for i in range(n)))
            self.alternate(k, True)
            self.shortcut(k, n == 1)
            out = self.check()
            self.assertEqual(out['items_with_' + label + '_proof'], 1)
            self.assertEqual(out['items_with_surviving_proof'], 1)
            self.assertEqual(out['hidden_linked_with_structural_checks'], 94)
        other = next(key for key in self.rows if key[:2] == k[:2] and key != k)
        # This shorter route needs each of the other original contributions.
        witness = self.f.accounts[k[0]].records - {other[2]}
        self.rows[other] = replace(self.rows[other], witness=witness)
        out = self.check()
        self.assertEqual(out['items_with_surviving_proof'], 1)
        self.assertEqual(out['items_with_longer_proof'], 1)
        self.assertEqual(out['items_with_shorter_proof'], 1)

    def test_padded_single_or_multi_cannot_count_as_another_proof(self):
        k = self.h
        for short in (frozenset({'0'}), frozenset({'0','1'})):
            for key, row in self.rows.items():
                if key[:2] == k[:2]:
                    self.rows[key] = replace(row, witness=short, additional=(short | {'2'},))
            self.shortcut(k, len(short) == 1)
            self.alternate(k, True)
            with self.assertRaisesRegex(InvalidTrials, 'nested proofs'):
                self.check()

    def test_pooled_proofs_across_sizes_cannot_pad_the_same_proof(self):
        for key, row in self.rows.items():
            if key[0] == self.p[0]:
                other = (frozenset({'0','1'}),) if key[1]=='main' else ()
                self.rows[key] = replace(row, witness=frozenset({'0'}), additional=other)
                self.alternate(key, True)
        self.shortcut(self.p, True)
        with self.assertRaisesRegex(InvalidTrials, 'nested proofs'):
            self.check()

    def test_witness_must_be_seen_and_omitted_row_absent(self):
        k = self.p
        original = self.rows[k]
        for changes in (dict(examined=frozenset()), dict(complete=1),
                        dict(examined=original.examined | {k[2]}),
                        dict(examined=original.examined | {'2716'}),
                        dict(witness=frozenset({k[2]})), dict(witness=frozenset({'2716'}))):
            with self.subTest(change=next(iter(changes))):
                self.rows[k] = replace(original, **changes)
                with self.assertRaises(InvalidTrials):
                    self.check()

    def test_one_confirmed_shortcut_and_a_missing_omission(self):
        k = self.long
        for key in self.rows:
            if key[:2] == k[:2]:
                self.rows[key] = replace(self.rows[key], witness=frozenset({'0'}))
        self.shortcut(k, True)
        self.alternate(k, True)
        other = next(key for key in self.rows if key[:2] == k[:2] and key != k)
        del self.rows[other]
        out = self.check()
        self.assertEqual(out['items_with_single_proof'], 1)
        self.assertEqual(out['missing_source_searches'], 1)
        self.assertEqual(out['open_linked_source_items'], 1)
        self.assertEqual(out['reported_alternate_proofs'], 1)
        self.assertEqual(out['hidden_linked_with_structural_checks'], 94)

    def test_same_witness_cannot_disappear(self):
        k = self.pfull
        self.rows[k] = replace(self.rows[k], witness=frozenset({'2716'}), complete=False)
        self.shortcut(k, True)
        self.alternate(k, True)
        with self.assertRaisesRegex(InvalidTrials, 'surviving proof conflicts'):
            self.check()

    def test_smaller_witness_survives_expansion(self):
        k = self.p
        # The other proof row alone is enough. The other removal takes it away.
        witness = self.f.accounts[k[0]].records - {k[2]}
        self.rows[k] = replace(self.rows[k], witness=witness)
        self.shortcut(k, True)
        self.alternate(k, True)
        with self.assertRaisesRegex(InvalidTrials, 'surviving proof conflicts'):
            self.check()
        self.alternate(self.pfull, True)
        self.rows[self.pfull] = replace(self.rows[self.pfull], witness=witness | {'2716'})
        with self.assertRaisesRegex(InvalidTrials, 'surviving proof conflicts'):
            self.check()
        self.rows[self.pfull] = replace(self.rows[self.pfull], witness=witness)
        self.assertEqual(self.check()['items_with_single_proof'], 1)

    def test_version_and_unique_observation_keys(self):
        row = self.rows[self.h]
        with self.assertRaisesRegex(InvalidTrials, 'duplicate'):
            self.check([*self.rows.values(), row])
        with self.assertRaisesRegex(InvalidTrials, 'reused'):
            self.check(previous=frozenset({row.review}))
        for changes in (dict(item='999'), dict(size='practice'), dict(allocation='old'),
                        dict(review=self.rows[self.p].review), dict(omitted='9999')):
            self.rows[self.h] = replace(row, **changes)
            with self.assertRaises(InvalidTrials):
                self.check()

    def test_actual_review_missing(self):
        del self.f.reviews[self.h[:2]]
        out = self.check()
        self.assertEqual(out['open_linked_source_items'], 1)
        self.assertEqual(out['missing_verifications'], 1)
        self.assertEqual(out['hidden_linked_with_structural_checks'], 94)

    def test_field_or_notice_must_have_one_record(self):
        for item in ('0', '8'):
            original = self.f.accounts[item]
            self.f.accounts[item] = replace(original, records=original.records | {'1234'})
            self.f.new_fixture_reviews()
            with self.assertRaisesRegex(InvalidTrials, 'exactly one'):
                self.f.check()
            self.f.accounts[item] = original


if __name__ == '__main__':
    unittest.main()
