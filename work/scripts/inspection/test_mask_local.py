"""Local proposal and reconciliation tests. All examples are invented."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import independent_privacy as separate
import mask_local as scan
import reconcile
from test_independent_privacy import fake, add, MAIN, KEYS

LEX=({'ava','élodie'},{'example','testeur'})


class Toy:
    def encode(self,text,*,disallowed_special):
        return list(text)


class Local(unittest.TestCase):
    def propose(self,d):
        original=copy.deepcopy(d)
        c,e,h=scan.propose(d,LEX,Toy())
        self.assertEqual(original,d)
        for x in c[MAIN]:
            if x['cleaned']:
                self.assertEqual(x['tokens'],len(x['text']))
        return c,e,h

    def trace(self,d):
        c,e,h=self.propose(d)
        counts=separate.verify(d,c,e)
        self.assertFalse(counts['verification_error'])
        return reconcile.reconcile(c,LEX,counts,h,d)

    def test_same_spelling_only(self):
        d=fake()
        add(d,"Entry\nSupplier: Ava Example\nOther: Ava Example")
        add(d,"Entry\nSupplier: Élodie Testeur\nLine texts seen: A. Example")
        add(d,"Entry\nSupplier: A. Example")
        c,e,h=self.propose(d)
        self.assertEqual(len(e),5)
        self.assertEqual(len({x['after'] for x in e}),3)
        self.assertEqual(e[0]['after'],e[1]['after'])
        self.assertNotIn("Ava",c[MAIN][0]["text"])
        self.assertEqual((c,e,h),self.propose(d))
        d['masks'].append(dict(find='toy',put='[supplier]'))
        self.assertNotEqual(e[0]['after'],self.propose(d)[1][0]['after'])

    def test_weak_label_needs_two_sources(self):
        d=fake()
        add(d,"Entry\nSupplier: Fiction Example")
        add(d,"Entry\nName: Fiction Example Ltd",source='company_register',
            company='01234567',official='Fiction Example Ltd')
        self.assertEqual(len(self.propose(d)[1]),0)
        self.assertIn('hold ambiguous two-word label',{t[-1] for t in self.trace(d)})
        add(d,"Entry\nSupplier: Fiction Example Limited",
            company='01234567',official='Fiction Example Ltd')
        self.assertEqual(len(self.propose(d)[1]),0)
        self.assertFalse(d[KEYS][0]['all_linked'])
        self.assertIn('registered and trading spelling',{t[-1] for t in self.trace(d)})

    def test_protect_unverified_personal_stem(self):
        for label in ('Ava Example Ltd','A. Example Limited','Élodie Testeur plc'):
            d=fake()
            add(d,'Entry\nSupplier: '+label)
            c,e,_=self.propose(d)
            self.assertEqual([x['before'] for x in e],[label])
            self.assertNotIn(label,c[MAIN][0]['text'])
            d=fake()
            add(d,'Entry\nSupplier: '+label,company='01234567',official=label)
            self.assertEqual(self.propose(d)[1],[])

    def test_trading_name(self):
        d=fake()
        add(d,"Entry\nSupplier: Ava Example trading as Fiction Services")
        c,e,_=self.propose(d)
        self.assertEqual([x['before'] for x in e],['Ava Example'])
        self.assertIn('trading as Fiction Services',c[MAIN][0]['text'])

    def test_multi_winner_multiline_comma_and_repeat(self):
        d=fake()
        add(d,"Entry\nAwarded to: Fiction, Ltd, Flat 1,\n9 Fiction Street (lots 2)\n"
              "Awarded to: Toy Services, FLAT 1, 9 Fiction Street (lots 3)",source='find_a_tender',n=2)
        c,e,h=self.propose(d)
        self.assertEqual(len(e),3)
        self.assertTrue(all(x['reason']=='potential home address' for x in e))
        self.assertIn('Fiction, Ltd, [private address]\n[private address] (lots 2)',c[MAIN][0]['text'])
        self.assertEqual([t[-1] for t in h if t[3]=='address'],['mask','mask'])

    def test_unmarked_address_after_person(self):
        d=fake()
        add(d,"Entry\nAwarded to: Ava Example, 90 Fiction Road. Award date 2025-01-03",
            source='contracts_finder')
        c,e,_=self.propose(d)
        self.assertEqual(len(e),2)
        self.assertIn('[private address]. Award date 2025-01-03',c[MAIN][0]['text'])

    def test_numeric_fields(self):
        d=fake()
        add(d,"Entry\nLine texts seen: 07700 900123\nTotal paid: £1,208.50\nDate: 2025-01-03")
        add(d,"Entry\nReference: FAKE01234567890",source='contracts_finder')
        c,e,h=self.propose(d)
        self.assertEqual([x['after'] for x in e],['[phone]'])
        self.assertIn('£1,208.50',c[MAIN][0]['text'])
        self.assertIn('2025-01-03',c[MAIN][0]['text'])
        self.assertIn('reference field',{x[-1] for x in h})
        self.assertFalse(scan.company_reference("Reference: FAKE01234567890 more",15,'01234567890'))

    def test_notice_requires_three_checks(self):
        d=fake()
        v='001234-2025'
        r=add(d,'Public notice, Find a Tender '+v,source='find_a_tender')
        k=d[KEYS][0]
        k['draft_id']='fts-'+v
        self.assertFalse(scan.notice(r,k,len(r['text']),v))
        k['source_url']='https://www.find-tender.service.gov.uk/Notice/'+v
        self.assertTrue(scan.notice(r,k,len(r['text']),v))
        self.assertFalse(scan.notice(r,k,len(r['text'])-1,v))

    def test_contact_field_and_obfuscation(self):
        d=fake()
        add(d,"Entry\nContact: Ava Example\nDescription: example [at] test [dot] invalid")
        self.assertEqual(self.propose(d)[1][0]['after'],'[personal contact]')
        self.assertIn('hold contact field',{t[-1] for t in self.trace(d)})

    def test_unknown_number_holds(self):
        d=fake()
        add(d,"Entry\nOther: 07700 900123")
        self.assertEqual(self.propose(d)[1],[])
        self.assertIn('hold number',{t[-1] for t in self.trace(d)})

    def test_reconciliation_cannot_skip_a_flag(self):
        d=fake()
        add(d,"Entry\nSupplier: Fiction Services Ltd")
        with self.assertRaises(ValueError):
            reconcile.reconcile(d,LEX,{'candidate_explicit_contact_fields':1})


if __name__=='__main__':
    unittest.main()
