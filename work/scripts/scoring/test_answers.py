"""Software unit fixtures, independent of the future sealed scoring audit."""
from datetime import date
from decimal import Decimal
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from answers import Adjudicated, Grade, NeedsReview, Reply, Rubric, Value as V, blind_decision, summarize


class Types(unittest.TestCase):
    def setUp(self):
        self.r = Rubric((('company', ('Example Group', 'Example Co')),
                         ('text', ('open', 'active'))))

    def test_exact_tolerance(self):
        for kind in ('money','percentage'):
            for sign in (-1,1):
                for reference in (Decimal('0.1'), Decimal('20'),Decimal('5000.50')):
                    key = V(kind, reference*sign)
                    for delta in [-1,1]:
                        edge = sign*reference*(100+delta)/100
                        self.assertTrue(self.r.score(key,V(kind,edge)).correct)
                        self.assertFalse(self.r.score(key,V(kind,edge+Decimal('0.000001')*delta*sign)).correct)
            self.assertFalse(self.r.score(V(kind,0),V(kind,'0.01')).correct)
            self.assertTrue(self.r.score(V(kind,'0.0'),V(kind,0)).correct)
        self.assertFalse(self.r.score(V('percentage',5),V('money',5)).correct)

    def test_days_and_exact_units(self):
        for kind in ('count','year'):
            self.assertFalse(self.r.score(V(kind,2000),V(kind,1999)).correct)
            self.assertTrue(self.r.score(V(kind,2000),V(kind,'2000.0')).correct)
        self.assertTrue(self.r.score(V('days','3.1'),V('days','4.1')).correct)
        self.assertFalse(self.r.score(V('days','3.1'),V('days','4.1001')).correct)

    def test_calendar(self):
        leap = date(2024,2,29)
        self.assertTrue(self.r.score(V('month','2024-02'),V('month',leap)).correct)
        self.assertFalse(self.r.score(V('date','2024-02-28'),V('date',leap)).correct)
        for v in ['2023-02-29','2025-10','02/01/2025']:
            with self.assertRaises(NeedsReview):
                self.r.score(V('date',leap),V('date',v))

    def test_declared_aliases_only(self):
        self.assertTrue(self.r.score(V('company','THE Example Group Ltd.'),
                                     V('company','example co, limited')).correct)
        self.assertFalse(self.r.score(V('company','EXAMPLE Group'),
                                      V('company','Example Group PLC')).correct)
        self.assertTrue(self.r.score(V('text','Open.'),V('text','ACTIVE')).correct)
        self.assertFalse(self.r.score(V('text','one two'),V('text','two one')).correct)
        with self.assertRaises(NeedsReview):
            Rubric((('company',('Example',)),('company',('Example Limited',))))

    def test_suffix_and_articles_at_punctuation(self):
        for label in ('The-Example','EXAMPLE,Ltd.','The Example,Limited'):
            self.assertTrue(self.r.score(V('company','Example'),V('company',label)).correct)
        self.assertFalse(self.r.score(V('company','Example'),V('company','ExampleLtd')).correct)
        with self.assertRaises(NeedsReview):
            Rubric((('company',('Example',)),('company',('The-Example,Ltd.',))))

    def test_missing_and_ambiguity(self):
        self.assertEqual(self.r.score(V('missing'),V('missing')), Grade(True,True))
        self.assertEqual(self.r.score(V('count',0),V('missing')),Grade(False,True))
        self.assertFalse(self.r.score(V('missing'),V('count',0)).correct)
        for bad in (None,V('missing','0'),V('money',True),V('count',1.5),
                    V('money','NaN'),V('days',Decimal('Infinity')),V('text',''),
                    V('list',(V('missing'),)),V('pair',(V('days',1),))):
            with self.assertRaises(NeedsReview):
                self.r.score(V('missing'),bad)

    def test_two_parts(self):
        key=V('pair',(V('year',2000),V('days',1)))
        self.assertTrue(self.r.score(key,V('pair',(V('year',2000),V('days',2)))).correct)
        self.assertFalse(self.r.score(key,V('pair',(V('year',1999),V('days',2)))).correct)

    def test_list_non_greedy_bijection(self):
        def values(numbers):
            return V('list',tuple(V('days',n) for n in numbers))
        # Check every order. A greedy assignment can leave the second value unmatched.
        for left,right in product(permutations((2,4,6)),permutations((3,1,5))):
            self.assertTrue(self.r.score(values(left),values(right)).correct)
        key=values([2,4,6])
        self.assertEqual(self.r.score(key,values([2,4])),Grade(False,False,Fraction(2,3)))
        self.assertEqual(self.r.score(key,values([4,6,2,8])),Grade(False,False,Fraction(1)))
        self.assertEqual(self.r.score(key,V('missing')),Grade(False,True,Fraction(0)))
        with self.assertRaises(NeedsReview):
            self.r.score(key,values([2,4,4]))


class Reliability(unittest.TestCase):
    def setUp(self):
        self.r = Rubric()

    def test_fixed_permutation_not_rows(self):
        replies=[Reply(b,i,V('count',v)) for b,values in
                 zip('ABC',((0,1,2),(2,0,1),(1,2,0))) for i,v in enumerate(values,1)]
        x=summarize(self.r,V('count',1),reversed(replies),builds=('A','B','C'))
        self.assertEqual((x.correct,x.same,x.dependable,x.same_wrong),
                         (Fraction(1,3),1,Fraction(1,3),Fraction(2,3)))

    def test_all_three_pairs(self):
        x=summarize(self.r,V('days',5),[Reply('control',i,V('days',v))
                    for i,v in enumerate((4,5,6),1)],builds=())
        self.assertEqual((x.same,x.dependable,x.same_wrong),(0,1,0))

    def test_mutual_tolerance_is_symmetric_but_truth_scoring_is_directional(self):
        for kind in ('money', 'percentage'):
            for sign in (1, -1):
                a, b, c = (V(kind, sign*x) for x in (99, 100, 101))
                self.assertTrue(self.r.score(b, a).correct)
                self.assertFalse(self.r.score(a, b).correct)
                for x, y, result in ((a, b, False), (b, c, True), (b, b, True),
                                     (V(kind, 0), V(kind, 0), True),
                                     (V(kind, 0), V(kind, '0.0001'), False)):
                    self.assertIs(self.r.same(x, y), result)
                    self.assertIs(self.r.same(y, x), result)
            self.assertFalse(self.r.same(V(kind,'100.00'), V(kind,'101.0000001')))

    def test_all_agreement_pairs_even_if_every_answer_is_correct(self):
        for amounts in permutations((100, 101, 102)):
            replies = [Reply('control', t, V('money', v)) for t,v in enumerate(amounts, 1)]
            x = summarize(self.r, V('money',101), replies, builds=())
            self.assertEqual((x.correct, x.dependable, x.same, x.same_wrong), (1, 1, 0, 0))

    def test_mutual_list_edges_use_one_assignment_across_directions(self):
        def pair(a, b):
            return V('pair', (V('money', a), V('percentage', b)))
        left = (pair(100,99), pair('99.5','99.5'))
        right = (pair(99,'99.5'), pair('99.5',100))
        for aa, bb in product(permutations(left), permutations(right)):
            a, b = V('list', aa), V('list', bb)
            self.assertTrue(self.r.score(a,b).correct)
            self.assertTrue(self.r.score(b,a).correct)
            self.assertFalse(self.r.same(a,b))
            self.assertFalse(self.r.same(b,a))
            self.assertTrue(self.r.same(a, V('list', aa[::-1])))

    def test_fewer_builds_and_missing(self):
        for builds in (('A',),('A','B')):
            data=[Reply(b,t,V('missing')) for b in builds for t in (1,2,3)]
            x=summarize(self.r,V('missing'),data,builds=builds)
            self.assertEqual((x.correct,x.abstained,x.same),(1,1,None))
            for poor in [data[:-1],data+[data[0]]]:
                with self.assertRaises(NeedsReview):
                    summarize(self.r,V('missing'),poor,builds=builds)

    def test_wrong_value_is_separate_from_abstention(self):
        data = [Reply('control', slot, val) for slot, val in enumerate(
            [V('missing'),V('count',1),V('count',2)],1)]
        known=summarize(self.r,V('count',1),data,builds=())
        unknown=summarize(self.r,V('missing'),data,builds=())
        third=Fraction(1,3)
        self.assertEqual((known.right_value,known.wrong_value,known.wrong_abstention,
                          known.right_abstention),(third,third,third,0))
        self.assertEqual((unknown.right_value,unknown.wrong_value,unknown.wrong_abstention,
                          unknown.right_abstention),(0,third*2,0,third))
        self.assertEqual((known.abstained,unknown.correct,known.correct),(third,third,third))

    def test_list_recall_all_slots(self):
        key=V('list',(V('count',1),V('count',2)))
        data=[Reply('control',i,v) for i,v in enumerate(
            [key,V('list',(V('count',1),)),V('missing')],1)]
        result=summarize(self.r,key,data,builds=())
        self.assertEqual(result.item_recall,Fraction(1,2))
        self.assertEqual(result.correct,Fraction(1,3))

    def test_panel_does_not_impute_a_reply(self):
        key=V('count',9)
        panel=Adjudicated(('x','y','z'),(True,False,True),True)
        def with_panel(adjudicated):
            replies=[Reply('control',i,v) for i,v in enumerate([key,key,adjudicated],1)]
            return summarize(self.r,key,replies,builds=())
        result=with_panel(panel)
        self.assertEqual((result.correct,result.dependable,result.missing_values),(1,1,1))
        self.assertEqual(result.adjudicated,Fraction(1,3))
        self.assertEqual((result.same,result.abstained,result.wrong_value),(None,None,None))
        fixes=with_panel(Adjudicated(('x','y'),(True,True),True,key))
        self.assertEqual((fixes.same,fixes.missing_values,fixes.abstained),(1,0,0))
        for invalid in [Adjudicated(('x','x'),(True,True),True),
                        Adjudicated(('x','y'),(True,True),False),
                        Adjudicated(('x','y'),(False,False),True,key)]:
            with self.assertRaises(NeedsReview):
                with_panel(invalid)

    def test_blind_majority(self):
        for flag in (True,False):
            self.assertIs(blind_decision((flag,flag)),flag)
            self.assertIs(blind_decision((flag,not flag,flag)),flag)
        for votes in [(),(False,True),(True,True,False),(0,1,1)]:
            with self.assertRaises(NeedsReview):
                blind_decision(votes)


if __name__ == '__main__':
    unittest.main()
