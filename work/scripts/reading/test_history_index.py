"""Read only the public byte/digest tables. Replace subprocesses with fakes."""
from pathlib import Path
from unittest.mock import patch
import copy
import io
import json
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
import history_index as history


class PublicAudit(unittest.TestCase):
    def setUp(self):
        self.public=(history.ROOT/'work/DATA.md').read_text()
        self.values=history.public(self.public)

    def test_public_tables(self):
        self.assertEqual(len(self.values),7)
        self.assertEqual(sum(len(d['index']) for d in self.values),28)
        self.assertEqual(self.values[-1]['pinned'],107)

    def test_no_attempt_command_can_be_assembled(self):
        sent=[]
        def fake(argv):
            sent.append(argv)
            return json.dumps(self.values[len(sent)-1]).encode()
        with patch.object(history,'run',side_effect=fake):
            history.compare(self.values)
        self.assertEqual(len(sent),7)
        for cmd in sent:
            self.assertEqual(cmd[-1],'--index')
            self.assertEqual(cmd[1:3],['-I','-B'])
            self.assertEqual(len(cmd),5)
            self.assertNotIn('--once',cmd)

    def test_stop_on_first_mismatch(self):
        for k,v in [('pinned',41),('index',{}),('commit','f'*40)]:
            with patch.object(history,'run',return_value=json.dumps(self.values[0]|{k:v})) as run:
                with self.assertRaises(ValueError):
                    history.compare(self.values)
                run.assert_called_once()

    def test_bad_public_revision_does_not_qualify(self):
        value=copy.deepcopy(self.values[2])
        sha=value['index']['drafts.json']['sha256']
        for target in (self.public.replace(sha,'0'*64),
                       self.public.replace(value['commit'],'1'*40),
                       self.public+self.public):
            with self.assertRaises(ValueError):
                history.public(target)

    def test_malformed_modes_make_no_call(self):
        with patch.object(history,'run') as run:
            for args in [[],['--once'],['--local'],['--local','bad'],['--local','f'*40,'extra']]:
                with self.assertRaises(ValueError):
                    history.main(args)
            run.assert_not_called()

    def test_public_only_mode_is_default_safe_path(self):
        with patch.object(history,'run') as run, patch.object(sys,'stdout',io.StringIO()) as out:
            history.main(['--public'])
            self.assertIn('Public inventory only',out.getvalue())
            run.assert_not_called()


if __name__=='__main__':
    unittest.main()
