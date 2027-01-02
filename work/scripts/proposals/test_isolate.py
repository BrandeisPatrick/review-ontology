"""No real data. Negative controls for the admission checks and separate views."""
from hashlib import sha256
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
from isolate import run, view, authorize

ZERO=b'def process(payload):\n    return []\n'
MATH=b'import math\ndef process(payload):\n    return [math.isqrt(len(payload["rows"]))]\n'
BASE={'source':'payments','text':'1','practice':True,'firm':1,'flags':0}


def safe(role, code, payload):
    return run(role,code,sha256(code).hexdigest(),payload)


class AccessTests(unittest.TestCase):
    def test_not_released_until_worker_is_ready(self):
        self.assertEqual(safe('writer',MATH,{'rows':[BASE]}),[1])
        self.assertEqual(safe('validator',ZERO,{'rows':[BASE],'claims':[]}),[])

    def test_required_denials_prior_to_child(self):
        with patch('isolate.subprocess.Popen',side_effect=AssertionError):
            for extra in ('path','token','split','id','answer','company_numbers','requests'):
                with self.assertRaises(ValueError):
                    safe('writer',ZERO,{'rows':[dict(BASE,**{extra:0})]})
            with self.assertRaises(ValueError):
                safe('writer',ZERO,{'rows':[],'claims':[]})
            with self.assertRaises(ValueError):
                run('validator',ZERO,'0'*64,{'rows':[],'claims':[]})
            with self.assertRaises(ValueError):
                safe('validator',ZERO,{'rows':[]})

    def test_unrecognized_views(self):
        for row in (dict(BASE,firm=0),dict(BASE,firm=2),dict(BASE,firm=True),
                    dict(BASE,practice=1),dict(BASE,flags=4),dict(BASE,flags=8),
                    dict(BASE,source='other')):
            with self.assertRaises(ValueError):
                view('writer',{'rows':[row]})

    def test_validator_can_never_receive_answers_or_prompts(self):
        c=dict(op='passage',refs=[0],loc=['title','1'],year=None,span=[0,1])
        view('validator',dict(rows=[BASE],claims=[c]))
        for extra in (dict(span='1'),dict(answer='1'),dict(requests=[]),dict(loc=['title','2']),
                      dict(span=[-1,1]),dict(year=1),dict(refs=[2])):
            with self.assertRaises(ValueError):
                view('validator',dict(rows=[BASE],claims=[dict(c,**extra)]))

    def test_dynamic_access_prohibited(self):
        for line in ('import os','import io','import sys','from datetime import __doc__',
                     'f=open(0)','exec("")','f=locals()','f=(1).__class__','print(1)'):
            with self.assertRaises(ValueError):
                authorize(line.encode()+b'\n'+ZERO)

    def test_no_success_with_invalid_exit_or_short_output(self):
        bad=b'def process(payload):\n    raise ValueError\n'
        with self.assertRaises(ValueError):
            safe('writer',bad,{'rows':[]})
        c=dict(op='formed',refs=[0],loc=['firm',''],year=None,span='')
        with self.assertRaises(ValueError):
            safe('validator',ZERO,dict(rows=[BASE],claims=[c]))


if __name__=='__main__':
    unittest.main()
