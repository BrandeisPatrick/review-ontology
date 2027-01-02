"""Run both independent readers with the actual process controls on invented rows."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
from restricted import READERS, compare, read_isolated


class RestrictedTests(unittest.TestCase):
    def test_no_extra_fields_reach_a_reader(self):
        for name in READERS:
            for value in [[dict(source='payments',text='x',private='fixture')],
                          [dict(source='payments',text=[])],
                          [dict(source='unknown',text='x')], ()]:
                with patch('restricted.subprocess.Popen') as launch:
                    with self.assertRaises(ValueError):
                        read_isolated(name,value)
                    launch.assert_not_called()

    def test_empty_inputs_after_access_denied(self):
        self.assertEqual(compare([]),[])

    def test_agreement_on_characters_and_signed_amounts(self):
        inputs = []
        for i in range(400):
            inputs.extend([
                dict(source='contracts_finder',text='Title: B_'+str(i)+'\nAwarded to: Q&X Ltd, x\n'
                     'Description: a b c d e f g h 8 units'),
                dict(source='payments',text='financial year 1999-00\nSupplier: Q and X Limited\n'
                     'Total paid: GBP -0.09 on 2 lines, 2 invoice numbers'),
                dict(source='company_register',text='Name: Q & X LIMITED\nFormed on: 29/2/2000')
            ])
        data = compare(inputs)
        self.assertTrue(all(v['party']=='q and x limited' for v in data))
        self.assertTrue(all(v['quantity'] and v['prose'] for v in data[::3]))
        self.assertTrue(all(v['pence']==-9 and v['year']==1999 for v in data[1::3]))
        self.assertTrue(all(v['formed']=='2000-02-29' for v in data[2::3]))

    def test_unplanned_worker(self):
        with self.assertRaises(ValueError):
            read_isolated('other',[])


if __name__ == '__main__':
    unittest.main()
