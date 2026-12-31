"""Exercise list coverage, safe rendering and local storage with invented values only."""
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prepare_review as review


def artificial():
    def key(i, n, linked, doubtful=False):
        return dict(id=i, suppliers_named=n, company_numbers=['fixture'] if linked else [],
                    all_linked=False, doubtful=[1] if doubtful else [], source_url='', draft_id='')
    def row(i, text):
        return dict(id=i, source='payments' if i!='b' else 'contracts_finder', text=text)
    return {'records.jsonl':[row('a','Supplier: Example Limited\nLine texts seen: +44 7700 900123'),
                             row('b','Awarded to: Example Limited, FAKE ADDRESS\nAwarded to: <x> & "A", FAKE ADDRESS'),
                             row('c','Supplier: Example Limited')],
            'update_records.jsonl':[], 'keys/record_keys.jsonl':[key('a',1,False),key('b',2,True,True),key('c',1,False)]}


class Checklist(unittest.TestCase):
    def test_union_dedup_escape_and_priority(self):
        contacts,names = review.collect(artificial())
        self.assertEqual((len(contacts),len(names)),(1,2))
        self.assertEqual(names[1],('Example Limited','award prefix only, partial award, unlinked'))
        out = review.render(contacts,names)
        self.assertNotIn('<x>',out)
        self.assertNotIn('FAKE ADDRESS',out)
        self.assertIn('&lt;x&gt; &amp; &quot;A&quot;',out)
        self.assertEqual(out.count('data-id="N'),2)
        self.assertIn('data-id="P01"',out)
        self.assertIn('<mark>+44 7700 900123</mark>',out)
        self.assertNotIn('S2_VERSION',out)
        self.assertNotIn('fixture',out)
        self.assertIn("default-src 'none'",out)

    def test_award_first_same_spelling(self):
        d=artificial()
        d['records.jsonl'][1]['text']='Awarded to: Example Limited, ADDRESS'
        d['keys/record_keys.jsonl'][1].update(suppliers_named=1,doubtful=[],all_linked=True)
        d['records.jsonl'].reverse()
        _,before=review.collect(d)
        d['records.jsonl'].sort(key=lambda r:r['id']=='b',reverse=True)
        _,after=review.collect(d)
        self.assertEqual(before,after)
        self.assertIn('award prefix only',before[0][1])

    def test_ambiguous_award_stops(self):
        data=artificial()
        data['records.jsonl'][1]['text']='Awarded to: Example Limited, ADDRESS\nName: Misleading'
        with self.assertRaises(review.m.AuditError):
            review.collect(data)

    def test_individual_contacts_and_new_fingerprint(self):
        old=review.render([('test',[('a','1','z'),('a','2','z')])],[])
        new=review.render([('test',[('a','2','z'),('a','1','z')])],[])
        self.assertIn('data-id="P02"', old)
        self.assertNotEqual(old.split('<h1>')[0],new.split('<h1>')[0])

    def test_missing_name_stops(self):
        data=artificial()
        data['records.jsonl'][1]['text']='none'
        with self.assertRaises(review.m.AuditError):
            review.collect(data)

    def test_no_fallback_into_worktree_no_overwrite(self):
        with tempfile.TemporaryDirectory(dir=review.m.ROOT/'.git') as d:
            root=Path(d)
            with self.assertRaises(review.m.AuditError):
                review.save_local(root,'dummy')
            (root/'.git').mkdir()
            review.save_local(root,'dummy')
            review.save_local(root,'dummy')
            out=root/'.git/owner-review'/review.OUT
            self.assertEqual(stat.S_IMODE(out.stat().st_mode),0o600)
            with self.assertRaises(review.m.AuditError):
                review.save_local(root,'changed')
            self.assertEqual(out.read_text(),'dummy')

    def test_reject_symlink(self):
        with tempfile.TemporaryDirectory(dir=review.m.ROOT/'.git') as d:
            root=Path(d)
            (root/'.git').mkdir()
            (root/'.git/owner-review').symlink_to(root)
            with self.assertRaises(review.m.AuditError):
                review.save_local(root,'dummy')
            self.assertFalse((root/review.OUT).exists())


if __name__=='__main__':
    unittest.main()
