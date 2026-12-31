"""Tiny exact checks, no study records or calibration draws."""
from fractions import Fraction as F
from pathlib import Path
from statistics import variance
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparison as c
from answers import Reply, Rubric, Value, summarize


def compare(rows,roster,*,builds,metric,seed,largest_peer_variance=None):
    args=dict(graph='unit-graph',control='unit-control',builds=builds,metric=metric,seed=seed)
    return c.against_control(rows,roster,expected_id=c.comparison_id(roster,**args),
                             largest_peer_variance=largest_peer_variance,**args)


class Ranges(unittest.TestCase):
    def setUp(self):
        self.roster = {'1':'x','2':'x','3':'y'}
        self.rows = [c.Row('1',(3,3,3),0),c.Row('2',(3,3,3),0),c.Row('3',(0,0,0),3)]
        # All possible ordered resamples for two distinct artificial groups.
        self.indices = np.array([[0,0],[0,1],[1,0],[1,1]],dtype=np.int64)

    def test_whole_groups_and_denominator(self):
        groups = c._prepare(reversed(self.rows),self.roster,metric='accuracy',builds=3)
        self.assertEqual(groups.gap,F(1,3))
        nums,dens = groups.resamples(self.indices)
        fractions = [F(int(a),int(b)) for a,b in zip(nums,dens)]
        self.assertEqual(fractions,[1,F(1,3),F(1,3),-1])
        self.assertEqual(c._sample_variance(nums,dens),variance(fractions))

    def test_no_hidden_denominator_change(self):
        bad_rows = [self.rows[:-1], self.rows + [self.rows[0]],
                    self.rows[:-1] + [c.Row('3',(3,3),1)],
                    self.rows[:-1] + [c.Row('3',(3,3,3),None)]]
        for rows in bad_rows:
            with self.assertRaises(c.Incomplete):
                c._prepare(rows,self.roster,metric='accuracy',builds=3)
        with self.assertRaises(c.Incomplete):
            c._prepare(self.rows,{i:'one' for i in self.roster},metric='accuracy',builds=3)

    def test_sampling_interface_with_fixed_indices(self):
        with patch.object(c.np.random,'Generator') as maker:
            maker.return_value.integers.return_value = self.indices
            result = compare(self.rows,self.roster,metric='accuracy',builds=3,seed=1)
            maker.return_value.integers.assert_called_once_with(2,size=(10000,2),dtype=np.int64)
            self.assertEqual(result.group_variance,variance([F(1),F(1,3),F(1,3),F(-1)]))
            self.assertEqual(result.build_variance,0)
            self.assertEqual(result.gap,F(1,3))

    def test_measured_rebuild_term(self):
        rows = [c.Row(k,(0,1,2),1) for k in self.roster]
        with patch.object(c.np.random,'Generator') as maker:
            maker.return_value.integers.return_value = self.indices
            result = compare(rows,self.roster,metric='accuracy',builds=3,seed=1)
        self.assertEqual((result.gap,result.group_variance,result.build_variance),(0,0,F(1,27)))

    def test_small_build_safeguards(self):
        self.assertEqual(c.build_component([F(1,2)],largest_peer_variance=F(1,9)),F(1,9))
        self.assertEqual(c.build_component([0,F(1,2)],largest_peer_variance=F(1,100)),F(1,16))
        self.assertEqual(c.build_component([0,0],largest_peer_variance=F(1,9)),F(1,9))
        for rates in [[], [0],[0,1],[0,1,2],[0,0,0,0]]:
            with self.assertRaises(c.Incomplete):
                c.build_component(rates)

    def test_paired_stability_uses_group_term_only(self):
        data = [c.Row('1',(3,),1),c.Row('2',(2,),0),c.Row('3',(0,),1)]
        for metric in ('same','dependable'):
            with patch.object(c.np.random,'Generator') as maker:
                maker.return_value.integers.return_value = self.indices
                result = compare(data,self.roster,metric=metric,builds=3,seed=3)
                self.assertEqual(result.gap,F(-1,9))
                self.assertEqual(result.build_variance,0)
            with self.assertRaises(c.Incomplete):
                c._prepare(data,self.roster,metric=metric,builds=2)

    def test_strict_order_and_endpoints(self):
        def label(gap,spread,family='control'):
            return c.Estimate(F(gap),F(spread)**2,0).verdict(family=family)
        self.assertEqual(label('.05','0'),'better')
        self.assertEqual(label('-.05','0'),'worse')
        self.assertEqual(label('.049999','0'),'no big gain')
        self.assertEqual(label('0.068','.025'),'cannot tell')
        self.assertEqual(label('0.06800001','.025'),'better')
        self.assertEqual(label('-0.068','.025'),'no big gain')
        self.assertEqual(label('-0.06800001','.025'),'worse')
        self.assertEqual(label('.0342','.04'),'cannot tell')
        self.assertEqual(label('.03419999','.04'),'no big gain')
        with self.assertRaises(c.Incomplete):
            label('.0681','.025','framework')
        estimate=c.Estimate(F('.0171'),F('.02')**2,0)
        self.assertTrue(estimate.reaches_five())
        self.assertFalse(c.Estimate(F('.017099'),F('.02')**2,0).reaches_five())
        for gap in [0.05,True,None,F(2)]:
            with self.assertRaises(c.Incomplete):
                c.Estimate(gap,0,0)

    def test_unsupported_steadiness_and_pruned_roster(self):
        for metric in ('same','dependable'):
            with self.assertRaises(c.Incomplete):
                c.Estimate(F('.20'),0,0,metric).verdict(family='control')
        args=dict(graph='a',control='b',builds=3,metric='accuracy',seed=10)
        saved=c.comparison_id(self.roster,**args)
        with self.assertRaises(c.Incomplete):
            c.against_control(self.rows[1:],{'2':'x','3':'y'},expected_id=saved,**args)
        with self.assertRaises(c.Incomplete):
            c.against_control(self.rows,self.roster,expected_id=saved,**dict(args,seed=11))

    def test_one_and_two_build_integration(self):
        with patch.object(c.np.random,'Generator') as maker:
            maker.return_value.integers.return_value=self.indices
            for b in (1,2):
                rows=[c.Row(k,(0,)*b,0) for k in self.roster]
                report=compare(rows,self.roster,builds=b,metric='accuracy',seed=7,
                               largest_peer_variance=F(1,100))
                self.assertEqual(report.variance,F(1,100))
                with self.assertRaises(c.Incomplete):
                    compare(rows,self.roster,builds=b,metric='accuracy',seed=7)

    def test_build_order_bridge(self):
        key=Value('count',1)
        def rate(order):
            replies=[Reply(b,i,Value('count',int(i<=(1 if b=='control' else 'ABC'.index(b)))))
                     for b in order or ('control',) for i in range(1,4)]
            return summarize(Rubric(),key,reversed(replies),builds=order)
        g,ctrl=rate(('A','B','C')),rate(())
        self.assertEqual(c.from_measures('q',g,ctrl,metric='accuracy'),c.Row('q',(0,1,2),1))
        self.assertEqual(c.from_measures('q',g,ctrl,metric='dependable').control_hits,0)
        with self.assertRaises(c.Incomplete):
            c.from_measures('q',ctrl,g,metric='accuracy')

    def test_break_even_exact_ceiling_and_no_return(self):
        costs = dict(build=10, update=5, days=10, gain=F('0.10'))
        self.assertEqual(c.monthly_break_even(**costs,extra_answer_cost=0),1345)
        self.assertEqual(c.monthly_break_even(**costs,extra_answer_cost=F('0.0001')),1346)
        for price in [F('0.50'),F('0.60')]:
            self.assertIsNone(c.monthly_break_even(**costs,extra_answer_cost=price))


if __name__=='__main__':
    unittest.main()
