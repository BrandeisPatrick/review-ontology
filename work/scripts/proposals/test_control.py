"""No access to real attempts. Test one-use safeguards and synthetic support."""
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import control
from admission import limited
from fit import optimize
from summary import summarize


class ControlTests(unittest.TestCase):
    def test_start_marker_blocks_all_preparation(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(control,'HISTORY',Path(folder)):
            with patch.object(control,'platform',side_effect=AssertionError):
                with self.assertRaises(ValueError):
                    control.propose('0'*40)

    def test_private_write_is_immutable(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)
            # Test direct invocation even outside a protected parent shell.
            old=control.os.umask(0o077)
            try:
                digest=control.write(path,'started.json',dict(ordinal=1))
                with self.assertRaises(FileExistsError):
                    control.write(path,'started.json',dict(ordinal=2))
                self.assertEqual(control.digest((path/'started.json').read_bytes()),digest)
                self.assertEqual((path/'started.json').stat().st_mode&0o777,0o600)
            finally:
                control.os.umask(old)

    def test_missing_receipts_block_read_only_index(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(control,'HISTORY',Path(folder)):
            with self.assertRaises(ValueError):
                control.sealed_index()

    def test_offline_guard(self):
        with self.assertRaises(PermissionError):
            control.no_network('socket.connect',())
        control.no_network('sys.version',())

    def test_size_cut(self):
        tiny=dict(requests=['x','y','z'],span='',answer=0,loc=['firm',''])
        self.assertTrue(limited([tiny]*64000))
        self.assertFalse(limited([tiny]*63999))
        self.assertTrue(limited([dict(tiny,requests=['ø'*1400]*3)]*2000))

    def test_candidate_rows_vs_profiles_with_floor(self):
        rows=[]
        c=[]
        def put(source,j):
            rows.append(dict(firm=j+1,source=source,flags=0,practice=True,
                             text='Name: P\nAwarded to: P\nSupplier: P'))
            return len(rows)-1
        for j in range(75):
            a=put('contracts_finder',j)
            b=put('company_register',j)
            d=put('payments',j)
            for op,refs in [('formed',[b]),('supplier_date',[a,b]),
                            ('supplier_pair',[a,b,d]),('passage',[a])]:
                c.append(dict(op=op,refs=refs,small=True,loc=['firm','']))
        report=summarize(rows,c)
        self.assertEqual(report['required_floor'],50)
        self.assertEqual(report['isolated_linked_firms'],75)
        self.assertEqual(report['shared_component_pairs'],75)
        self.assertFalse(report['full_screen_fit'])


if __name__=='__main__':
    unittest.main()
