"""Development fixtures only. No private audit inputs, random draws or real jobs."""
from fractions import Fraction as F
from pathlib import Path
import os
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys
import unittest

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import case_adapter as a
import calibration as c
import checkpoint2d as run


class Adapter(unittest.TestCase):
    def test_strict_data(self):
        for s in (b'{"n":1,"n":2}',b'1.5',b'NaN',b'Infinity'):
            with self.assertRaises(ValueError):
                a.parse(s)
        self.assertNotEqual(a.canonical({'x':True}),a.canonical({'x':1}))
        self.assertEqual(a.parse(a.canonical({'t':'λ'})),{'t':'λ'})

    def test_keys_and_slot_identity_without_grading(self):
        # Dummy opaque input tokens deliberately unsuitable for the scorer.
        rows = [{'id':i,'op':op,'input':{'index':i},'expected':{'dummy':True}}
                for i,op in enumerate(a.OPS,1)]
        blinded = a.inputs_only(rows)
        self.assertTrue(all('expected' not in x for x in blinded))
        key = [{'id':i,'expected':{'dummy':True}} for i in range(1,31)]
        self.assertEqual(a.verify_keys(rows,blinded,key),[])
        key[0]['expected']['dummy'] = 1
        self.assertEqual(a.verify_keys(rows,blinded,key),[1])
        with self.assertRaises(ValueError):
            a.score_all(rows,blinded,key)
        for wrong in (rows[:-1],rows[::-1],[rows[0]]+rows[:-1]):
            with self.assertRaises(ValueError):
                a.inputs_only(wrong)
        with self.assertRaises(ValueError):
            a.verify_keys(rows,blinded[::-1],key)

    def test_existing_typed_contract(self):
        data = dict(key=['count',11],reply=['count',11],aliases=[])
        self.assertEqual(a.run_one('grade',data),dict(correct=True,abstained=False,recall=None))
        data['reply'] = ['count','1.7']
        self.assertEqual(a.run_one('grade',data),{'review':True})
        self.assertTrue(a.run_one('ballot',{'votes':[True,False,True]})['correct'])
        self.assertEqual(a.run_one('repeated',dict(key=['year',11],aliases=[],
                         builds=['A'],replies=[['year',11]]*3)),
                         dict(correct='1',same=None,dependable=None,same_wrong=None))
        with self.assertRaises(ValueError):
            a.run_one('grade',{**data,'extra':1})
        with self.assertRaises(ValueError):
            a.run_one('repeated',dict(key=['year',11],aliases=[],builds=[],replies=[]))

    def test_paths_and_capture_conversion(self):
        path = dict(nodes=[['x','thing',['5']]],moves=[],starts=['x'],required=['5'])
        self.assertEqual(a.run_one('path',path),{'distance':0})
        delivery = dict(required=[11],addends=[],total=None,shown=[[11],[11],[12]])
        self.assertEqual(a.run_one('visible',delivery),dict(complete=2,unresolved=0,rate='2/3'))

    def test_statistical_conversions(self):
        self.assertEqual(a.run_one('cost',dict(gain='1/10',extra_answer_cost=0,build=30,
                                                update=0,days=0)),{'monthly':5})
        self.assertEqual(a.run_one('verdict',dict(gap='-0.9',group_variance=0,build_variance=0)),
                         {'verdict':'worse'})
        self.assertEqual(a.run_one('build',{'rates':['1/5','1/5','1/5']}),{'variance':'0'})

    def test_exclusive_output_prevents_overwrite(self):
        with TemporaryDirectory(dir=run.ROOT/'.git') as temp, patch.object(run,'STORE',Path(temp)):
            run.save('sentinel',{'x':1})
            with self.assertRaises(FileExistsError):
                run.save('sentinel',{'x':2})
            self.assertEqual(a.parse((Path(temp)/'sentinel').read_bytes()),{'x':1})


    def test_handoff_commit_cannot_change_scoring_implementation(self):
        def gate(modified):
            def version(*args):
                return b'' if args[0]=='status' else modified
            with (patch.object(run,'git',side_effect=version),
                  patch.object(run.subprocess,'run',side_effect=RuntimeError('gate reached'))):
                run.preflight('a'*40)
        with self.assertRaisesRegex(RuntimeError,'gate reached'):
            gate(b'HANDOFF.md\0log/runs.md\0')
        with self.assertRaises(ValueError):
            gate(b'HANDOFF.md\0work/scripts/scoring/answers.py\0')

    def test_receipts_roundtrip_through_controller_without_formal_attempts(self):
        old_mask = os.umask(0o077)
        self.addCleanup(os.umask,old_mask)
        fake = [{'id':i,'op':op,'input':{'slot':i},'expected':{'dummy':True}}
                for i,op in enumerate(a.OPS,1)]
        outputs = [{'id':r['id'],'state':'correct','actual':r['expected']} for r in fake]
        reports = [{'lead':0.2,'better':{'rate':0.999,'mcse':0.0001,'wilson95':[0.22,1.0]},
                    'threshold_met':True}]
        with (TemporaryDirectory(dir=run.ROOT/'.git') as temp,
                patch.object(run,'STORE',Path(temp)) as store,
                patch.object(run,'preflight'), patch.object(a,'score_all',return_value=outputs),
                patch.object(c,'draw',return_value={'dummy':True}) as draw,
                patch.object(c,'summary',return_value=reports), patch('builtins.print')):
            run.save('pin.json',{'dummy':True})
            run.save('schedule.json',[[0,0],[1,0]])
            run.save('author.json',fake)
            run.main('blind','dummy')
            run.save('checker.json',[{'id':r['id'],'expected':r['expected']} for r in fake])
            run.main('seal','dummy')
            run.main('cases','dummy')
            run.main('draws','dummy')
            run.main('verify','dummy')
            self.assertEqual(draw.call_count,2)
            self.assertEqual(a.parse(run.read('calibration.json'))['summary'],
                             run.stored_summary(reports))
            self.assertTrue(type(a.parse(run.read('cases.json'))['elapsed_ns']) is int)
            for step in ('cases','draws'):
                with self.assertRaises(FileExistsError):
                    run.main(step,'dummy')
            self.assertEqual(draw.call_count,2)
            with (store/'cases.json').open('ab') as f:
                f.write(b' ')
            with self.assertRaises(ValueError):
                run.main('verify','dummy')

class FakeGenerator:
    """Fixed boundary indices, never uses random samples."""
    def __init__(self,tickets):
        self.tickets = tickets
        self.k = 0

    def integers(self,low,high,*,size,dtype):
        if high==20_000:
            return np.tile(self.tickets,50).reshape(size).astype(dtype)
        if high==4:
            flags = np.ones(size,dtype=dtype)
            flags[0]=0
            return flags
        if high==3:
            return np.ones(size,dtype=dtype)
        if high==2:
            return np.array([1,0,1],dtype=dtype)
        raise AssertionError()

    def choice(self,n,*,size,replace,shuffle):
        if (n,size,replace,shuffle)!=(200,12,False,True):
            raise AssertionError()
        self.k += 1
        return np.arange(10*self.k,10*self.k+size)


class Calibration(unittest.TestCase):
    def test_prespecified_schedule_no_generation(self):
        with patch.object(c.np.random,'Generator',side_effect=AssertionError()):
            entries = c.schedule()
        self.assertEqual(len(entries),2000)
        self.assertEqual(len({x for row in entries for x in row[2:4]}),4000)
        self.assertEqual(run.checksum(a.canonical(entries)),run.SCHEDULE)
        with self.assertRaises(ValueError):
            c.seeds(0,1000)

    def test_integer_sampler_endpoints_without_randomness(self):
        for s,(left,zero,_) in enumerate(c.TICKETS):
            fake = FakeGenerator([left-1,left,left+zero-1,left+zero])
            rows = c._make_rows(s,fake)
            self.assertEqual([r.control_hits for r in rows[:8]],[3,3,1,0,3,1,1,0])
            self.assertEqual([r.graph_hits[0] for r in rows[:4]],[1,1,1,2])
            self.assertEqual([sum(r.graph_hits[j] for r in rows) for j in range(3)],[262,238,262])
            self.assertTrue(all(min(r.graph_hits)>=0 and max(r.graph_hits)<=3 for r in rows))

    def test_deterministic_group_check_on_known_counts(self):
        fixed = np.zeros((10_000,100),dtype=np.int64)
        fixed[5000:,:] = 99
        fixed.flags.writeable = False
        rows = [c.Row(q,(int(q=='q000'),0,0),0) for q in c.IDS]
        known = F(10_000*50**2,9_999*1800**2)
        c.check_resamples(rows[::-1],fixed,known)
        with self.assertRaises(ValueError):
            c.check_resamples(rows,fixed,known*F(9999,10000))

    def test_count_edges_and_consistency(self):
        # Artificial aggregate arithmetic only. Never call draw or the bootstrap here.
        entries = c.schedule()
        def fake_summary(a_count,b_count):
            results = []
            for s,i,_,_,digest in entries:
                win = i < (a_count,b_count)[s]
                results.append(dict(scenario=s,index=i,manifest=digest,gap='1/5' if win else '0',
                                    group='0',build='0',verdict='better' if win else 'no big gain'))
            return c.summary(entries,results)
        self.assertEqual([r['threshold_met'] for r in fake_summary(10,950)],[True,True])
        self.assertEqual([r['threshold_met'] for r in fake_summary(11,949)],[False,False])
        with self.assertRaises(ValueError):
            c.summary(entries,[])
        for k in (0,1000):
            low,hi = c._uncertainty(k)['wilson95']
            self.assertTrue(0<=low<hi<=1)
            self.assertAlmostEqual(low if k==0 else hi,k/1000)


if __name__=='__main__':
    unittest.main()
