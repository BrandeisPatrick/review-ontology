"""Known fixtures only. No authorization, study rows, attempt files or data access."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
from diagnostic import count
from opportunities import project, profiles
from packing import solve, link_capacity
from positions import QUOTAS, slots, structure
from restricted import compare


def populate(n=1, *, mismatch=False, shares=False):
    rows, keys, visible = [],[],[]
    def put(source, name, text, firm, subset):
        idx = str(len(rows))
        rows.append({'source':source,'id':idx,'set':'practice' if subset else 'main only'})
        keys.append(dict(id=idx,company_numbers=[str(firm)],suppliers_named=1,
                         all_linked=True,doubtful=[],linked_by_same_name=[]))
        visible.append(dict(source=source,text=text))
    for k in range(n):
        name = f'x{k}'
        side = k<60
        title = 'X' if shares else 'Y'+name
        put('contracts_finder',name,f'Title: {title}\nAwarded to: {name}, q\n'
            'Description: a b c d e f g h 2 units',k,side)
        alt = 'd'+name if mismatch else name
        put('company_register',alt,f'Name: {alt}\nFormed on: 2000-02-29',k,side)
        for j in (0,1):
            put('payments',alt,f'financial year 200{j}-0{j+1}\nSupplier: {alt}\n'
                'Total paid: GBP 12.25 on 1 lines, 1 invoice numbers',k,side)
    return rows,keys,compare(visible)


class PrepTests(unittest.TestCase):
    def test_exact_shape(self):
        self.assertEqual(len(set(slots())),260)
        self.assertEqual(Counter((x.side,x.kind) for x in slots()),QUOTAS)
        p = structure()
        self.assertEqual(p['practice']['source_omissions'],[112,128])
        self.assertEqual(p['hidden']['source_omissions'],[220,250])
        self.assertEqual(p['hidden']['no_record'],510)

    def test_full_from_start_to_independent_checker(self):
        rows,keys,data = populate(260)
        report = count(rows,keys,data,set(),set())
        for name,row in report['screens'].items():
            self.assertEqual(row['maximum_linked_firms'],95)
            self.assertEqual(row['filled'],260)
            self.assertEqual(row['joint_minimum'],50)
            self.assertTrue(row['full_structural_fit'])

    def test_identifiers_alone_do_not_make_a_visible_link(self):
        rows,keys,data = populate(5,mismatch=True)
        data[0]['quantity']=False
        result = count(rows,keys,data,set(),set())['screens']
        self.assertEqual(result['reference']['maximum_linked_firms'],5)
        self.assertEqual(result['visible']['maximum_linked_firms'],0)
        self.assertEqual(result['visible']['supplier_pools']['practice']['prose'],5)
        self.assertEqual(result['numeric']['supplier_pools']['practice']['prose'],4)

    def test_all_rows_count_for_collisions(self):
        rows,keys,data=populate(2,shares=True)
        data[-1]['party']=data[0]['party']
        keys[-1]['company_numbers']=[]
        keys[-1]['all_linked']=False
        entries,ex=project(rows,keys,data,{'4'},{'7'})
        self.assertEqual(ex['repeated_start'],2)
        self.assertEqual(ex['ambiguous_party'],5)
        self.assertFalse(any(e.anchor for e in entries))
        self.assertEqual(ex['excluded'],6)
        keys[2]['linked_by_same_name']=['0']
        data[2]['year']=None
        data[2]['party']='x3'
        data[3]['party']='x3'
        entries,ex=project(rows,keys,data,{'4'},{'7'})
        self.assertFalse(entries[3].target)
        self.assertEqual(ex['name_only'],1)

    def test_one_percent_equality_and_sign(self):
        rows,keys,data=populate()
        for a,b,want in [(100,9900,0),(101,9899,1),(-1,1,0),(-4,5,1),(500,500,1)]:
            data[2]['pence'],data[3]['pence']=a,b
            entries,_=project(rows,keys,data,set(),set())
            _,counts=profiles(entries,'visible')
            self.assertEqual(counts['practice','collection'],want)

    def test_floor_respects_slots_and_rare_type(self):
        choices={j:{('hidden',('longer',)):((j,),)} for j in range(50)}
        self.assertEqual(link_capacity(choices),30)
        for j in range(20):
            choices[j]['hidden',('two',)]=((j,),)
        self.assertEqual(link_capacity(choices),50)
        self.assertEqual(solve(choices)[:3],(50,50,50))

    def test_joint_floor_conflicts_with_rare_practice_record(self):
        # 49 suppliers fit all 95 links. The 50th is also the eighth distinct
        # candidate for practice field. No full solution meets both.
        choices={}
        def add(side,kind,repeat=False):
            row=len(choices)*2
            choices[row]={(side,(kind,)):((row,),)}
            if repeat:
                choices[row][side,(kind,kind)]=((row,),(row+1,))
        for (s,k),n in QUOTAS.items():
            if s=='hidden' and k in ('two','longer'):
                pairs=32 if k=='two' else 14
                for _ in range(pairs):
                    add(s,k,True)
                n-=2*pairs
            for _ in range(n):
                add(s,k)
        self.assertEqual(solve(choices)[:3],(260,49,0))
        choices[0]['hidden',('two',)]=((0,1),)
        self.assertEqual(solve(choices)[:3],(259,50,50))

    def test_reservation_never_overwrites(self):
        import diagnostic
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as td, patch.object(diagnostic,'STORE',Path(td)/'attempt'):
            diagnostic.reserve('synthetic',{},'test','test')
            receipt=diagnostic.STORE/'started.json'
            original=receipt.read_bytes()
            with self.assertRaises(FileExistsError):
                diagnostic.reserve('different',{},'test','test')
            self.assertEqual(receipt.read_bytes(),original)

    def test_pins_require_resolved_paths_for_indirect_modules(self):
        import diagnostic, source, witness
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scoring'))
        import conditions
        self.assertEqual(len(diagnostic.resolve_imports()),17)
        with patch.object(source.local,'__file__',str(Path(__file__).resolve())):
            with self.assertRaises(ValueError):
                diagnostic.resolve_imports()

    def test_single_supply_and_two_disjoint_hidden(self):
        a=('practice',('field',))
        b=('hidden',('field','missing'))
        x={0:{a:((0,),),b:((0,),(1,))}}
        n,cap,floor,assignment=solve(x)
        self.assertEqual((n,cap,floor),(2,0,0))
        self.assertEqual([s for s,_,_ in assignment],['hidden','hidden'])
        self.assertEqual(solve({}),(0,0,0,()))

    def test_distinct_physical_rows(self):
        rows,keys,data=populate()
        entries,_=project(rows,keys,data,set(),set())
        opts,_=profiles(entries,'visible')
        self.assertNotIn(('hidden',('prose','two')),opts[0])
        self.assertIn(('hidden',('field','two')),opts[0])

    def test_small_brute_force_with_same_kind_hidden_slots(self):
        a=('practice',('field',))
        b=('hidden',('field','field'))
        choices={j:{a:((2*j,),),b:((2*j,),(2*j+1,))} for j in range(14)}
        feasible=[2*sum(p)+p.count(0) for p in product((0,1),repeat=14)
                  if p.count(0)<=8 and 2*sum(p)<=25]
        self.assertEqual(solve(choices)[0],max(feasible))
        self.assertEqual(max(feasible),26)

    def test_nonoptimal_status_is_never_a_result(self):
        class Failure:
            success=False
        with patch('packing.milp',return_value=Failure()):
            with self.assertRaises(ValueError):
                solve({0:{('hidden',('field',)):((0,),)}})


if __name__=='__main__':
    unittest.main()
