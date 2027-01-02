"""Only invented tokens, no writer or project input required."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import notice_view as view
import resources as rs
import notice_fixtures as fake
import fit


def invented():
    rows,keys=fake.samples(2)
    anchor='Sector 1 renewals'
    answer='third fourth'
    built=dict(op='continuation',refs=[0],loc=anchor,cue=0,answer=answer,
               requests=[' '.join([anchor,'Contracts Finder','2018-04-15','component',ordinal])
                         for ordinal in ('one','two','three')])
    return rows,keys,built


class Tokens(unittest.TestCase):
    def setUp(self):
        self.rows,self.keys,self.d=invented()
        self.labels=['component']
        self.groups=[['third fourth','fifth']]
        self.bad={'status':'role','answer':None}
        self.ok={'status':'ok','answer':self.d['answer']}

    def prep(self,held=()):
        return rs.prepare(self.rows,[self.d],set(held),self.labels)

    def assess(self,**kwargs):
        return rs.assess(self.rows,{**self.d,**kwargs},set(),self.labels)

    def test_minimal(self):
        states,routes,claims=self.prep()
        self.assertEqual((states,routes),(['pending'],[0]))
        self.assertEqual(set(claims[0]),{'op','refs','loc','cue'})
        a=view.route('writer',self.rows,self.labels,self.groups)
        b=view.route('validator',self.rows,self.labels,self.groups,claims)
        self.assertEqual(set(a),{'rows','groups','labels'})
        self.assertEqual(set(b),{'rows','groups','claims'})
        self.assertEqual(b['claims'],claims)
        for key in ['answer','requests','grade','offset','evaluation']:
            with self.assertRaises(ValueError):
                view.route('validator',self.rows,self.labels,self.groups,
                           [dict(claims[0],**{key:None})])

    def test_fails_closed(self):
        claims=self.prep()[2]
        with self.assertRaises(ValueError):
            view.route('writer',self.rows,self.labels,self.groups,claims)
        with self.assertRaises(ValueError):
            view.route('validator',self.rows,self.labels,self.groups,None)
        for k,v in [('refs',[True]),('refs',[0,0]),('refs',[2]),('cue',True),
                    ('cue',1),('cue','0'),('loc','delta'),('op','age')]:
            with self.assertRaises(ValueError):
                view.route('validator',self.rows,self.labels,self.groups,
                           [{**claims[0],k:v}])
        for key in ['firm_id','raw','previous','id']:
            with self.assertRaises(ValueError):
                view.route('writer',[{**self.rows[0],key:None}],self.labels,self.groups)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            rs.prepare(self.rows,[self.d,self.d],set(),self.labels)

    def test_previous_withheld(self):
        result=self.prep([0])
        self.assertEqual(result,(['earlier_notice'],[],[]))
        valid,audit,report=rs.review(self.rows,self.keys,[self.d],result,[],{0})
        self.assertEqual(valid,[])
        self.assertEqual(audit[0]['decision'],'earlier_notice')
        self.assertEqual(report['distinct_new'],0)
        self.assertEqual(report['distinct_previous'],1)

    def test_normalized(self):
        self.assertEqual(self.assess(),'pending')
        self.rows[0]['text']+='\nX: third, FOURTH'
        self.assertEqual(self.assess(),'term')
        self.rows[0]['text']=self.rows[0]['text'].replace('third, FOURTH','other')
        q=self.d['requests'][:]
        q[0]+=' Third! Fourth'
        self.assertEqual(self.assess(requests=q),'answer_cue')
        q[0]='abc'
        self.assertEqual(self.assess(requests=q),'binding')
        q[0]=q[1]
        self.assertEqual(self.assess(requests=q),'wording')
        self.assertEqual(self.assess(answer='[masked]'),'term')

    def test_unsafe(self):
        for x in ('@','\n','[x]','www.'+'example.invalid','telephone:'):
            q=self.d['requests'][:]
            q[0]+=' '+x
            self.assertEqual(self.assess(requests=q),'wording')
        self.rows[0]['flags']=1
        self.assertEqual(self.assess(),'scope')

    def test_motifs(self):
        for op,cue,answer in [('named','Park','Alpha Park'),
                              ('expansion','ABG','Alpha Beta Gamma')]:
            q=[s+' '+cue for s in self.d['requests']]
            self.assertEqual(self.assess(op=op,cue=cue,answer=answer,requests=q),'pending')
        for c in ['Park!',True,'Road name','Number']:
            self.assertFalse(view.clue('named',c,1))
        for c in ('A','ab','XY1','AB CD','ABCDEFGA','AB\n',None):
            self.assertFalse(view.clue('expansion',c,1))

    def test_practice(self):
        for x,y,z in [(self.ok,self.bad,'small_role'),(self.bad,self.ok,'main_role'),
                      (self.ok,{**self.ok,'answer':'abc'},'small_disagree'),
                      (self.ok,self.ok,'ok')]:
            pre=self.prep()
            valid,audits,info=rs.review(self.rows,self.keys,[self.d],pre,
                                        [dict(main=x,practice=y)],set())
            self.assertEqual(audits[0]['decision'],z)
            self.assertEqual(info['different'],int(z!='ok'))
            self.assertEqual(info['distinct_new'],int(z=='ok'))
            self.assertEqual(len(valid),int(z=='ok'))

    def test_missing_or_extra_review(self):
        for results in [[],[dict(main=self.ok,practice=None)],
                        [dict(main=self.ok,practice=self.ok,private=None)]]:
            with self.assertRaises(ValueError):
                rs.review(self.rows,self.keys,[self.d],self.prep(),results,set())
        self.rows[0]['practice']=False
        with self.assertRaises(ValueError):
            rs.review(self.rows,self.keys,[self.d],self.prep(),
                      [dict(main=self.ok,practice=self.ok)],set())

    def test_different_version(self):
        with patch.object(rs.pool,'prior_bundles',return_value=([],set())), \
             patch.object(rs.dispatch,'sealed',return_value={'commit':'0'*40}):
            with self.assertRaises(ValueError):
                rs.previous([],[])

    def test_real_size_row_shape(self):
        rows,_=fake.samples(2717)
        view.route('writer',rows,self.labels,self.groups)
        with self.assertRaises(ValueError):
            view.route('writer',rows+[rows[0]],self.labels,self.groups)


class VerifierFixtures(unittest.TestCase):
    def test_checks_and_scale(self):
        import verify_notice
        import test_verify_notice
        view.authorize((HERE/'verify_notice.py').read_bytes())
        test_verify_notice.run(verify_notice.process)
        test_verify_notice.stress(verify_notice.process)


class Priority(unittest.TestCase):
    def test_lexicographic(self):
        rows=[dict(firm=1,flags=0) for _ in range(3)]
        claims=[dict(op='age',refs=[0,1],small=True),dict(op='supplier_date',refs=[2,0],small=True)]
        chosen,_,n,_=fit.optimize(rows,claims,minimize_age=True)
        self.assertEqual(n,1)
        self.assertEqual(chosen[0][1],1)
        chosen,_,n,_=fit.optimize(rows,claims[:1],minimize_age=True)
        self.assertEqual(n,1)
        self.assertEqual(chosen,(('practice',0),))

    def test_primary(self):
        rows=[dict(firm=1,flags=0) for _ in range(4)]
        claims=[dict(op='age',refs=[0,1],small=False),dict(op='supplier_date',refs=[2,0],small=False),
                dict(op='named',refs=[2],small=False)]
        chosen,_,n,_=fit.optimize(rows,claims,minimize_age=True)
        self.assertEqual(n,2)
        self.assertEqual(set(chosen),{('hidden',0),('hidden',2)})


if __name__=='__main__':
    unittest.main()
