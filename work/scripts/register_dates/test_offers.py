"""Closed-world tests with only invented strings and symbolic roles."""
import calendar
from pathlib import Path
import json
import unittest
import sys
HOME=Path(__file__).resolve().parent
sys.path.insert(0,str(HOME))
import date_gate as g
import offers
import date_examples as ex
import date_fit
import read_dates
import phrasing


class Opportunities(unittest.TestCase):
    def setUp(self):
        self.rows,self.picks,self.flags=ex.fixture()
        self.labels,_=phrasing.check_topics(ex.fake_vocab())
        self.templates=ex.fake_patterns()
        self.forms=ex.fake_questions()

    def make(self):
        ids,view=g.projection(self.rows,False)
        values=read_dates.process(dict(rows=view))
        g.valid(values,view)
        return offers.build(self.rows,dict(zip(ids,values,strict=True)),self.picks,self.flags,
                            self.labels,self.templates,self.forms)

    def replace(self,i,a,b):
        self.assertIn(a,self.rows[i]['text'])
        self.rows[i]['text']=self.rows[i]['text'].replace(a,b)

    def test_join_all_stages(self):
        programs=[(HOME/n).read_bytes() for n in ('read_dates.py','check_dates.py')]
        version=json.loads((HOME/'versions.json').read_bytes())
        self.assertEqual(ex.synthetic(programs,version,self.templates,self.forms),9)

    def test_exact_input_only(self):
        self.rows.append(dict(source='payments',text='Unknown string',practice=True))
        self.rows[1]['practice']=False
        ids,view=g.projection(self.rows,True)
        self.assertEqual(ids,[0,2,3,4,5])
        self.assertFalse(any(t in g.prepare(view) for t in
                             [b'Quokka',b'Contract ID',b'Supplier',b'firm',b'practice',b'Quill']))
        for extra in (' hidden','\n','--'):
            with self.assertRaises(Exception):
                g.prepare([[view[0][0]+extra]])
        with self.assertRaises(Exception):
            g.prepare([[view[0][0],'Supplier: Test']])

    def test_controller_calendar(self):
        for y in [1000,1600,1700,1800,1900,2000,2100,2024,9999]:
            for m in range(1,13):
                last=calendar.monthrange(y,m)[1]
                for d in (1,last,last+1):
                    answer=f'{y}-{m:02}-{d:02}' if d<=last else None
                    self.assertEqual(g.independent(f'x: {d}/{m}/{y}'),answer)
                    self.assertEqual(g.independent(f'x: {y}-{m:02}-{d:02}'),answer)
        for invalid in ('', '1/02/03','2024-3-01','２０２３-01-01','Jan','01/13/1987'):
            self.assertIsNone(g.independent('x: '+invalid))

    def test_wrong_date_with_valid_shape(self):
        _,view=g.projection(self.rows,True)
        values=read_dates.process(dict(rows=view))
        values[0]['dates'][0][0]='2021-01-03'
        with self.assertRaises(Exception):
            g.valid(values,view)

    def test_opposite_edition_id_collision(self):
        self.rows[2]['practice']=False
        self.replace(2,'2026-27-Q2','2025-26-Q4')
        self.replace(2,'fabricated2','FABRICATED-0')
        checked,_=self.make()
        self.assertIn('duplicate_id',checked[0]['holds'])
        self.assertIn('edition_alone',checked[2]['holds'])

    def test_unknown_or_equal_start_contests_same_title(self):
        for j in (1,5):
            self.replace(j,'Quill '+chr(97+j),'Quill A')
        checked,_=self.make()
        self.assertIn('same_title_period',checked[0]['holds'])
        self.replace(1,'1/4/2022','2/4/2022')
        checked,_=self.make()
        self.assertIn('same_title_period',checked[0]['holds'])
        self.assertIn('same_title_period',checked[1]['holds'])
        self.replace(5,'Quill A','Quill F')
        checked,_=self.make()
        self.assertEqual(checked[0]['holds'],[])

    def test_invalid_value_is_never_a_gap(self):
        self.rows[1]['text']+='\nCurrent end date: '
        checked,options=self.make()
        self.assertEqual(checked[1]['holds'],['dates'])
        self.assertTrue(all(x['claim']['op']=='register_end' for x in options))

    def test_control_requires_same_mode_edition_and_side(self):
        checked,opts=self.make()
        lead=next(o for o in opts if o['claim']['op']=='register_gap')
        others=[o for o in opts if o['claim']['op']=='register_end']
        for o in others:
            if o['attributes']['mode']=='current':
                if o['claim']['refs']==[0]:
                    o['edition']='2025-26-Q4'
                else:
                    o['claim']['small']=False
            o['state']='candidate'
        lead['state']='candidate'
        offers.pair_controls(opts)
        self.assertEqual(lead['state'],'no_listed_control')

    def test_holds_and_missing_choice(self):
        self.flags[1]={'other_former','known_rename'}
        self.rows[0]['flags']=1
        self.picks[2]=None
        checked,offered=self.make()
        self.assertEqual([x['holds'] for x in checked[:3]],
                         [['source'],['known_rename','other_former'],['no_choice']])
        self.assertFalse(offered)

    def test_early_history_and_warnings(self):
        self.flags[0]={'earlier_history'}
        self.flags[1]={'shared_core'}
        self.flags[2]={'former_label'}
        _,options=self.make()
        self.assertEqual({o['claim']['refs'][0] for o in options},{0})
        self.assertEqual(len(options),3)

    def test_supplier_title_and_unsafe_clues(self):
        for term,state in [('mythical quokka','party'),('quill a topic distinct','title'),
                           ('contact','unsafe'),('2023-05-08','answer')]:
            with self.subTest(obstacle=state):
                self.labels[0]=term
                _,opts=self.make()
                first=next(o for o in opts if o['claim']['refs']==[0])
                self.assertEqual(first['state'],state)

    def test_duplicate_answers_remain_distinct_roles(self):
        checked,opts=self.make()
        detail=offers.summary(self.rows,checked,opts)
        self.assertEqual(detail['listed']['modes'],dict(initial=3,current=2,possible=3))
        self.assertEqual(detail['listed']['distinct_rows'],3)
        self.assertEqual(detail['listed']['same_date'],2)
        a,b=[o for o in opts if o['attributes']['alias_date']]
        self.assertEqual(a['value'],b['value'])
        self.assertNotEqual(a['attributes']['mode'],b['attributes']['mode'])

    def test_no_listed_date_on_entire_record(self):
        row=self.rows[1]
        row['text']='\n'.join(x for x in row['text'].splitlines() if 'end date:' not in x)
        checked,_=self.make()
        self.assertIn('no_end_observed',checked[1]['holds'])

    def test_invalid_forms(self):
        for suffix in (' {other}',' {edition}','\n',' 3',';',' contact'):
            f=ex.fake_questions()
            f['current'][0]+=suffix
            with self.assertRaises(Exception):
                offers.validate(f)

    def test_observation_and_gap_share_the_row(self):
        _,opts=self.make()
        one=[o for o in opts if o['claim']['refs']==[1]]
        r=date_fit.compare_pools(self.rows,[],[],one)
        self.assertEqual(r['date_only']['added'],2)
        self.assertEqual(r['with_leads']['added'],1)
        for v in r.values():
            self.assertEqual(v['current']['coverage'],1)

    def test_two_absences_share_firm(self):
        _,opts=self.make()
        self.rows.append(dict(firm=1,source='company_register',flags=0,practice=True))
        prior=[dict(op='absent_year',small=True,refs=[6],described=False)]
        one=[o for o in opts if o['claim']['op']=='register_gap']
        r=date_fit.compare_pools(self.rows,prior,[{}],one)
        self.assertIsNone(r['date_only']['current'])
        self.assertEqual(r['with_leads']['current']['coverage'],1)
        self.assertEqual(r['with_leads']['current']['services'],1)

    def test_generic_requests_cannot_repeat_across_roles(self):
        self.forms['initial'][0]=self.forms['current'][2].upper().replace('EDITION}','edition}')
        with self.assertRaises(Exception):
            offers.validate(self.forms)

    def test_identical_full_wording_withholds_all_sides_before_pairing(self):
        samples=[dict(requests=['other','ALPHA.'],state='candidate'),
                 dict(requests=['beta','gamma'],state='candidate'),
                 dict(requests=['alpha','delta'],state='candidate'),
                 dict(requests=['alpha','theta'],state='title')]
        offers.collision_check(samples)
        self.assertEqual([x['state'] for x in samples],['collision','candidate','collision','title'])

    def test_description_cannot_inject_a_date_before_supplier(self):
        self.replace(1,'Supplier:', 'Description: Example\nCurrent end date: 2024-01-01\nSupplier:')
        self.rows[2]['text']+='\ncontinued field text'
        checked,offered=self.make()
        self.assertTrue(all('line_structure' in checked[i]['holds'] for i in (1,2)))
        self.assertTrue(all(o['claim']['refs']==[0] for o in offered))

    def test_non_date_strings_never_reach_an_isolated_role(self):
        self.rows[0]['text']+='\nCurrent end date: Imaginary example'
        _,view=g.projection(self.rows,False)
        self.assertEqual(view[0][-1],'Current end date: ?')
        self.assertNotIn(b'Imaginary',g.prepare(view))
        out=read_dates.process(dict(rows=view))
        g.valid(out,[r['text'].splitlines() for r in self.rows])
        self.assertEqual(out[0]['dates'][2],['2023-05-08',None])
        with self.assertRaises(Exception):
            g.prepare([[view[0][0],'Current end date: Imaginary example']])

    def test_empty_skips_prior_solver(self):
        r=date_fit.compare_pools([],[],[],[])
        self.assertTrue(all(x==dict(added=0,solved=False,current=None) for x in r.values()))
        self.assertEqual(date_fit.calculate([],[],[])['coverage'],0)


if __name__=='__main__':
    unittest.main()
