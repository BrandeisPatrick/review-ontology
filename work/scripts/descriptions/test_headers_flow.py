"""Fictional field tokens only. No private writer or prior history required."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import fields_only as projection
import prior_inputs as previous
import wording
import header_fixtures
import balance
import test_check_balance as cases


def fixed_patterns():
    pay='GBP Trafford Council'
    return {code:[' '.join([*(['{'+k+'}' for k in sorted(wording.fields(code))]),
                             pay if code in wording.PRICE else 'X',ordinal])
                  for ordinal in ('One','Two','Three')] for code in previous.OPS}


class HeaderFlow(unittest.TestCase):
    def setUp(self):
        self.rows,self.claims,self.values=header_fixtures.examples()
        self.pos,self.view=projection.projection(self.rows)
        self.i=self.pos[0]
        self.small=projection.projection(self.rows,True)[0]
        self.p=fixed_patterns()
        self.q=['Contracts Finder 2023-10-10 Classification 0 '+x for x in ('One','Two','Three')]
        self.d=dict(ref=0,mode='scope',extra=False,starts=self.q)
        self.large={(self.i,'scope',False):2}
        self.sub={(self.i,'scope',False):1}

    def test_projection(self):
        projection.enforce(self.view)
        self.assertEqual(len(self.view),8)
        self.assertEqual(len(self.small),4)
        for row in self.view:
            self.assertEqual(set(row),{'source','fields'})
            self.assertIn(row['source'],projection.NAMES)
            self.assertNotIn('Supplier',row['fields'])
            self.assertNotIn('Awarded to',row['fields'])
        for k in ['key','request','hidden','ordinal','group','practice','previous']:
            with self.assertRaises(ValueError):
                projection.enforce([{**self.view[0],k:True}])
            with self.assertRaises(ValueError):
                projection.enforce([dict(source='contracts_finder',
                                         fields={**self.view[0]['fields'],k:['X']})])

    def test_repeated(self):
        self.rows[0]['text']+='\nSubject: Extra Field\nSubject: Again: Same'
        _,view=projection.projection(self.rows)
        self.assertEqual(view[0]['fields']['Subject'],['Classification 0','Extra Field','Again: Same'])
        self.assertEqual(wording.bound(view[0],self.q,'scope',False),'qualifier')

    def test_construction(self):
        self.assertEqual(wording.templates({'patterns':self.p}),self.p)
        for addition in [' {start}',' {bad}',' {}',' @',' [masked]',' {year.__class__}']:
            fake=fixed_patterns()
            fake['supplier_date'][0]+=addition
            with self.assertRaises(ValueError):
                wording.templates(dict(patterns=fake))
        bad=fixed_patterns()
        bad['supplier_total'][1]=bad['supplier_total'][1].replace('GBP','X')
        with self.assertRaises(ValueError):
            wording.templates(dict(patterns=bad))

    def test_validation(self):
        a,p=wording.candidates([dict(patterns=self.p),self.d],self.pos)
        self.assertEqual(a,self.p)
        for results in [[self.d,self.d],[{**self.d,'mode':'test'}],[{**self.d,'ref':True}],
                        [{**self.d,'extra':0}],[{**self.d,'extra':False,'x':'v'}]]:
            with self.assertRaises(ValueError):
                wording.candidates([dict(patterns=self.p)]+results,self.pos)
        x={'ref':0,'mode':'scope','extra':False,'day_count':1}
        self.assertEqual(wording.resolutions([x],self.pos),self.sub)
        for results in [[x,x],[{**x,'day_count':0}],[{**x,'ref':8}],[{**x,'day_count':True}]]:
            with self.assertRaises(ValueError):
                wording.resolutions(results,self.pos)

    def test_binding(self):
        self.assertEqual(wording.bound(self.view[0],self.q,'scope',False),'ok')
        self.assertEqual(wording.bound(self.view[0],self.q,'scope',True),'binding')
        for x,reason in [(' Stub 0','title'), (' []','start'),(' @','start')]:
            q=[a+x for a in self.q]
            self.assertEqual(wording.bound(self.view[0],q,'scope',False),reason)
        self.assertEqual(wording.bound(self.view[0],self.q,'context',False),'fields')

    def test_missing_either(self):
        _,p=wording.candidates([dict(patterns=self.p),self.d],self.pos)
        for large,small,result in [(self.large,self.sub,'ok'),(self.large,{},'small_conflict'),
                                   ({},self.sub,'main_conflict')]:
            x=wording.inspect(self.rows,self.view,self.pos,p,large,small)
            self.assertEqual(x[self.i,'scope'],result)
        self.large[self.i,'scope',True]=2
        p[self.i,'scope']=(True,self.q)
        self.assertEqual(wording.inspect(self.rows,self.view,self.pos,p,self.large,self.sub)
                         [self.i,'scope'],'prefer_single')

    def test_no_hints(self):
        for s,value,op in [('4/4/2015','2015-04-04','supplier_date'),
                           ('04/4/2015','2015-04-04','supplier_date'),
                           ('551.60',55160,'supplier_spend'),
                           ('551',55100,'supplier_spend'),
                           ('551',['1994-01-01',55100],'supplier_pair'),
                           ('Alpha, BETA','Alpha Beta','term')]:
            self.assertTrue(wording.cues(s,value,op))
        self.assertFalse(wording.cues('5511',55100,'supplier_spend'))

    def test_rendering(self):
        a,p=wording.candidates([dict(patterns=self.p),self.d],self.pos)
        for token,want in [('', 'ok'),(' Unit 0 Ltd','supplier'),(' Unit 0','supplier'),
                           (' 0 Stub','title'),(' Foxtrot Echo','answer')]:
            p[self.i,'scope']=(False,[q+token for q in self.q])
            modified,review,info=wording.combine(self.rows,self.claims,self.values,self.view,
                                                  self.pos,a,p,self.large,self.sub)
            self.assertEqual(review[0]['decision'],want)
            self.assertEqual(modified[0]['described'],want=='ok')
            self.assertFalse(modified[0]['day_only'])
            self.assertEqual(modified[0]['small_day_only'],want=='ok')
            self.assertEqual(sum(info['scope_variants'].values()),int(want=='ok'))

    def test_historical_bindings(self):
        proposals=[]
        decisions=[]
        for i,x in enumerate(self.claims):
            b=self.values[i]
            y=dict(x,answer=b['answer'],cue=b['args'].get('cue'),group=0)
            if x['op']=='continuation':
                y['cue']=0
            proposals.append(y)
            decisions.append(dict(decision='ok',practice={} if x['small'] else None))
        proposals.append({'op':'term'})
        decisions.append({'decision':'main_conflict'})
        claims,values=previous.components(self.rows,0,proposals,decisions,['component'])
        self.assertEqual(claims,self.claims)
        self.assertEqual(values,self.values)
        with self.assertRaises(ValueError):
            previous.components(self.rows,0,proposals,decisions[:-1],['component'])
        with patch.object(previous.control,'sealed_index',return_value=dict(commit='0'*40)):
            with self.assertRaises(ValueError):
                previous.checked()


class Balanced(unittest.TestCase):
    def fixture(self,p,h):
        x=cases.Balance()
        x.fill(p,h)
        for r in x.rows:
            r['text']='Supplier: Example'
        for c in x.claims:
            c.update(extra=False,day_only=True,context=False,shared_pair=False,small_day_only=True)
            if c['op']=='passage':
                c['op']='term'
            if c['op'] in previous.OPS:
                c['described']=True
        return x

    def test_full(self):
        x=self.fixture(6,24)
        report=balance.evaluate(x.rows,x.claims)
        self.assertEqual(report['filled'],260)
        self.assertEqual(report['scope_count'],129)
        self.assertEqual(report['witness']['practice']['contributing_rows'],90)
        self.assertEqual(report['witness']['hidden']['contributing_rows'],315)
        self.assertEqual(report['imbalance_numerator'],6)
        self.assertEqual(report['witness']['practice']['scope'],28)
        self.assertEqual(report['witness']['practice']['scope_main_day_unique'],28)
        self.assertEqual(report['witness']['practice']['scope_small_day_unique'],28)
        self.assertEqual(report['witness']['hidden']['scope'],101)
        self.assertEqual(report['witness']['practice']['two_record_discovery'],10)

    def test_nearest_feasible(self):
        x=self.fixture(8,22)
        report=balance.evaluate(x.rows,x.claims)
        self.assertEqual(report['practice_timelines'],8)
        self.assertEqual(report['hidden_timelines'],22)
        self.assertEqual(report['imbalance_numerator'],168)
        self.assertEqual(report['scope_count'],129)

    def test_maximize_second(self):
        x=self.fixture(6,24)
        x.claims+=[dict(c,described=False) for c in x.claims if c['described']]
        self.assertEqual(balance.evaluate(x.rows,list(reversed(x.claims)))['scope_count'],129)
        x.claims[0].update(described=True)
        with self.assertRaises(ValueError):
            balance.evaluate(x.rows,x.claims)

    def test_fail_closed(self):
        x=self.fixture(6,24)
        with patch.object(balance.check_balance,'verify',return_value=False):
            with self.assertRaises(ValueError):
                balance.balance(x.rows,x.claims)
        with self.assertRaises(ValueError):
            balance.balance(x.rows,x.claims[:-1])


if __name__=='__main__':
    unittest.main()
