"""Artificial payment reports. No supplier data."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parent))
import report_pair as r


class Pairs(unittest.TestCase):
    def setUp(self):
        self.first = ('Payment practices report\nCompany: Fixture\nStart date: s\nEnd date: e\n'
                      'Filed: f\nField one: 10\nField two: a: b')

    def test_same_values_later_filing(self):
        later=self.first.replace('Filed: f','Filed: g')
        a=r.compare(self.first,later)
        self.assertFalse(a['same_filing_date'])
        self.assertEqual(a['identical_fact_fields'],2)
        self.assertEqual(a['differing_fact_fields'],0)
        self.assertNotIn('Fixture',str(a))

    def test_conflicting_and_one_sided(self):
        later=self.first.replace('10','11')+'\nDeleted: item'
        a=r.compare(self.first,later)
        self.assertEqual(a['identical_fact_fields'],1)
        self.assertEqual(a['differing_fact_fields'],1)
        self.assertEqual(a['one_sided_fact_fields'],1)

    def test_split_order(self):
        d={'records.jsonl':[dict(id='b',set='main only',source='payment_reports',text=self.first),
                            dict(id='a',set='practice',source='payment_reports',text=self.first+'\nExtra: one')],
           'keys/record_keys.jsonl':[dict(id=k,company_numbers=['f'],source_url='fictional'+k) for k in 'ab'],
           'keys/near_copies.jsonl':[{'ids':['b','a']}]}
        a=r.inspect(d)
        self.assertEqual(a['practice_only_fields'],1)
        self.assertEqual(a['main_only_fields'],0)
        self.assertTrue(a['same_single_link'])
        self.assertTrue(a['different_source_urls'])

    def test_additional_fields_in_main_only(self):
        extended=self.first+''.join(f'\nAdditional {k}: example' for k in range(17))
        d={'records.jsonl':[dict(id='b',set='main only',source='payment_reports',text=extended),
                            dict(id='a',set='practice',source='payment_reports',text=self.first)],
           'keys/record_keys.jsonl':[dict(id=k,company_numbers=['fixture'],source_url='example'+k)
                                     for k in 'ab'],
           'keys/near_copies.jsonl':[{'ids':['a','b']}]}
        a=r.inspect(d)
        self.assertEqual((a['practice_only_fields'],a['main_only_fields'],
                          a['identical_fact_fields'],a['differing_fact_fields']),(0,17,2,0))
        d['keys/near_copies.jsonl']*=2
        with self.assertRaises(r.m.AuditError):
            r.inspect(d)

    def test_other_format(self):
        with self.assertRaises(r.m.AuditError):
            r.compare(self.first,self.first+'\nUnparsed')


if __name__=='__main__':
    unittest.main()
