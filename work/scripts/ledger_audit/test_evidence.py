"""Use only made-up strings. Never access private data or a live invocation."""
import unittest
import json
from pathlib import Path

from ledger_fixtures import example, synthetic
from history import year_tokens
from field_gate import compare, safe_view, form
from evidence import challenge, overview, same, core, closed, risks, rebuild
import extract_fields
import check_fields


class Challenges(unittest.TestCase):
    def setUp(self):
        self.rows,self.keys,self.firms,self.claims=example()
        self.programs=[(Path(__file__).parent/f).read_bytes()
                       for f in ('extract_fields.py','check_fields.py')]

    def fields(self):
        payload={'rows':[dict(source=r['source'],text=r['text']) for r in self.rows]}
        a=extract_fields.process(payload)
        b=check_fields.process(payload)
        self.assertEqual(json.dumps(a,sort_keys=True),json.dumps(b,sort_keys=True))
        for r,f in zip(self.rows,a,strict=True):
            form(f,r['source'])
        return a

    def check(self):
        return challenge(self.rows,self.keys,self.fields(),self.firms,self.claims)[0]

    def test_live_denials_on_invented(self):
        self.assertEqual(synthetic(self.programs),14)

    def test_no_claims_in_payload(self):
        with self.assertRaises(Exception):
            safe_view(self.rows)
        with self.assertRaises(Exception):
            safe_view([dict(source='payments',text='visible',id='x')])
        with self.assertRaises(Exception):
            safe_view([dict(source='payments',text='visible',practice=True)])

    def test_main_catches_missing_spelling_in_practice(self):
        self.rows.append(dict(source='payments',practice=False,firm=None,flags=4,
            text=self.rows[2]['text'].replace('Invented Rill Ltd','Secondary')+
                 '\nAlso written: Invented Rill Ltd'))
        self.keys.append(dict(company_numbers=[]))
        x=self.check()[1]
        self.assertEqual(x['practice'],[])
        self.assertIn('other_account',x['main'])
        self.assertIn('shared_label',x['all'])

    def test_possible_unknown_period_other_account(self):
        self.rows.append(dict(source='payments',practice=True,firm=2,flags=1,
            text='Payments summary, Trafford Council, financial year 2023-25\nSupplier: Invented Rill LLP'))
        self.keys.append(dict(company_numbers=['y']))
        self.firms['y']=dict(current='Invented Rill LLP',earlier=[],aliases=[])
        x=self.check()[1]
        self.assertIn('shared_core',x['all'])
        self.assertIn('possible_account',x['all'])
        self.assertNotIn('other_account',x['all'])
        self.assertNotIn('shared_label',x['all'])
        self.assertEqual(core(('abc','llp')),('abc',))

    def test_period_tokens(self):
        observed=year_tokens(['2023-24 2023-24', '2024-01-12', '2024-25 2023-24'])
        self.assertEqual(observed,[['2023-24'],[],['2023-24','2024-25']])
        self.claims[1]['periods']=observed
        self.assertEqual(self.check()[1]['all'],['extra_period','year'])
        self.claims[1]['periods']=[['2024-25']]*3
        self.assertIn('year',self.check()[1]['all'])

    def test_uncut_award_line(self):
        self.rows[4]['text']=self.rows[4]['text'].replace(', Invented locality',
                                                   ', Invented locality; Another joint venture')
        self.assertEqual(self.check()[10]['all'],['multi_role'])

    def test_doubtful_link_possible_only(self):
        self.rows.append(dict(source='payments',practice=False,firm=None,flags=4,
            text='Unknown\nSupplier: Unrelated name'))
        self.keys.append(dict(company_numbers=[],doubtful=[dict(number='x')]))
        x=self.check()[1]
        self.assertEqual(x['main'],['doubtful_account'])
        self.assertEqual(x['practice'],[])

    def test_reference_alias(self):
        self.firms['x']['aliases'].append('Second trading style')
        self.rows.append(dict(source='payments',practice=False,firm=None,flags=4,
            text='Unknown\nSupplier: Second trading style'))
        self.keys.append(dict(company_numbers=[]))
        self.assertIn('other_account',self.check()[1]['all'])

    def test_unrelated_mention(self):
        self.firms['y']=dict(current='Imaginary Willows Ltd',earlier=[],aliases=[])
        self.rows[4]['text']+='\nDescription: Note from Imaginary Willows Limited'
        flags=self.check()[10]['all']
        self.assertEqual(flags,['other_name_in_text'])
        self.rows[4]['text']+='suffix'
        self.assertEqual(self.check()[10]['all'],[])

    def test_history(self):
        self.firms['x'].update(current='Invented Waters Ltd',
                               earlier=[('Invented Rill Ltd','2022-10-01')])
        checks=self.check()
        self.assertIn('history_conflict',checks[0]['all'])
        self.assertIn('expired_name',checks[1]['all'])
        self.assertIn('known_rename',self._before_rename())
        self.assertNotIn('expired_name',self._before_rename())

    def _before_rename(self):
        self.rows[1]['text']=self.rows[1]['text'].replace('1/9/2024','1/9/2020')
        return self.check()[2]['all']

    def test_role_and_contribution(self):
        self.rows[4]['text']+='\nAwarded to: Invented Rill Ltd'
        self.assertIn('party',self.check()[10]['all'])
        self.rows[2]['text']+='\nAlso written: Rill trading as Fictitious'
        self.assertIn('multi_role',self.check()[1]['all'])

    def test_time_and_membership(self):
        self.rows[0]['text']=self.rows[0]['text'].replace('1/3/2019','1/5/2023')
        self.assertIn('formation_conflict',self.check()[7]['all'])
        self.assertTrue(closed(2025))
        self.assertFalse(closed(2026))
        self.assertFalse(closed(9999))
        self.rows[3]['text']=self.rows[3]['text'].replace('2024/25','2026/27').replace('2024-11','2027-01')
        self.assertIn('open_period',self.check()[6]['all'])
        self.assertIn('future_month',self.check()[6]['all'])

    def test_arithmetic_types(self):
        self.assertFalse(same(['1999-01',True],['1999-01',1]))
        self.assertFalse(same(1,1.0))
        fields=self.fields()
        c=self.claims[6]
        fields[2]['total'],fields[3]['total']=99,1
        c['value']=100
        self.assertEqual(risks(c,fields),{'two_totals'})
        fields[2]['total'],fields[3]['total']=98,2
        self.assertEqual(risks(c,fields),set())
        c['refs'].reverse()
        self.assertEqual(risks(c,fields),{'year'})
        fields[2]['total']=None
        self.assertIn('value',risks(c,fields))
        self.assertIsNone(rebuild('age',[fields[0],fields[3]]))

    def test_no_result_when_typed_amount_does_not_match(self):
        self.rows[2]['text']=self.rows[2]['text'].replace('1.02','1.01')
        x=self.check()
        self.assertEqual(x[7]['all'],['months','value'])
        self.assertEqual(x[1]['all'],['months','value'])
        self.assertEqual(x[8]['all'],[])

    def test_payload_integrity(self):
        f=self.fields()[2]
        for key,val in [('year',True),('consistent',False),('first','2023-04'),('months',[])]:
            with self.assertRaises(Exception):
                form(dict(f,**{key:val}),'payments')
        self.keys[2]['company_numbers']=['y']
        with self.assertRaises(Exception):
            self.check()

    def test_identical_subsets_not_resolved_twice(self):
        f=self.fields()
        checks,views=challenge(self.rows,self.keys,f,self.firms,self.claims)
        original=overview(self.rows,f,self.claims,checks,views)
        self.assertTrue(all(x['conditional'] is None for x in original['limits'].values()))
        self.claims[1]['value']=999
        checks,views=challenge(self.rows,self.keys,f,self.firms,self.claims)
        subsets=overview(self.rows,f,self.claims,checks,views)['limits']
        self.assertEqual([x['new_solution'] for x in subsets.values()],[True,False,False])
        self.assertEqual(subsets['identity']['conditional'],subsets['fields']['conditional'])

    def test_duplicate_period_or_location_does_not_trigger_new_solve(self):
        self.claims.append(dict(self.claims[8],year=2026,periods=[['2026-27']]*3))
        self.claims.append(dict(self.claims[1],value=200))
        f=self.fields()
        checks,views=challenge(self.rows,self.keys,f,self.firms,self.claims)
        subsets=overview(self.rows,f,self.claims,checks,views,previous={'filled':4})['limits']
        self.assertEqual([x['retained'] for x in subsets.values()],[15,15,14])
        self.assertEqual([x['new_solution'] for x in subsets.values()],[False,False,False])
        self.assertEqual(subsets['caution']['conditional'],{'filled':4})

    def test_no_survivors(self):
        f=self.fields()
        for item in f:
            item['header']=False
        checks,views=challenge(self.rows,self.keys,f,self.firms,self.claims)
        out=overview(self.rows,f,self.claims,checks,views)
        self.assertEqual(out['limits']['fields']['conditional']['filled'],0)

    def test_long_zero_padding(self):
        self.rows[2]['text']=self.rows[2]['text'].replace('GBP 1.02','GBP '+'0'*5000+'1.02')
        self.assertEqual(self.fields()[2]['total'],102)


if __name__=='__main__':
    unittest.main()
