"""Compare the seven finished draft histories with the public inventory.

Only --index is ever passed to the existing controllers. No study execution,
private file reading by this wrapper, or receipt or command text in errors.
"""
from hashlib import sha256
from pathlib import Path
import json
import os
import re
import resource
import subprocess
import sys


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
DRAFT='draft/ontology-researcher-guide-20261228'
ENTRIES=(
    ('drafting','proposals/control.py','a4bf3c5adc8f95f6e7302bd815f180407c9acd9e',40),
    ('supplement','supplement/dispatch.py','89309e99c6b52f47ece7261ac02f50f836c18c38',45),
    ('notices','notices/execute_notices.py','760b8801d662edd7cd8892e79905c921e062a661',57),
    ('descriptions','descriptions/describe_once.py','8f321c276eb1e0566264f582b859b9e2601700a4',67),
    ('ledger','ledger_audit/ledger_once.py','a7764c6dd2b21118324d64e5c1c633d2c57af311',78),
    ('service','service_scope/service_once.py','15fbdf4898bf8ac1a118ceb48b76e479f3f451e7',92),
    ('dates','register_dates/dates_once.py','37c9138de9e5b6f01f45f9caa6569559beb16b6a',107),
)
EXPECTED='b8a59c31beca53c26e0c89833e3ef0c7f3145a908b97bb281bfdf2e14d5540d5'
NAMES=('started.json','drafts.json','validation.json','report.json')
ENV={'PATH':'/usr/bin:/bin','LC_ALL':'C.UTF-8','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'}


def require(value):
    if not value:
        raise ValueError('History check failed')


def public(text):
    lines=text.splitlines()
    results=[]
    for folder,_,pin,links in ENTRIES:
        title='| Under `.git/proof-'+folder+'-v1/attempt/` | Bytes | SHA-256 |'
        require(lines.count(title)==1)
        pos=lines.index(title)
        require(pin in lines[pos-2] and lines[pos-2].startswith('**Completed once'))
        require(lines[pos+1]=='|---|---:|---|')
        values={}
        for j,name in enumerate(NAMES,pos+2):
            cols=lines[j].split(' | ')
            require(len(cols)==3 and cols[0]=='| '+name and re.fullmatch('[1-9][0-9]*',cols[1]))
            require(re.fullmatch('[0-9a-f]{64} [|]',cols[2]))
            values[name]=dict(bytes=int(cols[1]),sha256=cols[2][:64])
        require(pos+6>=len(lines) or not lines[pos+6].startswith('|'))
        results.append(dict(index=values,commit=pin,pinned=links))
    payload=json.dumps(results,sort_keys=True,separators=(',',':')).encode()
    require(sha256(payload).hexdigest()==EXPECTED)
    return results


def run(args):
    completed=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL,cwd=ROOT,env=ENV,timeout=60,check=True)
    return completed.stdout


def clean(pin):
    require(re.fullmatch(r'[0-9a-f]{40}',pin))
    require(run(['git','rev-parse','HEAD']).decode().strip()==pin)
    require(run(['git','branch','--show-current']).decode().strip()==DRAFT)
    require(not run(['git','--no-optional-locks','status','--porcelain','--untracked-files=all']))
    # Every existing controller and local dependency must be at its reviewed
    # revision. Keep the new bookkeeping folder separate from earlier modules.
    for folder in ('inspection','preparation','proposals','supplement','notices',
                   'descriptions','ledger_audit','service_scope','register_dates'):
        base='work/scripts/'+folder
        require(run(['git','rev-parse',pin+':'+base])==
                run(['git','rev-parse',ENTRIES[-1][2]+':'+base]))
        files={ROOT/p for p in run(['git','ls-tree','-r','--name-only',pin,'--',base])
               .decode().splitlines() if p.endswith('.py')}
        require(files and not (ROOT/base).is_symlink())
        require(files==set((ROOT/base).rglob('*.py')))
        for path in files:
            require(path.resolve()==path and
                    path.read_bytes()==run(['git','show',pin+':'+path.relative_to(ROOT).as_posix()]))


def compare(items):
    for (_,name,_,_),expected in zip(ENTRIES,items,strict=True):
        command=[sys.executable,'-I','-B',str(HERE.parent/name),'--index']
        actual=json.loads(run(command))
        require(json.dumps(actual,sort_keys=True)==json.dumps(expected,sort_keys=True))


def main(argv):
    require(sys.flags.isolated and sys.dont_write_bytecode and __debug__)
    items=public((ROOT/'work/DATA.md').read_text())
    if argv==['--public']:
        print('Public inventory only. Seven groups, 28 file bindings.')
        return
    require(len(argv)==2 and argv[0]=='--local')
    pin=argv[1]
    clean(pin)
    compare(items)
    clean(pin)
    print('Seven protected indices agree with all 28 archived file bindings.')


if __name__=='__main__':
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    try:
        main(sys.argv[1:])
    except BaseException:
        print('HOLD. Inventory, local bindings or execution preconditions unverified.')
        sys.exit(1)
