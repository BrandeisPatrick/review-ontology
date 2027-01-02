"""Project only the necessary fields, admit each reader separately."""
from hashlib import sha256
from pathlib import Path
import json
import re
import select
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROLES=HERE.parent/'proposals'
sys.path[:0]=[str(HERE.parent/'ledger_audit'),str(ROLES),str(HERE.parent/'descriptions')]
from isolate import authorize, require, READY, BOUND
from fields_only import REGISTER, NAMES


def projection(rows,small=False):
    indexes=[]
    view=[]
    for i,r in enumerate(rows):
        if r['source'] not in NAMES or small and not r['practice']:
            continue
        reg=r['source']==REGISTER
        keys={'Start date' if reg else 'Published':'dates',
              'Contract' if reg else 'Title':'titles','Description':'bodies'}
        item=dict(source=r['source'],dates=[],titles=[],bodies=[])
        for line in r['text'].splitlines():
            key,sep,x=line.partition(':')
            if sep and key in keys:
                item[keys[key]].append(x.strip())
        indexes.append(i)
        view.append(item)
    return indexes,view


def groups_ok(groups):
    require(type(groups) is list and 1<=len(groups)<=350)
    require(all(type(g) is list and g for g in groups))
    terms=[t for g in groups for t in g]
    require(len(terms)==len(set(terms))<=3500 and all(
        type(t) is str and re.fullmatch('[a-z]+(?: [a-z]+){0,4}',t) for t in terms))


def prepare(rows,groups):
    groups_ok(groups)
    require(type(rows) is list and len(rows)<=2717)
    for r in rows:
        require(type(r) is dict and r.keys()=={'source','dates','titles','bodies'} and
                r['source'] in NAMES)
        for part in ('dates','titles','bodies'):
            require(type(r[part]) is list and all(
                type(x) is str and x.strip()==x and len(x.splitlines())<=1 for x in r[part]))
    data=json.dumps(dict(rows=rows,groups=groups),ensure_ascii=False,allow_nan=False,
                    separators=(',',':')).encode()
    require(len(data)<BOUND)
    return data


def valid(results,n,ng):
    require(type(results) is list and len(results)==n)
    count=0
    for choices in results:
        require(type(choices) is list)
        count+=len(choices)
        require(count<=200000)
        last=None
        for c in choices:
            require(type(c) is list and len(c)==7)
            y,q,g,known,unknown,body,title=c
            require(all(type(x) is int for x in (y,q,known,unknown,body,title)))
            require(1000<=y<=9999 and 0<=q<=4 and 1<=known and 0<=unknown and known+unknown<=n)
            require(type(g) is list and len(g) in (1,2) and all(type(x) is int and 0<=x<ng for x in g))
            require(sorted(set(g))==g and 0<=body<=len(g) and 0<=title<=len(g)
                    and len(g)<=body+title)
            require(last is None or last<(q,g))
            last=q,g
    return count


def restricted(program,digest,rows,groups):
    require(sha256(program).hexdigest()==digest)
    authorize(program)
    raw=prepare(rows,groups)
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
            valid(output,len(rows),len(groups))
            return output
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()


def compare(programs,pins,rows,groups):
    outputs={}
    totals={}
    for small in (False,True):
        positions,mapped=projection(rows,small)
        a,b=[restricted(code,pins[name]['sha256'],mapped,groups) for code,name in
             zip(programs,('match','confirm'),strict=True)]
        require(a==b)
        key='small' if small else 'main'
        outputs[key]=dict(zip(positions,a,strict=True))
        totals[key]=dict(rows=len(mapped),options=sum(len(v) for v in a),
                         starts=sum(bool(v) for v in a),discriminating=sum(
                            any(c[3]>1 for c in v) for v in a))
    return outputs,totals
