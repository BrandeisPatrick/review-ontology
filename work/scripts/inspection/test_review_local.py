"""Synthetic-only tests for supplemental S2 checks. No access to private data."""
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from test_independent_privacy import add, fake, MAIN, KEYS
import review_local as review
from records import AuditError
import screen_text
import mask_local
import reconcile


class Checks(unittest.TestCase):
    def flags(self,text):
        d=fake()
        add(d,text)
        lex=({'ava','élodie'},{'example','testeur','green'})
        return [h[-1] for h in screen_text.screen(d,lex)]

    def test_bare_pair_in_prose(self):
        self.assertIn('hold bare name pair',self.flags("Entry\nDescription: Delivered by Ava Example"))
        self.assertIn('hold bare name pair',self.flags("Entry\nÉLODIE TESTEUR"))

    def test_contact_overrides_premises(self):
        self.assertIn('hold named person near contact cue',
                      self.flags("Entry\nDetails: Call Ava Example Road"))

    def test_multiline_ending_only_inside_verified_boundary(self):
        award="Entry\nAwarded to: Fiction Services, Test Road,\nAva Green,\nAB1 2CD (lots 1)"
        self.assertIn('place ending within verified address boundary',self.flags(award))
        self.assertIn('hold bare name pair',self.flags(award.replace('AB1 2CD','unknown')))
        self.assertIn('hold bare name pair',self.flags("Entry\nAva Green,\n"+award))

    def test_only_the_address_span_is_exempt(self):
        award="Entry\nAwarded to: Fiction Services, Test Road,\nAB1 2CD (lots 1) Ava Green"
        self.assertIn('hold bare name pair',self.flags(award))

    def test_legal_ending_does_not_clear_person(self):
        for label in ('Ava Example Limited','A. Example Ltd','Élodie Testeur plc'):
            for field in ('Supplier','Also written','Awarded to'):
                with self.subTest(field=field,label=label):
                    trail=', 2 Toy Street (lots 1)' if field=='Awarded to' else ''
                    body='Entry\n'+field+': '+label+trail
                    self.assertIn('hold suffix without corroboration',self.flags(body))
        self.assertIn('hold suffix without corroboration',
                      self.flags('Entry\nSupplier: Fiction Ltd trading as Ava Example Ltd'))

    def test_unstructured_legal_ending_needs_evidence(self):
        self.assertIn('hold free pair with legal ending',
                      self.flags('Entry\nDescription: Ava Example Ltd'))
        self.assertIn('hold free pair with legal ending',
                      self.flags('Entry\nAwarded to: Toy Services, Toy Road (lots 1) Ava Example Ltd'))
        self.assertIn('hold free pair with legal ending',
                      self.flags('Entry\nA Ltd, Ava Example Ltd, B Ltd, another.'))
        self.assertIn('enumerated businesses with procurement and sector terms',
                      self.flags('Entry\nProviders include Toy Design Ltd, Ava Example Ltd, B Ltd, C.'))
        self.assertIn('hold named person near contact cue',
                      self.flags('Entry\nContact Toy Design Ltd, Ava Example Ltd, B Ltd, providers.'))

    def test_mask_does_not_suppress_neighbor(self):
        self.assertTrue(mask_local.address_risk('[private address] then Flat 3A'))
        self.assertFalse(mask_local.address_risk('[private address]'))

    def test_reference_requires_separate_source_and_complete_value(self):
        d=fake()
        r=add(d,"Entry\nReference: FAKE01234567890",source='contracts_finder')
        k=d[KEYS][0]
        line=r['text'].splitlines()[1]
        value='01234567890'
        n=line.index(value)
        self.assertFalse(reconcile.reference_context(r,k,line,n,value))
        k.update(draft_id='cf-fiction',source_url='https://www.contractsfinder.service.gov.uk/Notice/fiction')
        self.assertTrue(reconcile.reference_context(r,k,line,n,value))
        self.assertFalse(reconcile.reference_context(r,k,line+' extra',n,value))
        self.assertFalse(reconcile.reference_context(r,k,line,0,value))

    def test_stop_on_verification_error_or_incomplete_report(self):
        for rep in ({'verification_error':1},{'verification_error':0},{}):
            with self.assertRaises(AuditError):
                review.compare_counts(rep)

    def test_unresolved_or_wrong_occurrence_blocks(self):
        text='Entry\nOther: 07700 900123 07700 900124'
        hit=('item',1,7,'possible_phone','hold number')
        edit={'id':'item','start':text.index('07700'),'reason':'unresolved contact number'}
        self.assertEqual(review.covered_holds([hit],[],{'item':text},[edit]),[(0,edit['start'])])
        with self.assertRaises(AuditError):
            review.covered_holds([hit],[hit],{'item':text},[edit])
        edit['start']+=13
        with self.assertRaises(AuditError):
            review.covered_holds([hit],[],{'item':text},[edit])

    def test_manifest_and_private_files(self):
        files={k:b'{}' for k in (*review.scan.FILES,'observations.jsonl','edits.jsonl',
                                  'before.jsonl','after.jsonl','resolved.jsonl','comparison.json')}
        files['manifest.json']=review.encoded({'files':{k:[len(v),review.sha(v)] for k,v in files.items()}})
        # The disposable fixture directory is inside the project, with no
        # actual review material or path supplied to the test.
        with tempfile.TemporaryDirectory(dir=pathlib.Path(__file__).parent) as tmp:
            with patch.object(review.source,'base',return_value=pathlib.Path(tmp)):
                with self.assertRaises(AuditError):
                    review.retain({**files,'unrelated':b'bad'})
                review.retain(files)
                review.retain(files,check=True)
                with self.assertRaises(AuditError):
                    review.retain({**files,MAIN:b'changed'})
                folder=next(pathlib.Path(tmp).iterdir())
                self.assertEqual(folder.stat().st_mode & 0o777,0o700)
                f=folder/MAIN
                self.assertEqual(f.stat().st_mode & 0o777,0o600)
                f.chmod(0o644)
                with self.assertRaises(AuditError):
                    review.retain(files,check=True)
                f.chmod(0o600)
                f.write_bytes(b'[]')
                with self.assertRaises(AuditError):
                    review.retain(files,check=True)


if __name__=='__main__':
    unittest.main()
