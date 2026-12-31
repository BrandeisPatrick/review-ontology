"""Bookkeeping fixtures using ordinal IDs only, with no benchmark content."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conditions import Item, Trial, InvalidTrials, audit as check_round, roster_id


def catalog(long_size=3):
    items = []
    for split, sizes in [('practice', (8, 10, 16, 8, 8, 10)),
                         ('hidden', (25, 30, 65, 30, 20, 30))]:
        for kind, n in zip(('field','prose','two','longer','collection','missing'), sizes, strict=True):
            targets = {'two': 2, 'longer': long_size}.get(kind, 0)
            for _ in range(n):
                i = str(len(items))
                items.append(Item(i, split, kind, tuple(f'r{k}' for k in range(targets)),
                                  False if targets else None))
    return tuple(items)


def complete(items):
    return [Trial(item.item, condition, s, str(k), True, False)
            for k, (item,condition,s) in enumerate(
                (x, c, j) for x in items for c in x.conditions() for j in (1,2,3))]


def audit(items, trials):
    return check_round(items,trials,expected_roster=roster_id(items))


class Conditions(unittest.TestCase):
    def setUp(self):
        self.items = catalog()
        self.trials = complete(self.items)
        self.linked = [x for x in self.items if x.omit]

    def test_full_denominator(self):
        for n, total in [(3,1488),(4,1602)]:
            items = catalog(n)
            result = audit(items, [])
            self.assertEqual(result.required_slots, total)
            self.assertEqual(result.no_record_slots, 660)
            self.assertEqual(result.counts()['unresolved_slots'], total)
            self.assertIsNone(result.counts()['rewrite_required'])
            self.assertEqual(result.counts()['unresolved_items'], 220)
        self.assertEqual(audit(self.items,self.trials).counts()['unresolved_items'], 0)

    def test_mixed_conditions_and_repeated_failures(self):
        item = self.linked[0].item
        split = [replace(t,correct=True) if t.item==item and t.slot==1 else t for t in self.trials]
        self.assertFalse(audit(self.items,split).by_item[item].replace)
        many = [replace(t,correct=True) if t.item==item and t.slot==2 else t for t in split]
        counts = audit(self.items, many).counts()
        self.assertEqual((counts['failed_a'], counts['failed_b'], counts['distinct_replacements']),
                         (1,1,1))

    def test_explicit_unfinished_and_absent(self):
        first = self.trials[0].item
        revised = [replace(t, correct=True if t.slot < 3 else None) if t.item==first else t
                   for t in self.trials]
        for trials in (revised, revised[:2]+revised[3:]):
            result = audit(self.items,trials).by_item[first]
            self.assertTrue(result.replace)
            self.assertEqual(result.unresolved_slots, 1)

    def test_shortcut_and_rewrite_boundary(self):
        for count, required in [(29, False),(30, True)]:
            failures = {x.item for x in self.linked[:count]}
            items = [replace(x,shortcut=True) if x.item in failures else x for x in self.items]
            trials = [replace(t,correct=True) if t.omitted is None else t for t in self.trials]
            result = audit(items,trials).counts()
            self.assertEqual(result['failed_a'],count)
            self.assertEqual(result['failed_b'],220)
            self.assertIs(result['rewrite_required'], required)
            if required:
                self.assertTrue(audit(items,[]).counts()['rewrite_required'])

    def test_no_record_gaps_do_not_change_part_a(self):
        counts=audit(self.items,[t for t in self.trials if t.omitted is not None]).counts()
        self.assertIs(counts['rewrite_required'],False)
        self.assertEqual(counts['open_no_record_slots'],660)
        self.assertEqual(counts['open_omission_slots'],0)
        self.assertEqual(counts['unresolved_items'],220)
        other=audit(self.items,[t for t in self.trials if t.omitted is None]).counts()
        self.assertIsNone(other['rewrite_required'])
        self.assertEqual(other['open_no_record_slots'],0)

    def test_unverified_shortcut(self):
        unresolved=[replace(x,shortcut=None) if x.omit else x for x in self.items]
        counts=audit(unresolved,self.trials).counts()
        self.assertEqual(counts['unchecked_shortcuts'],119)
        self.assertEqual(counts['unresolved_items'],119)
        self.assertIsNone(counts['rewrite_required'])

    def test_conflicting_slots_and_receipts(self):
        a,b = self.trials[:2]
        for changed in [replace(b,slot=a.slot),replace(b,receipt=a.receipt),replace(b,correct=0),
                        replace(b,slot=True),replace(b,fresh=False),replace(b,receipt=''),
                        replace(b,item=self.items[-1].item),replace(b,omitted='not required')]:
            with self.assertRaises(InvalidTrials):
                audit(self.items,[a,changed])

    def test_roster_bound_before_attempts(self):
        saved=roster_id(self.items)
        self.assertEqual(saved,roster_id(reversed(self.items)))
        changed=(replace(self.items[0],item='other'),)+self.items[1:]
        with self.assertRaises(InvalidTrials):
            check_round(changed,[],expected_roster=saved)
        flags=[replace(x,shortcut=True) if x.omit else x for x in self.items]
        self.assertTrue(check_round(flags,[],expected_roster=saved).counts()['rewrite_required'])

    def test_incorrect_inventory(self):
        for items in [self.items[:-1],self.items+(self.items[0],),catalog(5),
                      (replace(self.items[0],kind='prose'),)+self.items[1:],
                      (replace(self.items[0],omit=('r',)),)+self.items[1:]]:
            with self.assertRaises(InvalidTrials):
                audit(items,[])


if __name__ == '__main__':
    unittest.main()
