"""Artificial service, template, authority and chronology counterexamples."""
from copy import deepcopy
from pathlib import Path
import unittest

from service_gate import valid, prepare, projection, compare
from service_examples import fake_patterns, fake_vocab, synthetic, example, words
from phrasing import select, check_topics, check_patterns, service, bind, scope, choice, window
from prior_scope import former_conflicts
from scenarios import decisions, measure, tail_issue
from control import digest
import match_scope


class Procedures(unittest.TestCase):
    def setUp(self):
        self.rows,self.claims=example()
        self.templates=fake_patterns()
        self.labels,self.groups=check_topics(fake_vocab())

    def ratings(self):
        out={}
        for key in ('main','small'):
            ix,view=projection(self.rows,key=='small')
            parsed=match_scope.process(dict(groups=self.groups,rows=view))
            valid(parsed,len(view),len(self.groups))
            out[key]=dict(zip(ix,parsed,strict=True))
        return out

    def trial(self):
        return bind(self.rows,self.claims,select(self.rows,self.ratings()),self.labels,self.templates)

    def test_isolation_invented(self):
        programs=[(Path(__file__).parent/name).read_bytes()
                  for name in ('match_scope.py','confirm_scope.py')]
        pins={k:digest(p) for k,p in zip(('match','confirm'),programs)}
        self.assertEqual(synthetic(programs,pins,self.templates),8)

    def test_projection(self):
        self.rows[0]['text']+='\nDescription: Fine: extra\nSecret: withheld'
        ix,view=projection(self.rows)
        self.assertEqual(len(view),4)
        self.assertEqual(view[0]['bodies'][1],'Fine: extra')
        self.assertEqual(view[0].keys(),{'source','dates','titles','bodies'})
        self.assertEqual(ix,[0,4,5,6])
        self.assertNotIn(b'Tamarind',prepare(view,self.groups))
        for k in ['key','answer','practice','flags','index']:
            with self.assertRaises(Exception):
                prepare([dict(view[0],**{k:True})],self.groups)

    def test_shape_and_types(self):
        v=[2023,0,[0],3,1,0,1]
        self.assertEqual(valid([[v],[],[],[]],4,12),1)
        for i,value in enumerate([True,5,[2,2],0,5,-1,False]):
            b=deepcopy(v)
            b[i]=value
            with self.assertRaises(Exception):
                valid([[b],[],[],[]],4,12)
        with self.assertRaises(Exception):
            valid([[v,v],[],[],[]],4,12)

    def test_scope_bindability(self):
        checks,overview=self.trial()
        self.assertEqual(overview['offered'],8)
        self.assertEqual(overview['start_rows'],1)
        self.assertEqual(overview['scope_and_service'],3)
        self.assertTrue(all(len(t['requests'])==3 for t in checks))
        for j,c in enumerate(self.claims):
            if c['op']=='supplier_pair':
                self.assertEqual(checks[j]['scope'],'attached')
                c['base'][0]='wrong 2022-23'
                self.assertEqual(scope(self.rows,c,self.templates)[0],'scope_hold')
        c=dict(op='absent_year',refs=[1],year=2026,base=['x 2026-27','y 2026-27','z 2026-27'])
        self.assertEqual(scope(self.rows,c,self.templates)[0],'attached')
        c['year']=2023
        self.assertEqual(scope(self.rows,c,self.templates)[0],'scope_hold')

    def test_scope_duplicate_on_normalization(self):
        c=dict(op='absent_year',refs=[1],year=2023,
               base=['x & field 2023-24','x and field 2023-24','z 2023-24'])
        verdict,versions=scope(self.rows,c,self.templates)
        self.assertEqual(verdict,'scope_hold')
        self.assertEqual(len(versions),3)

    def test_long_legal_suffix(self):
        self.rows[0]['text']=self.rows[0]['text'].replace('Tamarind Limited','Tamarind Public Limited Company')
        c=next(x for x in self.claims if x['op']=='term')
        self.labels[0]='fictitious tamarind'
        topics=choice(self.ratings()['main'][0],None)
        self.assertEqual(service(self.rows,c,topics,self.labels,self.templates)[0],'party')

    def test_choice(self):
        a=[2023,0,[0,1],3,0,2,0]
        b=[2023,0,[2],3,0,0,1]
        c=[2023,0,[4],3,0,1,0]
        d=[2023,2,[5],2,0,1,0]
        e=[2023,0,[1],1,0,1,0]
        self.assertEqual(choice([d,a,c,b],None)[2],[4])
        self.assertEqual(choice([a,b,c,d],[d])[2],[5])
        self.assertEqual(choice([a,b,c,d],[a,b])[2],[2])
        self.assertIsNone(choice([e],None))
        self.assertIsNone(choice([a],[e]))
        with self.assertRaises(Exception):
            choice([a],[a[:3]+[4,0,2,0]])

    def test_unusable_on_smaller_view(self):
        self.rows[4]['practice']=False
        self.assertEqual(self.trial()[1]['offered'],0)

    def test_templates_do_not_smuggle_extra_inputs(self):
        cases=[]
        for suffix in [' {wrong}',' {first}',' {first:x}',' {source}',' 22',' {first.name}']:
            x=fake_patterns()
            x['single'][0]+=suffix
            cases.append(x)
        z=fake_patterns()
        z['scope']=z['scope'].replace('zero','')
        cases.append(z)
        for case in cases:
            with self.assertRaises(Exception):
                check_patterns(case)
        t=fake_vocab()
        t[1]['terms'].append(t[0]['label'])
        with self.assertRaises(Exception):
            check_topics(t)
        self.groups[1].append(self.groups[0][0])
        with self.assertRaises(Exception):
            prepare([],self.groups)

    def test_answer_name_and_title(self):
        c=next(x for x in self.claims if x['op']=='term')
        topics=choice(self.ratings()['main'][0],None)
        for text,reason in [('network specification xyzzy','title'),
                            ('fictitious tamarind','party'),('zxqza','answer')]:
            self.labels[0]=text
            self.assertEqual(service(self.rows,c,topics,self.labels,self.templates)[0],reason)
        self.labels[0]='network specification'
        self.assertTrue(service(self.rows,c,topics,self.labels,self.templates)[2])

    def test_title_overlap_in_follow_on(self):
        c=next(x for x in self.claims if x['op']=='term')
        topics=choice(self.ratings()['main'][0],None)
        c['material']['args']['cue']='network specification'
        result,_,overlap=service(self.rows,c,topics,self.labels,self.templates)
        self.assertEqual(result,'available')
        self.assertTrue(overlap)

    def test_month_interval(self):
        self.assertEqual(window(self.rows[0],2023,2),'published in the second quarter of 2023')
        with self.assertRaises(Exception):
            window(self.rows[0],2023,3)
        reg=dict(source='contracts_register',text='Start date: 2023-10-01')
        self.assertEqual(window(reg,2023,0),'starting in 2023')
        self.assertEqual(window(reg,2023,4),'starting in the fourth quarter of 2023')

    def test_missing_and_doubtful_earlier_keys(self):
        def key(numbers):
            return dict(company_numbers=numbers,doubtful=[],all_linked=True,linked_by_same_name=[])
        fields=[dict(former=[],parties=['Sample Ltd'],also=[]),
                dict(former=[['Sample Limited','2000-08-01']],parties=['Other'],also=[])]
        self.assertEqual(former_conflicts(fields,[key(['x']),key(['x'])]),set())
        self.assertEqual(former_conflicts(fields,[key(['x']),key(['y'])]),{0})
        self.assertEqual(former_conflicts(fields,[key(['x']),key([])]),{0})
        second=key(['x'])
        second['doubtful']=[{}]
        self.assertEqual(former_conflicts(fields,[key(['x']),second]),{0})

    def test_suffix(self):
        self.assertFalse(tail_issue(self.rows[0]))
        for more in ['; Second Co',' Another LLC Ltd', ' & Co',' Company LLP']:
            self.assertTrue(tail_issue(dict(self.rows[0],text=self.rows[0]['text'].replace('Road','Road'+more))))
        self.assertFalse(tail_issue(dict(self.rows[0],text=self.rows[0]['text'].replace('Road','Road (lots 3/4)'))))

    def test_joint_limits(self):
        logs,_=self.trial()
        self.claims[0]['flags']={'earlier_history'}
        self.claims[1]['flags']={'earlier_history','open_period'}
        self.claims[2]['flags']={'shared_core'}
        self.claims[3]['flags']={'unconfirmed_name'}
        self.claims[4]['extra_alias']=True
        result,attr,counts=decisions(self.rows,self.claims,logs)
        self.assertEqual([x['last_level'] for x in result[:5]],[3,2,1,0,1])
        self.assertEqual(counts['former_conflict'],1)
        outcomes=measure(self.rows,self.claims,logs,result,attr)
        self.assertEqual([x['result']['candidates'] for x in outcomes.values()],[7,5,4])
        self.assertTrue(all(x['result']['coverage']==1 for x in outcomes.values()))
        self.assertTrue(all(x['result']['starts']==1 for x in outcomes.values()))

    def test_zero(self):
        self.assertEqual(measure([],[],[],[],[])['closed']['result']['coverage'],0)


if __name__=='__main__':
    unittest.main()
