"""Artificial metadata and hand-enumerated small cases only."""
import itertools
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import capacity
from records import AuditError


def fixture():
    rows=[]
    keys=[]
    def add(source,ids,split='practice',**flags):
        rid='x'+str(len(rows))
        rows.append(dict(id=rid,source=source,set=split))
        key=dict(id=rid,company_numbers=ids,all_linked=True,suppliers_named=len(ids),
                 linked_by_same_name=[],doubtful=[])
        keys.append({**key,**flags})
    add('contracts_register',['001'])
    add('payments',['001'])
    add('payments',['001'])
    add('find_a_tender',['001','AB2'],'main only')
    add('contracts_finder',['1'],'main only')
    add('ownership',['AB2'],'main only')
    add('company_register',['1'],'main only')
    return rows,keys


def get(rows,keys,*,cautious=False,distinct=False,near=(),changed=None):
    return capacity.pool(rows,keys,near,changed or set(),cautious=cautious,distinct_sources=distinct)


class Match(unittest.TestCase):
    def test_global_conflict(self):
        n,w=capacity.maximum({'p':{'c'},'h':{'c'},'other':{'a','b','z'}},
                            {'p':1,'h':1,'other':1})
        self.assertEqual(n,2)
        self.assertEqual(w,dict(groups=['h','p'],demand=2,available=1))

    def test_alternating_path(self):
        self.assertEqual(capacity.maximum({'a':{'a','b'},'b':{'a'}},{'a':1,'b':1})[0],2)

    def test_small_exhaustive(self):
        # Cross-check all 512 three by three graphs with all assignments.
        for bits in itertools.product((False,True),repeat=9):
            eligible={i:{j for j in range(3) if bits[i*3+j]} for i in range(3)}
            n,_=capacity.maximum(eligible,{i:1 for i in range(3)})
            exact=max(sum(s in eligible[i] for i,s in enumerate(perm))
                      for perm in itertools.permutations(range(3)))
            self.assertEqual(n,exact)

    def test_pool_scope(self):
        rows,keys=fixture()
        p=get(rows,keys)
        self.assertEqual(p['practice','longer'],{'001'})
        self.assertEqual(p['practice','prose'],set())
        self.assertEqual(p['hidden','two'],{'001','1','AB2'})
        self.assertEqual(p['hidden','missing'],{'001','1','AB2'})
        q=get(rows,keys,distinct=True)
        self.assertFalse(q['practice','longer'])
        self.assertEqual(q['hidden','longer'],{'001'})
        self.assertEqual(q['practice','collection'],{'001'})
        self.assertEqual(q['hidden','prose'],{'001','1','AB2'})

    def test_cautious_excludes_all_copy_endpoints(self):
        rows,keys=fixture()
        p=get(rows,keys,cautious=True,near=[dict(ids=['x1','x2'])],changed={'x4'})
        self.assertFalse(p['practice','two'])
        self.assertFalse(p['hidden','two'])
        self.assertFalse(p['hidden','prose'])
        self.assertTrue(p['hidden','field'])

    def test_no_derived_partial_or_uncertain_links_in_cautious_view(self):
        rows,keys=fixture()
        keys[0].update(linked_by_same_name=['001'])
        keys[4].update(doubtful=[dict(number='999')])
        keys[3].update(all_linked=False,company_numbers=['AB2'])
        self.assertFalse(get(rows,keys,cautious=True)['hidden','two'])
        self.assertTrue(get(rows,keys)['hidden','two'])

    def test_block_updates_misalignment_and_duplicate_numbers(self):
        for kind in ('updates','keys','numbers','near'):
            rows,keys=fixture()
            near=[]
            if kind=='updates':
                rows[-1]['set']='update'
            elif kind=='keys':
                keys.reverse()
            elif kind=='numbers':
                keys[1]['company_numbers']*=2
            else:
                near=[{'ids':['x7','x0']}]
            with self.assertRaises(AuditError):
                get(rows,keys,near=near)


if __name__=='__main__':
    unittest.main()
