"""S2 inspection tests use only invented records in memory."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import records as m


def example():
    sources = sorted(m.SOURCES)
    def record(index, kind):
        return dict(id=str(index), source=sources[index%8], period='synthetic',
                    set=kind, text='Supplier: Fixture '+str(index), tokens=3, cleaned=[])
    main = [record(i, 'practice' if i<1242 else 'main only') for i in range(1243)]
    upd = [record(1243,'update')]
    groups = [dict(source=k, licence='fixture', main_records=sum(r['source']==k for r in main),
                   main_tokens=3*sum(r['source']==k for r in main),
                   update_records=int(k==upd[0]['source'])) for k in sources+['emails']]
    keys = [dict(id=r['id'],company_numbers=[r['id']],suppliers_named=1,
                 linked_by_same_name=[],doubtful=[],all_linked=True) for r in main+upd]
    companies = [dict(company_number=r['id'], names={r['source']:[r['text']]},
                      records={r['source']:[r['id']]}, in_update_set=r['set']=='update')
                 for r in main+upd]
    return {'records.jsonl':main, 'update_records.jsonl':upd, 'keys/record_keys.jsonl':keys,
            'keys/companies.jsonl':companies, 'keys/near_copies.jsonl':[dict(ids=['0','1242'])],
            'sources.csv':groups, 'masks':[dict(find='DemoHidden', put='masked', why='test')]}


class Verify(unittest.TestCase):
    def setUp(self):
        self.d = example()

    def test_valid(self):
        out = m.audit(self.d)
        self.assertEqual(out['practice_crossing_groups'],1)
        self.assertEqual(out['shared_company_ids'],0)
        self.assertEqual(out['normalized_overlap'],0)
        self.assertNotIn('Fixture', str(out))

    def test_bad_duplicate_reference(self):
        self.d['keys/near_copies.jsonl'][0]['ids'].append('1243')
        with self.assertRaises(m.AuditError):
            m.audit(self.d)

    def test_reused_record_id(self):
        self.d['update_records.jsonl'][0]['id'] = '100'
        with self.assertRaises(m.AuditError):
            m.audit(self.d)

    def test_alias_crossing_sides_and_short_label(self):
        self.d['keys/companies.jsonl'][-1]['names']['fixture'] = ['Fixture 0 Limited', 'ZZ']
        self.d['keys/companies.jsonl'][0]['names']['fixture'] = ['ZZ']
        self.d['records.jsonl'][1]['text'] = 'Supplier: Fixture 1243'
        out = m.audit(self.d)
        self.assertEqual(out['main_names_to_update_aliases'], 1)
        self.assertEqual(out['short_label_overlap'], 1)
        self.assertEqual(out['normalized_overlap'], 1)

    def test_missing_key(self):
        self.d['keys/record_keys.jsonl'].pop()
        with self.assertRaises(m.AuditError):
            m.audit(self.d)

    def test_sister_source(self):
        self.d['records.jsonl'][0]['source'] = 'sister'
        with self.assertRaises(m.AuditError):
            m.audit(self.d)

    def test_corrupt_company_reference(self):
        self.d['keys/record_keys.jsonl'][0]['company_numbers'] = ['different']
        with self.assertRaises(m.AuditError):
            m.audit(self.d)

    def test_untrusted_link(self):
        self.d['keys/record_keys.jsonl'][0]['doubtful'] = [dict(number='0')]
        with self.assertRaises(m.AuditError):
            m.audit(self.d)

    def test_contact_alerts_no_values(self):
        self.d['records.jsonl'][0]['text'] = 'DemoHidden ' + 'sample' + chr(64) + 'invalid.example +44 7700 900123'
        out = m.audit(self.d)
        self.assertEqual(out['pattern_hits']['email'],1)
        self.assertEqual(out['pattern_hits']['phone'],1)
        self.assertEqual(out['mask_match_rows'],1)
        self.assertNotIn('DemoHidden',str(out))

    def test_mismatch_stops_without_other_files(self):
        requests=[]
        def wrong(name,limit):
            requests.append(name)
            return b'wrong'
        with self.assertRaises(m.AuditError):
            m.load(wrong)
        self.assertEqual(requests,['MANIFEST.csv'])

    def test_deny_out_of_scope_inputs_before_network(self):
        with patch.object(m.urllib.request, 'build_opener') as opener:
            for k in ['dataset/emails/questions.jsonl','example','dataset/../data']:
                with self.assertRaises(m.AuditError):
                    m.get(k,100)
            opener.assert_not_called()


if __name__ == '__main__':
    unittest.main()
