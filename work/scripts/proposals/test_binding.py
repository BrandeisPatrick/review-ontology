"""Ordinal fixtures exercise both size views, answer independence and duplicate facts."""
from pathlib import Path
import sys
from hashlib import sha256
import unittest
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from admission import precheck, reconcile, projection, assess, references, no_inline_ids, literal
from isolate import run
from summary import summarize


def row(name,text,firm=1,small=True):
    return dict(source=name,text=text,firm=firm,practice=small,flags=0)


def fixtures():
    return [
        row('company_register','Name: A1 LTD\nFormed on: 2000-01-01'),
        row('contracts_register','Contract: C9\nStart date: 2001-01-01\nSupplier: A1 Limited'),
        row('payments','financial year 2001-02\nSupplier: A1 LTD\n'
            'Total paid: GBP -100.01 on 1 lines, 1 invoice numbers')]


def sample():
    return dict(op='supplier_pair',refs=[1,0,2],loc=['title','C9'],span='',year=None,
                answer=['2000-01-01',-10001],requests=['C9 2001-02 '+x for x in 'abc'])


def screen(rows,drafts):
    pre=precheck(rows,drafts)
    code=(HERE/'validator.py').read_bytes()
    checked=run('validator',code,sha256(code).hexdigest(),dict(rows=rows,claims=pre[2]))
    checker=references(rows,[dict(company_numbers=[str(r['firm'])]) for r in rows])
    return reconcile(rows,drafts,pre,checked,checker)


class Binding(unittest.TestCase):
    def test_private_tokens_and_held_rows(self):
        records=[dict(id=i,set='practice',source='payments',text=str(i)) for i in range(3)]
        keys=[dict(id=i,company_numbers=['9'],suppliers_named=1,all_linked=True,doubtful=[],
                   linked_by_same_name=[] if i!=2 else ['9']) for i in range(3)]
        rows=projection(records,keys,{0,1},{1,2})
        self.assertEqual([r['flags'] for r in rows],[1,3,6])
        self.assertEqual([r['firm'] for r in rows],[1,1,None])
        self.assertFalse(any('id' in r or 'company_numbers' in r for r in rows))

    def test_both_sizes_and_signed_amount(self):
        rows=fixtures()
        accepted,history,r=screen(rows,[sample()])
        self.assertEqual(len(accepted),1)
        self.assertTrue(accepted[0]['small'])
        self.assertEqual(r['small_checked'],1)
        self.assertEqual(r['sizes_differ'],0)
        self.assertEqual(summarize(rows,accepted)['filled'],1)
        rows[0]['practice']=False
        other,_,r=screen(rows,[sample()])
        self.assertEqual(len(other),1)
        self.assertFalse(other[0]['small'])
        self.assertEqual(r['small_checked'],0)

    def test_new_collision_is_not_hidden_success(self):
        rows=fixtures()
        rows.append(row('company_register','Name: A1 Limited',2,False))
        good,h,r=screen(rows,[sample()])
        self.assertFalse(good)
        self.assertEqual(h[0]['practice'],'ok')
        self.assertEqual(h[0]['main'],'collision')
        self.assertEqual(r['sizes_differ'],1)

    def test_wrong_answer_and_incomplete_views(self):
        bad=sample()
        bad['answer'][1]=10001
        rows=fixtures()
        good,h,r=screen(rows,[bad])
        self.assertFalse(good)
        self.assertEqual(r['outcomes'],{'main_disagree':1})
        with self.assertRaises(ValueError):
            reconcile(rows,[bad],precheck(rows,[bad]),[],None)

    def test_reject_cues_and_scope_inconsistency(self):
        rows=fixtures()
        for word,issue in (('C9 2001-02 A1 LTD','supplier_in_link'),('C9 2001-02 100.01','answer_cue'),
                           ('C9','binding'),('C9 2001-02 [0]','restricted_text')):
            candidate=sample()
            candidate['requests'][-1]=word
            self.assertEqual(assess(rows,candidate)[0],issue)
        candidate=sample()
        candidate['answer'][1]=True
        self.assertEqual(assess(rows,candidate)[0],'answer_type')

    def test_locator_changes_do_not_multiply_records(self):
        rows=fixtures()
        claims=screen(rows,[sample(),sample()])[0]
        report=summarize(rows,claims)
        self.assertEqual(report['filled'],1)
        self.assertEqual(report['distinct_resources'],1)
        self.assertEqual(report['linked_spelling'],{'variant':1})

    def test_no_practice_cap_and_only_two_hidden_uses(self):
        for small in (True,False):
            rows=[row('payments',str(i),1,small) for i in range(4)]
            candidates=[dict(op='paid',refs=[j],small=small,loc=['firm','']) for j in range(4)]
            self.assertEqual(summarize(rows,candidates)['filled'],4 if small else 2)

    def test_absence_leads_never_receive_value_credit(self):
        rows=fixtures()
        rows.append(row('payments','financial year 2002-03\nSupplier: X2',2))
        candidate=dict(op='absent_year',refs=[0],year=2002,loc=['firm',''],span='',answer=None,
                       requests=['A1 LTD 2002-03 '+x for x in 'abc'])
        accepted,_,r=screen(rows,[candidate])
        self.assertEqual(r['outcomes'],{'absence_pending':1})
        report=summarize(rows,accepted)
        self.assertEqual(report['witness_candidate_answers'],0)
        self.assertEqual(report['witness_unverified_absences'],1)

    def test_unprojected_links_and_unlikely_time(self):
        rows=fixtures()
        keys=[dict(company_numbers=['1']) for r in rows]
        rows.append(dict(rows[-1],flags=4,firm=None))
        keys.append(dict(company_numbers=['1','2']))
        self.assertEqual(references(rows,keys)(sample()),'official_ambiguity')
        rows[1]['text']='Contract: C9\nSupplier: A1 Limited'
        rows[0]['text']='Name: A1 LTD\nFormed on: 2002-04-01'
        self.assertEqual(references(rows[:3],keys[:3])(sample()),'time_conflict')
        rows[0]['text']='Name: A1 LTD\nFormed on: 31/3/2002'
        self.assertEqual(references(rows[:3],keys[:3])(sample()),'ok')

    def test_dates_names_and_inline_markers(self):
        self.assertFalse(literal('11/4/2020','1/4/2020'))
        self.assertFalse(literal('C99','C9'))
        self.assertTrue(literal('(C9).','C9'))
        bad=sample()
        rows=fixtures()
        rows[0]['text']='Name: A1 LTD\nFormed on: 2001-03-24'
        self.assertEqual(references(rows,[dict(company_numbers=['1'])]*3)(bad),
                         'anchor_predates_formation')
        rows[0]['text']='Name: THE A1 LTD\nFormed on: 2000-03-24'
        rows[1]['text']='Contract: C9\nSupplier: THE A1 LTD'
        rows[2]['text']=rows[2]['text'].replace('A1 LTD','THE A1 LTD')
        bad['requests'][-1]='C9 2001-02 A1 Limited'
        self.assertEqual(assess(rows,bad)[0],'supplier_in_link')
        for token in ['r00001','A0000001']:
            with self.assertRaises(ValueError):
                no_inline_ids([dict(id='r00001',text='0 '+token+'.')],
                              [dict(company_numbers=['A0000001'])])

    def test_empty_is_not_a_result(self):
        report=summarize([],[])
        self.assertFalse(report['full_screen_fit'])
        self.assertEqual(report['gap'],260)


if __name__=='__main__':
    unittest.main()
