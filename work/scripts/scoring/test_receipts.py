"""No real prompts, private files, provider IDs, calls or study outcomes."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conditions import InvalidTrials
from receipts import Plan, Request, Delivery, Judgment, prepare, reconcile
import test_omissions


def token(*parts):
    return sha256(repr(parts).encode()).hexdigest()


class ReceiptChecks(unittest.TestCase):
    def setUp(self):
        fixture = test_omissions.OmissionChecks()
        fixture.setUp()
        self.searches = fixture.rows
        self.f = f = fixture.f
        req = []
        for i in f.items:
            for c in i.conditions():
                evidence = () if c is None else tuple(sorted(set(i.omit) - {c}, key=int))
                req.append(Request(i.item, c, evidence, token(i.item), token(i.item, c)))
        self.plan = Plan(f.roster, f.bind(), 'run1', token('settings'),
                         tuple(map(str, range(2717))), tuple(req))
        self.issue_fixture('r')

    def issue_fixture(self, label):
        self.manifest = self.build()
        self.arrivals = [Delivery(s.ticket, s.body_hash, label+str(k), token('same'), True)
                         for k, s in enumerate(self.manifest.slots)]
        self.grades = [Judgment(d.ticket, d.receipt, d.reply_hash, False) for d in self.arrivals]

    def build(self):
        return prepare(self.f.items, self.f.accounts.values(), self.plan, **self.f.source)

    def report(self, prior=frozenset()):
        f = self.f
        return reconcile(f.items, f.accounts.values(), f.reviews.values(), self.searches.values(),
                         self.plan, self.arrivals, self.grades, **f.source,
                         expected_digest=self.manifest.digest, previous_receipts=prior,
                         previous_reviews=frozenset())

    def test_complete_even_if_reply_bytes_repeat(self):
        out = self.report()
        self.assertEqual(out['trials']['required_slots'], 1488)
        self.assertEqual(out['trials']['unresolved_slots'], 0)
        self.assertEqual(out['sources']['source_searches_required'], 332)
        self.assertEqual(len({s.ticket for s in self.manifest.slots}), 1488)
        self.assertTrue(all(type(n) in (bool, int) for d in out.values() for n in d.values()))

    def test_missing_deliveries_and_ungraded_replies(self):
        self.arrivals.pop()
        self.grades = self.grades[:-2]
        self.grades[0] = replace(self.grades[0], correct=None)
        counts = self.report()['trials']
        self.assertEqual(counts['unresolved_slots'], 3)
        self.assertEqual(counts['delivered_without_grade'], 2)
        self.assertEqual(counts['missing_deliveries'], 1)

    def test_confirmed_failure_despite_missing_third(self):
        k = next(j for j, s in enumerate(self.manifest.slots) if s.omitted is not None)
        for index in (k, k+1):
            answer = token('right')
            self.arrivals[index] = replace(self.arrivals[index], reply_hash=answer)
            self.grades[index] = replace(self.grades[index], reply_hash=answer, correct=True)
        del self.grades[k+2]
        counts = self.report()['trials']
        self.assertEqual(counts['failed_a'], 1)
        self.assertEqual(counts['open_omission_slots'], 1)
        self.assertIsNone(counts['rewrite_required'])

    def test_duplicate_or_earlier_receipt(self):
        with self.assertRaisesRegex(InvalidTrials, 'reused receipt'):
            self.report(frozenset({self.arrivals[0].receipt}))
        self.arrivals[1] = replace(self.arrivals[1], receipt=self.arrivals[0].receipt)
        with self.assertRaisesRegex(InvalidTrials, 'reused receipt'):
            self.report()

    def test_mismatched_deliveries(self):
        d = self.arrivals[0]
        for update in (dict(fresh=False), dict(ticket=token(2,3)), dict(receipt=' '),
                       dict(ticket=self.arrivals[1].ticket), dict(body_hash=token('other')),
                       dict(reply_hash='bad')):
            self.arrivals[0] = replace(d, **update)
            with self.assertRaises(InvalidTrials):
                self.report()

    def test_misattributed_or_duplicate_grade(self):
        j = self.grades[0]
        for update in (dict(ticket=self.grades[1].ticket), dict(ticket=token('elsewhere')),
                       dict(receipt=self.grades[1].receipt), dict(reply_hash=token('other')),
                       dict(correct=0)):
            self.grades[0] = replace(j, **update)
            with self.assertRaises(InvalidTrials):
                self.report()

    def test_settings_run_key_and_payload_changes(self):
        p = self.plan
        changed = replace(p.requests[0], body_hash=token('other'))
        for update in (dict(settings_hash=token(55)), dict(run='next'),
                       dict(requests=(changed,)+p.requests[1:])):
            self.plan = replace(p, **update)
            with self.assertRaisesRegex(InvalidTrials, 'wrong archived'):
                self.report()
        self.plan = p
        self.f.accounts['0'] = replace(self.f.accounts['0'], key_digest=token('updated'))
        with self.assertRaisesRegex(InvalidTrials, 'allocation changed'):
            self.build()

    def test_contradictory_or_repeated_inputs_across_questions(self):
        p = self.plan
        r, other = p.requests[:2]
        self.plan = replace(p, requests=(r, replace(other, body_hash=r.body_hash))+p.requests[2:])
        with self.assertRaisesRegex(InvalidTrials, 'one payload'):
            self.build()
        self.plan = replace(p, requests=(r, replace(r, item=other.item))+p.requests[2:])
        self.manifest = self.build()
        self.arrivals, self.grades = [], []
        review = self.report()['review']
        self.assertEqual(review['duplicate_request_bodies'], 1)
        self.assertTrue(review['incomplete_or_unresolved'])

    def test_same_content_under_different_request_wrappers(self):
        p = self.plan
        first, second = p.requests[:2]
        altered = replace(second, question_hash=first.question_hash)
        self.plan = replace(p, requests=(first, altered) + p.requests[2:])
        self.issue_fixture('new')
        out = self.report()
        self.assertEqual(out['review']['duplicate_answerable_questions'], 1)
        self.assertEqual(out['review']['duplicate_request_bodies'], 0)
        self.assertTrue(out['review']['incomplete_or_unresolved'])
        self.assertIsNone(out['review']['rewrite_with_source_checks'])

    def test_all_95_links_can_still_fall_short_on_distinct_suppliers(self):
        for n in (48, 49, 50):
            for j, q in enumerate(self.f.cohort):
                firm = frozenset({'firm' + str(j % n)})
                self.f.accounts[q] = replace(self.f.accounts[q], suppliers=firm, support=firm)
            self.f.new_fixture_reviews()
            self.plan = replace(self.plan, allocation=self.f.bind())
            self.searches = {k: test_omissions.Search(
                self.plan.allocation, *k, self.f.source[k[1]] - {k[2]}, True,
                frozenset(), 's' + str(n) + '-' + str(j))
                for j, k in enumerate(self.searches)}
            self.issue_fixture(str(n) + '-')
            result = self.report()
            self.assertEqual(result['sources']['hidden_linked_with_structural_checks'], 95)
            self.assertEqual(result['sources']['hidden_suppliers_over_two'], 0)
            self.assertEqual(result['sources']['hidden_distinct_linked_support'], n)
            self.assertIs(result['review']['linked_suppliers_below_50'], n < 50)
            self.assertFalse(result['review']['incomplete_or_unresolved'])

    def test_floor_warning_is_not_hidden_by_complete_trials(self):
        for item in self.f.cohort[49:]:
            del self.f.reviews[item, 'main']
        result = self.report()
        self.assertTrue(result['review']['linked_suppliers_below_50'])
        self.assertFalse(result['review']['support_below_150'])
        self.assertEqual(result['trials']['unresolved_slots'], 0)
        self.assertTrue(result['review']['incomplete_or_unresolved'])

    def test_equal_replies_conflicting_definite_grades(self):
        self.grades[1] = replace(self.grades[1], correct=True)
        with self.assertRaisesRegex(InvalidTrials, 'conflicting grades'):
            self.report()
        self.grades[1] = replace(self.grades[1], correct=None)
        self.assertEqual(self.report()['trials']['unresolved_slots'], 1)

    def test_complete_search_can_still_report_a_source_failure(self):
        k = '60', 'main'
        self.f.reviews[k] = replace(self.f.reviews[k], same_answer=False)
        out = self.report()
        self.assertFalse(out['review']['incomplete_or_unresolved'])
        self.assertTrue(out['review']['known_source_failures'])
        self.assertEqual(out['sources']['failed_answer_checks'], 1)

    def test_complete_trials_cannot_close_an_unfinished_source_review(self):
        k = next(k for k in self.searches if k[0] in self.f.cohort)
        for key in self.searches:
            if key[:2] == k[:2]:
                self.searches[key] = replace(self.searches[key], witness=frozenset({'0'}))
        self.searches[k] = replace(self.searches[k], complete=False)
        self.f.items[int(k[0])] = replace(self.f.items[int(k[0])], shortcut=True)
        self.f.reviews[k[:2]] = replace(self.f.reviews[k[:2]], alternate_survives=True)
        out = self.report()
        self.assertEqual(out['trials']['failed_a'], 1)
        self.assertTrue(out['review']['known_source_failures'])
        self.assertIs(out['trials']['rewrite_required'], False)
        self.assertIsNone(out['review']['rewrite_with_source_checks'])
        self.assertIs(out['review']['incomplete_or_unresolved'], True)

    def test_distinct_link_failures_trigger_regardless_of_part_b(self):
        for n in (29, 30):
            cases = set(self.f.cohort[:n])
            for j, slot in enumerate(self.manifest.slots):
                if slot.item in cases:
                    self.grades[j] = replace(self.grades[j], correct=True)
            result = self.report()
            self.assertEqual(result['trials']['failed_a'], n)
            self.assertEqual(result['trials']['failed_b'], n)
            self.assertEqual(result['trials']['distinct_replacements'], n)
            self.assertIs(result['review']['rewrite_with_source_checks'], n == 30)
        del self.f.reviews[self.f.cohort[-1], 'main']
        out = self.report()
        self.assertTrue(out['review']['incomplete_or_unresolved'])
        self.assertIs(out['review']['rewrite_with_source_checks'], True)

    def mark_path(self, q, route, *, size='main', additional=(), complete=True):
        rows = [k for k in self.searches if k[:2] == (q, size)]
        self.assertTrue(rows)
        for k in rows:
            self.searches[k] = replace(self.searches[k], witness=frozenset(route),
                                       additional=additional, complete=complete)
        item = self.f.items[int(q)]
        self.f.items[int(q)] = replace(item, shortcut=True if len(route) == 1 else (
            item.shortcut if complete else None))
        row = self.f.reviews[q, size]
        self.f.reviews[q, size] = replace(row, alternate_survives=True)

    def test_alternate_proof_does_not_convert_29_distinct_failures_to_30(self):
        q = self.f.cohort[-1]
        self.mark_path(q, ('0', '1'))
        for n in (29, 30):
            failed = set(self.f.cohort[:n])
            for j, slot in enumerate(self.manifest.slots):
                if slot.item in failed:
                    self.grades[j] = replace(self.grades[j], correct=True)
            result = self.report()
            self.assertEqual(result['trials']['failed_a'], n)
            self.assertEqual(result['review']['distinct_replacements'], n+1)
            self.assertEqual(result['review']['additional_multi_record_replacements'], 1)
            self.assertIs(result['review']['rewrite_with_source_checks'], n == 30)
            self.assertTrue(result['review']['known_source_failures'])
            self.assertFalse(result['review']['incomplete_or_unresolved'])

    def test_practice_proof_in_main_only_then_both_sizes_is_one_replacement(self):
        q = next(i.item for i in self.f.items if i.split == 'practice' and i.omit)
        self.mark_path(q, ('2450','2451','2452','2453'))
        out = self.report()
        self.assertEqual(out['sources']['items_with_multi_record_proof'], 1)
        self.assertEqual(out['review']['distinct_replacements'], 1)
        self.assertEqual(out['trials']['failed_a'], 0)
        self.mark_path(q, ('0','1'), size='practice')
        self.mark_path(q, ('0','1'), additional=(frozenset(('2450','2451','2452','2453')),))
        out = self.report()
        self.assertEqual(out['review']['distinct_replacements'], 1)
        self.assertEqual(out['sources']['items_with_multi_record_proof'], 1)

    def test_shortcut_plus_multi_and_both_trial_failures_count_once(self):
        q = self.f.cohort[0]
        self.mark_path(q, ('0',), additional=(frozenset(('1','2')),))
        for j, slot in enumerate(self.manifest.slots):
            if slot.item == q:
                self.grades[j] = replace(self.grades[j], correct=True)
        result = self.report()
        self.assertEqual(result['sources']['items_with_single_proof'], 1)
        self.assertEqual(result['sources']['items_with_multi_record_proof'], 1)
        self.assertEqual(result['trials']['failed_a'], 1)
        self.assertEqual(result['trials']['failed_b'], 1)
        self.assertEqual(result['review']['distinct_replacements'], 1)
        self.assertEqual(result['review']['overlapping_multi_record_replacements'], 1)
        self.assertEqual(result['review']['additional_multi_record_replacements'], 0)

        linked = result['linked_causes']
        self.assertEqual(linked['original_linked'],119)
        self.assertEqual(linked['omission_conditions_positive'],2)
        for name in ('omission_positive','single_record','multi_record','omission_and_single',
                     'omission_and_multi','single_and_multi','all_three','any_linked_cause',
                     'no_record_positive','no_record_and_linked_cause'):
            self.assertEqual(linked[name],1)

    def test_omissions_count_questions_once_and_preserve_gaps(self):
        a,b,c,d = self.f.cohort[:4]
        self.mark_path(c, ('0',))
        self.mark_path(d, ('1','2'))
        for j,slot in enumerate(self.manifest.slots):
            if slot.item not in (a,b) or slot.omitted is None:
                continue
            # One correct per omission on b must never be pooled across omissions.
            if slot.index <= (2 if slot.item == a else 1):
                h = token('positive')
                self.arrivals[j] = replace(self.arrivals[j],reply_hash=h)
                self.grades[j] = replace(self.grades[j],reply_hash=h,correct=True)
            elif slot.item == a:
                self.grades[j] = replace(self.grades[j],correct=None)
        out = self.report()
        causes = out['linked_causes']
        self.assertEqual(causes['omission_positive'],1)
        self.assertEqual(causes['omission_conditions_positive'],2)
        self.assertEqual(causes['omission_positive_with_open_slots'],1)
        self.assertEqual(causes['open_omission_items'],1)
        self.assertEqual(causes['omission_and_single'],0)
        self.assertEqual(causes['single_and_multi'],0)
        self.assertEqual(causes['any_linked_cause'],3)
        self.assertEqual(out['trials']['failed_a'],2)
        self.assertEqual(out['review']['distinct_replacements'],3)
        self.assertIsNone(out['review']['rewrite_with_source_checks'])

    def test_known_replacement_and_missing_search_or_slot(self):
        q = self.f.cohort[0]
        self.mark_path(q, ('0','1'), complete=False)
        self.grades.pop()
        out = self.report()
        self.assertEqual(out['review']['distinct_replacements'], 1)
        self.assertEqual(out['trials']['failed_a'], 0)
        self.assertTrue(out['review']['incomplete_or_unresolved'])
        self.assertTrue(out['review']['known_source_failures'])
        self.assertIsNone(out['review']['rewrite_with_source_checks'])

    def test_no_record_plus_alternate_route_does_not_enter_part_a(self):
        q = self.f.cohort[0]
        self.mark_path(q, ('0','1'))
        for j, slot in enumerate(self.manifest.slots):
            if slot.item == q and slot.omitted is None:
                h = token('right')
                self.arrivals[j] = replace(self.arrivals[j], reply_hash=h)
                self.grades[j] = replace(self.grades[j], reply_hash=h, correct=True)
        out = self.report()
        self.assertEqual(out['trials']['failed_a'], 0)
        self.assertEqual(out['trials']['failed_b'], 1)
        self.assertEqual(out['review']['distinct_replacements'], 1)
        self.assertEqual(out['review']['overlapping_multi_record_replacements'], 1)
        self.assertIs(out['review']['rewrite_with_source_checks'], False)

    def test_invalid_secondary_proof_cannot_create_a_replacement(self):
        q = self.f.cohort[0]
        for bad in (('0',), ('0','1'), ('not-in-inventory','4'), ()):
            self.mark_path(q, ('0','1'), additional=(frozenset(bad),))
            with self.assertRaisesRegex(InvalidTrials, 'invalid additional proof'):
                self.report()

    def test_order_and_condition_integrity(self):
        p = self.plan
        k = next(i for i, r in enumerate(p.requests) if len(r.evidence) == 2)
        r = p.requests[k]
        self.plan = replace(p, requests=tuple(reversed(p.requests)))
        self.assertEqual(self.manifest.digest, self.build().digest)
        for update in (dict(evidence=(r.omitted,)), dict(evidence=r.evidence[::-1]),
                       dict(question_hash=token('diff')), dict(omitted=None),
                       dict(body_hash=p.requests[k-1].body_hash), dict(body_hash='')):
            requests = list(p.requests)
            requests[k] = replace(r, **update)
            self.plan = replace(p, requests=tuple(requests))
            with self.assertRaises(InvalidTrials):
                self.build()

    def test_no_record_condition_and_full_plan(self):
        p = self.plan
        r = p.requests[0]
        self.assertIsNone(r.omitted)
        for update in (dict(requests=(replace(r, evidence=('0',)),)+p.requests[1:]),
                       dict(requests=p.requests[:-1]), dict(order=p.order[:-1]),
                       dict(order=(p.order[1],)+p.order[1:])):
            self.plan = replace(p, **update)
            with self.assertRaises(InvalidTrials):
                self.build()

    def test_unaudited_shortcut_cannot_be_backfilled(self):
        # Shortcut is a result, not an input to the request seal.
        k = next(i for i, q in enumerate(self.f.items) if q.omit)
        self.f.items[k] = replace(self.f.items[k], shortcut=True)
        self.assertEqual(self.manifest.digest, self.build().digest)
        with self.assertRaisesRegex(InvalidTrials, 'shortcut disagrees'):
            self.report()

    def test_removing_all_sources_and_corresponding_flags(self):
        self.searches.clear()
        self.f.items = [replace(i, shortcut=None) for i in self.f.items]
        for key, row in self.f.reviews.items():
            self.f.reviews[key] = replace(row, alternate_survives=None)
        result = self.report()
        self.assertEqual(result['sources']['missing_source_searches'], 332)
        self.assertEqual(result['trials']['unchecked_shortcuts'], 119)
        self.assertIsNone(result['trials']['rewrite_required'])


if __name__ == '__main__':
    unittest.main()
