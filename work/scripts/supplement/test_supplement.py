"""Invented data and generic terms only. No administrative storage."""
from hashlib import sha256
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from channels import domains,route,restricted
from fixtures import samples
from pool import prepare,check,joint,single_firm,QUOTAS,classify
import dispatch


class Supplement(unittest.TestCase):
    def setUp(self):
        self.rows,self.keys=samples(3)
        self.groups=[['third fourth','fifth']]
        self.labels=['part']
        self.term=dict(op='term',refs=[2],loc='Area 1 upgrade',group=0,answer='third fourth',
                       requests=['Area 1 upgrade Contracts Finder 2018-04-15 part '+j for j in 'xyz'])
        self.age=dict(op='age',refs=[0,1],loc='Sample 1 Limited',group=None,answer=['2022-12',139],
                      requests=['2022-23 Sample 1 Limited '+j for j in 'abc'])

    def solve(self,offers,held):
        pre=prepare(self.rows,offers,held,self.labels)
        b=(HERE/'verify_more.py').read_bytes()
        result=restricted('validator',b,sha256(b).hexdigest(),
                          self.rows,self.labels,self.groups,pre[2])
        return check(self.rows,self.keys,offers,pre,result)

    def test_prior_exclusion_and_no_repetitions(self):
        accepted,_,counts=self.solve([self.term,self.age],{2})
        self.assertEqual(counts['reasons'],dict(ok=1,earlier_notice=1))
        self.assertEqual(len(accepted),1)
        self.assertEqual(counts['routed'],1)
        with self.assertRaises(ValueError):
            prepare(self.rows,[self.term,self.term],set(),self.labels)
        with self.assertRaises(ValueError):
            prepare(self.rows,[dict(self.term,answer=0)],{2},self.labels)

    def test_additive_solver_respects_old_contributions(self):
        accepted,_,info=self.solve([self.term,self.age],set())
        self.assertEqual(len(accepted),2)
        # Earlier link consumes one row from each of the two extra opportunities.
        old=[dict(op='supplier_date',refs=[2,0],small=True)]
        fit=joint(self.rows,old,accepted)
        self.assertEqual(fit['filled'],2)
        self.assertEqual(fit['one_firm_screen'],1)
        self.assertEqual(fit['additional_linked_firms'],0)
        self.assertEqual(fit['additional_notice_rows'],1)
        self.assertEqual(sum(s['operations'].get('age',0) for s in fit['witness'].values()),1)
        self.assertEqual(sum(s['operations'].get('term',0) for s in fit['witness'].values()),1)

    def test_checked_on_both_sizes(self):
        self.rows.append(dict(self.rows[2],practice=False,flags=1))
        self.keys.append(dict(company_numbers=['1']))
        accepted,history,info=self.solve([self.term],set())
        self.assertFalse(accepted)
        self.assertEqual(info['different'],1)
        self.assertEqual(history[0]['practice'],'ok')

    def test_invalid_verification_payloads_fail_closed(self):
        for d,a in [(self.age,['2001-13',1]),(self.age,['2001-03',-1]),
                    (self.age,['2001-03',True]),(self.term,''),(self.term,'x'*65)]:
            with self.assertRaises(ValueError):
                classify(dict(status='ok',answer=a),d)

    def test_disagreement_is_retained(self):
        accepted,h,info=self.solve([dict(self.age,answer=['2022-12',141])],set())
        self.assertFalse(accepted)
        self.assertEqual(h[0]['decision'],'main_disagree')

    def test_check_both_cues(self):
        for val in (0,139):
            a=dict(self.age,answer=['2022-12',val])
            a['requests']=[s+' '+str(val) for s in a['requests']]
            self.assertEqual(prepare(self.rows,[a],set(),self.labels)[0],['answer_cue'])
        t=dict(self.term,answer='third and fourth')
        t['requests']=[s+' third & fourth' for s in self.term['requests']]
        self.assertEqual(prepare(self.rows,[t],set(),self.labels)[0],['answer_cue'])

    def test_partial_year_is_not_a_locator(self):
        self.age['requests'][0]='Sample 1 Limited 2022-233'
        self.assertEqual(prepare(self.rows,[self.age],set(),self.labels)[0],['binding'])

    def test_schema_separation(self):
        pre=prepare(self.rows,[self.age],set(),self.labels)
        w=route('writer',self.rows,self.labels,self.groups)
        v=route('validator',self.rows,self.labels,self.groups,pre[2])
        self.assertNotIn('claims',w)
        self.assertNotIn('labels',v)
        self.assertEqual(v['claims'][0].keys(),{'refs','loc','op','group'})
        for extra in ({'answer':1},{'requests':[]},{'terms':[]},{'span':[]}):
            with self.assertRaises(ValueError):
                route('validator',self.rows,self.labels,self.groups,[dict(pre[2][0],**extra)])
        with self.assertRaises(ValueError):
            route('writer',self.rows,self.labels,self.groups,[])
        with self.assertRaises(ValueError):
            domains(['first','second'],[['third'],['third']])

    def test_repeated_and_missing_slot_types(self):
        pools={k:set() for k in QUOTAS}
        self.assertEqual(single_firm(pools),0)
        self.assertEqual(single_firm({k:set(range(1,261)) for k in QUOTAS}),260)
        for k in pools:
            pools[k]=set(range(1,301)) if k[1]!='prose' else set(range(1,19))
        self.assertEqual(single_firm(pools),238)

    def test_marker_blocks_before_read(self):
        with TemporaryDirectory() as d,patch.object(dispatch,'HISTORY',Path(d)):
            with patch.object(dispatch.base,'platform',side_effect=AssertionError):
                with self.assertRaises(ValueError):
                    dispatch.single('0'*40)


if __name__=='__main__':
    unittest.main()
