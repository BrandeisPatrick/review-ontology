"""Synthetic checks. No real identifiers or data files."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import capacity
import reuse
from records import AuditError


def cases(sources):
    rows=[dict(id=str(i),source=s,set='main only') for i,s in enumerate(sources)]
    keys=[dict(id=r['id'],company_numbers=['x'],suppliers_named=1,linked_by_same_name=[],
               all_linked=True,doubtful=[]) for r in rows]
    return rows,keys


N='find_a_tender'
C='contracts_register'
P='payments'
F='company_register'


class Reuse(unittest.TestCase):
    def test_no_reusing_single_anchor(self):
        rows,keys=cases((N,P,F))
        self.assertFalse(reuse.triples(rows,keys,[],set()))

    def test_need_two_sources(self):
        rows,keys=cases((N,C,C))
        self.assertFalse(reuse.triples(rows,keys,[],set()))

    def test_separate_records(self):
        for sources in ((N,C,F),(N,N,P),(P,N,C,C)):
            rows,keys=cases(sources)
            self.assertEqual(len(set(reuse.triples(rows,keys,[],set())['x'])),3)

    def test_no_private_flag_or_near_copy(self):
        rows,keys=cases((N,C,F))
        self.assertFalse(reuse.triples(rows,keys,[],{'2'}))
        self.assertFalse(reuse.triples(rows,keys,[dict(ids=['0','1'])],set()))
        keys[1]['all_linked']=False
        self.assertFalse(reuse.triples(rows,keys,[],set()))

    def test_repeated_id_does_not_create_a_row(self):
        rows,keys=cases((N,C,F))
        rows[2]['id']=keys[2]['id']=rows[1]['id']
        self.assertFalse(reuse.triples(rows,keys,[],set()))
        with self.assertRaises(AuditError):
            capacity.pool(rows,keys,[],set(),cautious=True,distinct_sources=True)

    def test_competing_firm(self):
        called=[]
        n,_=capacity.maximum({reuse.PAIR:{'a','b'},('hidden','field'):{'a'}},
                             {reuse.PAIR:2,('hidden','field'):1},verify_complete=lambda x:called.append(True))
        self.assertEqual(n,2)
        self.assertFalse(called)

    def test_quotas_and_disjoint_rows(self):
        eligible={g:set() for g in capacity.DEMAND}
        owners={}
        for g,n in capacity.DEMAND.items():
            for i in range(n-(2 if g in reuse.SINGLES else 0)):
                firm='toy'+str(len(owners))
                owners[firm]=(g,i)
                eligible[g].add(firm)
        pairs={}
        for i in (0,1):
            firm='pair'+str(i)
            pairs[firm]=tuple(range(3*i,3*i+3))
            owners[firm]=reuse.PAIR,i
            for g in reuse.SINGLES:
                eligible[g].add(firm)
        reuse.verify_expansion(owners,eligible,pairs)
        pairs['pair1']=pairs['pair0']
        with self.assertRaises(AuditError):
            reuse.verify_expansion(owners,eligible,pairs)


if __name__=='__main__':
    unittest.main()
