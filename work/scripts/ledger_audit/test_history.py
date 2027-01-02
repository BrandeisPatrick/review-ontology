"""Reference validation using in-memory stand-ins only."""
from types import SimpleNamespace
from pathlib import Path
import unittest
from unittest.mock import patch

from history import registry, control

FIXTURE=Path('fictional-source-for-tests')


class References(unittest.TestCase):
    def setUp(self):
        self.private=[dict(source='payments',id='r'+str(i)) for i in range(454)]
        self.keys=[dict(company_numbers=[str(i)]) for i in range(454)]
        self.reference=[dict(company_number=str(i),in_update_set=False,records={'payments':['r'+str(i)]},
                  official_name='Example '+str(i),former_names=[],names={'payments':['Trial '+str(i)]})
                  for i in range(454)]
        self.reference.append(dict(company_number='other',in_update_set=True))

    def exercise(self,corrupt=False):
        blob=b''.join(control.encode(x) for x in self.reference)
        spec=dict(file='dataset/keys/companies.jsonl',**control.digest(blob))
        contents={FIXTURE/'source'/'MANIFEST.csv':b'fixture',
                  FIXTURE/'source'/'dataset--keys--companies.jsonl':blob+(b' ' if corrupt else b'')}
        def read(p,limit):
            self.assertLessEqual(len(contents[p]),limit)
            return contents[p]
        source=SimpleNamespace(
            local=SimpleNamespace(base=lambda:FIXTURE,directory=lambda p:p,read_local=read),
            records=SimpleNamespace(sha=lambda b:b,MANIFEST=b'fixture',csv_rows=lambda b:[spec]))
        with patch.object(control,'source',source):
            return registry(self.private,self.keys)

    def test_only_current_scope(self):
        firms,seal=self.exercise()
        self.assertEqual(len(firms),454)
        self.assertNotIn('other',firms)
        self.assertEqual(firms['11']['aliases'],['Trial 11'])
        self.assertEqual(len(seal['sha256']),64)

    def test_source_and_reference_must_agree(self):
        self.private[44]['source']='ownership'
        with self.assertRaises(Exception):
            self.exercise()

    def test_duplicate_reverse_reference(self):
        self.reference[0]['records']['payments'].append('r0')
        with self.assertRaises(Exception):
            self.exercise()

    def test_cannot_include_update(self):
        self.reference[56]['in_update_set']=True
        with self.assertRaises(Exception):
            self.exercise()

    def test_size_and_digest(self):
        with self.assertRaises(Exception):
            self.exercise(corrupt=True)


if __name__=='__main__':
    unittest.main()
