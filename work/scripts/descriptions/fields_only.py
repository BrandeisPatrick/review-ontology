"""Strict field projection before any role code sees its own input."""
from hashlib import sha256
import json
from pathlib import Path
import select
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROLES=HERE.parent/'proposals'
sys.path[:0]=[str(ROLES),str(HERE.parent/'notices'),str(HERE.parent/'supplement')]
from isolate import authorize, require, READY, BOUND

REGISTER='contracts_register'
NAMES={REGISTER:'Trafford Council contracts register','contracts_finder':'Contracts Finder',
       'find_a_tender':'Find a Tender'}
NOTICE=('Title','Published','Subject','Procedure')
CONTRACT=('Contract','Start date','Category','Department','Agreement type')


def allowed(platform):
    require(platform in NAMES)
    return CONTRACT if platform==REGISTER else NOTICE


def projection(rows,small=False):
    view=[]
    positions=[]
    for i,row in enumerate(rows):
        if row['source'] not in NAMES or (small and not row['practice']):
            continue
        fields={k:[] for k in allowed(row['source'])}
        for line in row['text'].splitlines():
            name,sep,value=line.partition(':')
            if sep and name in fields:
                fields[name].append(value.strip())
        positions.append(i)
        view.append(dict(source=row['source'],fields=fields))
    return positions,view


def enforce(rows):
    require(type(rows) is list and len(rows)<=2717)
    for r in rows:
        require(type(r) is dict and r.keys()=={'source','fields'})
        fields=r['fields']
        require(type(fields) is dict and fields.keys()==set(allowed(r['source'])))
        for seq in fields.values():
            require(type(seq) is list and all(type(t) is str and t==t.strip() and
                    len(t.splitlines())<=1 for t in seq))


def restricted(program,digest,rows):
    require(sha256(program).hexdigest()==digest)
    authorize(program)
    enforce(rows)
    raw=json.dumps({'rows':rows},ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
    require(len(raw)<BOUND)
    with subprocess.Popen([sys.executable,'-I','-B','-S',str(ROLES/'isolate.py')],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                          close_fds=True,env={'LC_ALL':'C.UTF-8'},cwd=HERE) as proc:
        try:
            proc.stdin.write(str(len(program)).encode()+b'\n'+program)
            proc.stdin.flush()
            require(select.select([proc.stdout],[],[],12)[0] and proc.stdout.readline(64)==READY)
            data,_=proc.communicate(raw,timeout=55)
            require(proc.returncode==0 and len(data)<=BOUND)
            output=json.loads(data)
            require(type(output) is list and len(output)<=4*len(rows)+1)
            return output
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
