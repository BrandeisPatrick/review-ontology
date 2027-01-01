"""Only invented typed atoms and ordinal attempt identifiers."""
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from answers import NeedsReview, Rubric, Value
from evidence import Attempt, Delivery, Fact, Need, Piece, alias_snapshot, assess


def gbp(x):
    return Fact(Value('money', x), 'GBP')


A, B, C = gbp(40), gbp(60), gbp(100)
D = Fact(Value('date', '2000-02-29'))
X = Fact(Value('company', 'Example Group'))
R = Rubric((('company', ('Example Group', 'Example Co')),))
ALIASES = alias_snapshot(R)
PAIR = Need('i', True, (C, D))
SUM = Need('i', True, (), (A, B), C)


def plan(builds=()):
    return tuple(Attempt('i', 's', b, i, b + str(i), 'p' + b + str(i), 128)
                 for b in builds or ('control',) for i in range(1, 4))


def check(need, *captures, builds=(), manifest=None):
    roster = plan(builds) if manifest is None else manifest
    return assess(R, need, tuple(Delivery(a, p) for a, p in zip(roster, captures)),
                  system='s', builds=builds, manifest=roster, sealed_need=need, sealed_aliases=ALIASES)


def shown(*values, source='text', offset=0):
    return tuple(Piece(source, v, offset + 16*i, offset + 16*i + 4)
                 for i, v in enumerate(values))


class Facts(unittest.TestCase):
    def test_same_rule_for_each_material_and_multiple_pieces(self):
        for source in ('text', 'row', 'fact', 'summary'):
            result = check(PAIR, shown(C, D, A, source=source),
                           shown(D, source=source) + shown(C, offset=16), shown(C))
            self.assertEqual(result.rate, Fraction(2, 3))

    def test_near_amount_wrong_unit_and_date_precision(self):
        self.assertTrue(R.score(C.value, Value('money', 99)).correct)
        wrong = [gbp(99), Fact(C.value, 'USD'), Fact(Value('count', 100)),
                 Fact(Value('percentage', 100))]
        for v in wrong:
            result = check(PAIR, shown(v, D), shown(C, Fact(Value('month', '2000-02'))),
                           shown(C, Fact(Value('date', '2000-02-28'))))
            self.assertEqual(result.rate, 0)
        with self.assertRaises(NeedsReview):
            check(PAIR, shown(Fact(C.value), D))

    def test_normalize_only_fixed_aliases_and_typed_values(self):
        k = Need('i', True, (X, C))
        result = check(k, shown(Fact(Value('company', 'The Example Co., Ltd')), gbp('100.00')),
                       shown(Fact(Value('text', 'Example Group')), C), shown(X, C, C))
        self.assertEqual(result.rate, Fraction(2, 3))

    def test_alias_table_is_bound_to_the_predeclared_rubric(self):
        k = Need('i', True, (X,))
        with self.assertRaises(NeedsReview):
            assess(Rubric(), k, (), system='s', builds=(), manifest=plan(),
                   sealed_need=k, sealed_aliases=ALIASES)

    def test_correct_total_or_every_addend(self):
        self.assertEqual(check(SUM, shown(A, B), shown(C, source='row'), shown(A)).rate,
                         Fraction(2, 3))
        more = replace(SUM, required=(D,))
        self.assertEqual(check(more, shown(A, B), shown(C, D), shown(A, B, D)).rate, Fraction(2, 3))
        for bad in (replace(SUM, total=B), replace(SUM, addends=(A, Fact(B.value, 'USD'))),
                    replace(SUM, total=None), Need('i', True, (), (), C)):
            with self.assertRaises(NeedsReview):
                check(bad, shown(C))

    def test_one_mention_cannot_silently_cover_two_contributions(self):
        k = Need('i', True, (), (A, A), gbp(80))
        m = check(k, shown(A), shown(A, A), shown(gbp(80)))
        self.assertEqual((m.complete, m.unresolved, m.rate), (2, 1, None))

    def test_coincidental_value_and_name_are_not_attribution(self):
        k = Need('i', True, (X, C))
        unrelated = shown(X, source='row') + shown(C, source='row', offset=32)
        self.assertEqual(check(k, unrelated, (), ()).rate, Fraction(1, 3))

    def test_duplicate_or_overlapping_source_span_is_not_a_second_mention(self):
        k = Need('i', True, (), (A, A), gbp(80))
        for offset in (0, 2, 127, -1):
            with self.assertRaises(NeedsReview):
                check(k, shown(A) + shown(A, offset=offset))
        self.assertEqual(check(k, shown(A, A), (), ()).rate, Fraction(1, 3))

    def test_sealed_need_checked_before_eligibility(self):
        for wrong in (Need('i', False, ()), replace(PAIR, required=(C,)),
                      replace(PAIR, item='j'), SUM):
            with self.assertRaises(NeedsReview):
                assess(R, wrong, (), system='s', builds=(), manifest=plan(), sealed_need=PAIR, sealed_aliases=ALIASES)

    def test_explicit_empty_unavailable_and_unanswerable(self):
        self.assertEqual(check(PAIR, (), (), ()).rate, 0)
        x = check(PAIR, None, shown(C, D))
        self.assertEqual((x.attempts, x.unresolved, x.complete, x.rate), (3, 2, 1, None))
        self.assertIsNone(check(Need('i', False, ())))
        for bad in (Need('i', True, ()), replace(PAIR, answerable=False),
                    Need('i', True, (Fact(Value('missing')),))):
            with self.assertRaises(NeedsReview):
                check(bad, ())

    def test_exclude_answers_candidates_and_labels(self):
        for label in ('answer', 'candidate', 'record_id', 'key', 'prompt'):
            with self.assertRaises(NeedsReview):
                check(PAIR, shown(C, D, source=label))
        # A coincidental occurrence is still value presence, with no attribution claim.
        self.assertEqual(check(PAIR, shown(C, D, X), (), ()).rate, Fraction(1, 3))


class Isolation(unittest.TestCase):
    def test_no_cross_attempt_or_cross_build_pooling(self):
        for builds in ((), ('A',), ('A', 'B'), ('A', 'B', 'C')):
            captures = tuple(shown(C if i % 2 else D) for i in range(len(plan(builds))))
            result = check(PAIR, *captures, builds=builds)
            self.assertEqual(result.attempts, len(captures))
            self.assertEqual(result.rate, 0)
            self.assertIsNone(check(PAIR, *captures[:-1], builds=builds).rate)

    def test_reject_reused_receipt_incomplete_or_wrong_binding(self):
        a, b, c = plan()
        for bad in ((a, b), (a, b, b), (a, b, replace(c, receipt=a.receipt)),
                    (a, b, replace(c, item='x')), (a, b, replace(c, system='x'))):
            with self.assertRaises(NeedsReview):
                check(PAIR, (), manifest=bad)
        for changed in (replace(a, item='j'), replace(a, number=True), replace(a, payload='other'),
                        replace(a, receipt='other'), replace(a, system='other')):
            with self.assertRaises(NeedsReview):
                assess(R, PAIR, (Delivery(changed, ()),), system='s', builds=(), manifest=plan(), sealed_need=PAIR, sealed_aliases=ALIASES)
        with self.assertRaises(NeedsReview):
            assess(R, PAIR, (Delivery(a, ()),)*2, system='s', builds=(), manifest=plan(), sealed_need=PAIR, sealed_aliases=ALIASES)

    def test_same_visible_payload_requires_consistent_extraction(self):
        same = tuple(replace(x, payload='p') for x in plan())
        self.assertEqual(check(PAIR, *(shown(C, D),)*3, manifest=same).rate, 1)
        with self.assertRaises(NeedsReview):
            check(PAIR, shown(C, D), shown(C), shown(D), manifest=same)
        with self.assertRaises(NeedsReview):
            check(PAIR, shown(C), shown(C, offset=1), manifest=same)
        with self.assertRaises(NeedsReview):
            check(PAIR, (), manifest=(same[0], same[1], replace(same[2], nbytes=16)))


if __name__ == '__main__':
    unittest.main()
