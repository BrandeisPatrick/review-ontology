"""Development tests with synthetic ticket slots only. No actual calls."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conditions import InvalidTrials
from meter import Reserve, Close, price, ledger_id, reconcile, check_trials, SCREENING, PRACTICE
from receipts import prepare, Delivery, Judgment
import test_omissions
import test_payloads


class Costs(unittest.TestCase):
    def setUp(self):
        self.fixtures = x = test_payloads.Projections()
        x.setUp()
        self.slots = prepare(x.f.items, x.f.accounts.values(), x.plan, **x.f.source).slots
        self.a, self.b, self.c, self.d = self.slots[:4]

    def start(self, s, n=100):
        return Reserve(s.ticket, s.body_hash, n)

    def end(self, s, kind='complete', inputs=80, outputs=10):
        return Close(s.ticket, 'e'+s.ticket, kind, inputs, outputs,
                     inputs*100+outputs*500, 100,
                     'b'*64 if kind in ('complete','cutoff') else None)

    def delivery(self, s):
        return Delivery(s.ticket,s.body_hash,'e'+s.ticket,'b'*64,True)

    def context(self):
        x = self.fixtures
        return dict(expected_manifest=x.pin, expected_view=x.pinned,
                    previous_receipts=frozenset(),previous_tickets=frozenset(),
                    prior_nano=SCREENING, other_held_nano=0)

    def run_audit(self, events, deliveries=(), **overrides):
        x = self.fixtures
        options = self.context()
        pinned = overrides.pop('expected_ledger', None)
        options.update(overrides)
        options['expected_ledger'] = pinned if pinned is not None else ledger_id(events,**options)
        options.update(x.f.source)
        return reconcile(x.f.items, x.f.accounts.values(), x.plan, x.view,
                         events, deliveries, **options)

    def joined(self, events, arrivals, grades):
        x = self.fixtures
        o = test_omissions.OmissionChecks()
        o.setUp()
        assert o.f.bind() == x.plan.allocation
        snapshot = ledger_id(events,**self.context())
        return check_trials(iter(x.f.items), x.f.accounts.values(), x.plan, x.view, iter(events),
                            iter(arrivals), iter(grades), x.f.reviews.values(), o.rows.values(),
                            previous_reviews=frozenset(),expected_ledger=snapshot,
                            **self.context(), **x.f.source)

    def test_billed_outlier_cannot_supply_second_positive(self):
        events = [self.start(self.a),self.end(self.a),self.start(self.b),self.end(self.b,outputs=12)]
        arrivals = [self.delivery(s) for s in [self.a,self.b]]
        grades = [Judgment(d.ticket,d.receipt,d.reply_hash,True) for d in arrivals]
        out = self.joined(events,arrivals,grades)
        self.assertEqual(out['meter']['settled_nano'],27000)
        self.assertEqual(out['withheld_grades'],1)
        self.assertTrue(grades[1].correct)
        self.assertEqual(out['trials']['failed_b'],0)
        self.assertEqual(out['trials']['delivered_without_grade'],1)
        self.assertEqual(out['trials']['unresolved_slots'],1487)
        self.assertTrue(out['review']['incomplete_or_unresolved'])
        # Two verified positives remain decisive even if the third is unusable.
        events.extend([self.start(self.c),self.end(self.c)])
        d = self.delivery(self.c)
        out = self.joined(events,arrivals+[d],grades+[Judgment(d.ticket,d.receipt,d.reply_hash,True)])
        self.assertEqual(out['trials']['failed_b'],1)
        self.assertEqual(out['review']['distinct_replacements'],1)
        self.assertEqual(out['trials']['unresolved_slots'],1486)

    def test_withholding_never_hides_conflicting_original_votes(self):
        ds = [self.delivery(s) for s in (self.a,self.b)]
        grades = [Judgment(d.ticket,d.receipt,d.reply_hash,v)
                  for d,v in zip(ds,[True,False],strict=True)]
        for first, second in [(10,12),(12,10),(12,12)]:
            e = [self.start(self.a),self.end(self.a,outputs=first),
                 self.start(self.b),self.end(self.b,outputs=second)]
            self.assertEqual(self.run_audit(e,ds)['settled_nano'],16000+500*(first+second))
            for order in [grades,grades[::-1]]:
                with self.assertRaisesRegex(InvalidTrials,'conflicting original grades'):
                    self.joined(e,ds,order)

    def test_outlier_review_preserves_ticket_and_receipt_validation(self):
        e = [self.start(self.a),self.end(self.a,outputs=12)]
        d = self.delivery(self.a)
        j = Judgment(d.ticket,d.receipt,d.reply_hash,False)
        for grades in [[j,j],[replace(j,receipt='z')],[replace(j,correct=1)],
                       [replace(j,reply_hash='a'*64)],[replace(j,ticket=self.b.ticket)]]:
            with self.assertRaises(InvalidTrials):
                self.joined(e,[d],grades)
        report = self.joined(e,[d],[])
        self.assertEqual(report['trials']['unresolved_slots'],1488)
        self.assertEqual(report['meter']['quarantined_deliveries'],1)
        self.assertEqual(report['withheld_grades'],0)

    def test_join_covers_all_slots_and_skips_failed_attempt(self):
        entries, arrivals, grades = [],[],[]
        for s in self.slots:
            entries.append(self.start(s))
            if s == self.b:
                entries.append(self.end(s,'cutoff'))
                continue
            entries.append(self.end(s))
            d = self.delivery(s)
            arrivals.append(d)
            grades.append(Judgment(d.ticket,d.receipt,d.reply_hash,False))
        report = self.joined(entries,arrivals,grades)
        self.assertEqual(report['meter']['settled_nano'],1488*13000)
        self.assertEqual(report['meter']['unmatched_completions'],0)
        self.assertEqual(report['meter']['cutoff'],1)
        self.assertEqual(report['trials']['missing_deliveries'],1)
        self.assertEqual(report['trials']['unresolved_slots'],1)
        self.assertTrue(report['review']['incomplete_or_unresolved'])

    def test_global_price_tier_both_sides(self):
        self.assertEqual(price(100000,3),10001500)
        self.assertEqual(price(100001,3),50008000)
        for value in [True, -1, 2.0, '1', None]:
            with self.assertRaises(InvalidTrials):
                price(0,value)
            with self.assertRaises(InvalidTrials):
                price(value,0)

    def test_all_slots_and_repeated_reply_content(self):
        events = [v for s in self.slots for v in [self.start(s),self.end(s)]]
        out = self.run_audit(events,map(self.delivery,self.slots))
        self.assertEqual(out['complete'],1488)
        self.assertEqual(out['matched_within_bounds'],1488)
        self.assertEqual(out['settled_nano'],1488*13000)
        self.assertEqual(out['practice_spent_nano'],SCREENING+1488*13000)
        self.assertEqual(out['settled_ns'],148800)
        self.assertEqual(out['settled_inputs'],1488*80)
        self.assertEqual(out['settled_outputs'],1488*10)
        for k in ['open_attempts','unattempted','unmatched_completions','bound_violations',
                  'open_hold_nano','cutoff','charged_failure','free_failure']:
            self.assertEqual(out[k],0)
        self.assertTrue(all(type(v) in (bool,int) for v in out.values()))

    def test_preserve_all_charges_and_unknown_hold(self):
        events = [self.start(self.a),self.start(self.b),self.end(self.b,'cutoff'),
                  self.start(self.c),self.end(self.c,'charged_failure',80,0),
                  self.start(self.d),self.end(self.d,'free_failure',0,0)]
        out = self.run_audit(events,other_held_nano=1000)
        self.assertEqual([out[x] for x in ['cutoff','charged_failure','free_failure','open_attempts']],
                         [1,1,1,1])
        self.assertEqual(out['unattempted'],1484)
        self.assertEqual(out['settled_nano'],21000)
        self.assertEqual(out['open_hold_nano'],15500)
        self.assertEqual(out['practice_with_holds_nano'],SCREENING+1000+21000+15500)
        self.assertEqual(out['complete'],0)
        with self.assertRaisesRegex(InvalidTrials,'without unique completion'):
            self.run_audit(events,[self.delivery(self.b)])

    def test_peak_survives_release_and_boundary_counts(self):
        events = [self.start(self.a),self.start(self.b),self.end(self.a,'free_failure',0,0),
                  self.end(self.b)]
        at = self.run_audit(events,prior_nano=PRACTICE-31000)
        over = self.run_audit(events,prior_nano=PRACTICE-31000,other_held_nano=1)
        self.assertEqual(at['peak_nano'],PRACTICE)
        self.assertFalse(at['over_practice_limit'])
        self.assertTrue(over['over_practice_limit'])
        self.assertLess(over['practice_with_holds_nano'],PRACTICE)
        self.assertEqual(over['unmatched_completions'],1)

    def test_oversized_billed_response_is_still_counted(self):
        e = replace(self.end(self.a,inputs=100001,outputs=12),nano_usd=50030500)
        out = self.run_audit([self.start(self.a,100000),e])
        self.assertEqual(out['bound_violations'],1)
        self.assertEqual(out['settled_nano'],50030500)
        self.assertEqual(out['peak_nano'],SCREENING+50030500)

    def test_keep_billed_outliers_out_of_the_matched_total(self):
        e = [self.start(self.a),self.end(self.a,outputs=12),
             self.start(self.b),self.end(self.b,inputs=101),
             self.start(self.c),self.end(self.c)]
        out = self.run_audit(e,list(map(self.delivery,[self.a,self.b,self.c])))
        self.assertEqual(out['complete'],3)
        self.assertEqual(out['settled_nano'],14000+15100+13000)
        self.assertEqual(out['quarantined_completions'],2)
        self.assertEqual(out['quarantined_deliveries'],2)
        self.assertEqual(out['matched_within_bounds'],1)
        self.assertEqual(out['unmatched_completions'],0)

    def test_same_events_cannot_reuse_a_different_funding_context(self):
        events = [self.start(self.a)]
        snapshot = ledger_id(events,**self.context())
        for change in [dict(prior_nano=PRACTICE),dict(other_held_nano=1),
                       dict(previous_tickets=frozenset({'f'*64})),
                       dict(previous_receipts=frozenset({'x'}))]:
            with self.assertRaisesRegex(InvalidTrials,'history changed'):
                self.run_audit(events,expected_ledger=snapshot,**change)
        for field in ['expected_manifest','expected_view']:
            ctx = self.context()
            ctx[field] = '1'*64
            self.assertNotEqual(ledger_id(events,**ctx),snapshot)

    def test_no_repeats_even_after_failure_or_open(self):
        start = self.start(self.a)
        for events in [[start,start],[start,self.end(self.a,'cutoff'),start],
                       [start,self.end(self.a,'free_failure',0,0),start]]:
            with self.assertRaisesRegex(InvalidTrials,'attempt repeated'):
                self.run_audit(events)
        for events in [[self.end(self.a)],[start,self.end(self.a),self.end(self.a)]]:
            with self.assertRaisesRegex(InvalidTrials,'duplicate outcome'):
                self.run_audit(events)

    def test_settlement_and_opening_inconsistencies(self):
        for change in [dict(inputs=True),dict(outputs=-1),dict(nano_usd=1),dict(elapsed_ns=-1),
                       dict(state='free_failure'),dict(state='unknown'),dict(reply_hash=None),
                       dict(state='charged_failure')]:
            with self.assertRaises(InvalidTrials):
                self.run_audit([self.start(self.a),replace(self.end(self.a),**change)])
        for options in [dict(prior_nano=SCREENING-1),dict(other_held_nano=-1),
                        dict(previous_tickets=frozenset({self.a.ticket})),
                        dict(expected_ledger=ledger_id([self.start(self.b)],**self.context()))]:
            with self.assertRaises(InvalidTrials):
                self.run_audit([self.start(self.a)],**options)

    def test_separate_receipt_and_body_evidence(self):
        a, b = self.end(self.a), self.end(self.b)
        events = [self.start(self.a),a]
        d = self.delivery(self.a)
        with self.assertRaisesRegex(InvalidTrials,'reused evidence'):
            self.run_audit(events,previous_receipts=frozenset({a.receipt}))
        with self.assertRaisesRegex(InvalidTrials,'reused evidence'):
            self.run_audit(events+[self.start(self.b),replace(b,receipt=a.receipt)])
        with self.assertRaisesRegex(InvalidTrials,'reservation'):
            self.run_audit([replace(self.start(self.a),body_hash='e'*64)])
        for change in [dict(reply_hash='c'*64),dict(body_hash='e'*64),dict(receipt='x'),
                       dict(fresh=False),dict(ticket=self.b.ticket)]:
            with self.assertRaises(InvalidTrials):
                self.run_audit(events,[replace(d,**change)])
        with self.assertRaisesRegex(InvalidTrials,'without unique completion'):
            self.run_audit(events,[d,d])


if __name__ == '__main__':
    unittest.main()
