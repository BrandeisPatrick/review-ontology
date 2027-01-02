"""Separate processes for the two supplementary roles. No legacy claims in either."""
from hashlib import sha256
from pathlib import Path
import json
import re
import select
import subprocess
import sys

HERE=Path(__file__).resolve().parent
EARLIER=HERE.parent/'proposals'
sys.path.insert(0,str(EARLIER))
from isolate import authorize, require, view, READY, BOUND


def domains(labels,groups):
    require(type(groups) is list and 1<=len(groups)<=80 and
            type(labels) is list and len(set(labels))==len(labels)==len(groups))
    seen=set()
    for label,group in zip(labels,groups,strict=True):
        require(type(label) is str and 1<=len(label)<=52 and
                re.fullmatch(r'[a-z]+(?: [a-z]+)*',label))
        require(type(group) is list and 1<=len(group)<=45)
        for phrase in group:
            require(type(phrase) is str and 1<=len(phrase)<=64 and
                    re.fullmatch(r'[a-z0-9]+(?: [a-z0-9]+){0,5}',phrase))
            require(phrase not in seen and ' '+phrase+' ' not in ' '+label+' ')
            seen.add(phrase)
    return len(seen)


def route(name,rows,labels,groups,claims=None):
    require(name in ('writer','validator'))
    view('writer',{'rows':rows})
    domains(labels,groups)
    data=dict(rows=rows,groups=groups)
    if name=='writer':
        require(claims is None)
        data['labels']=labels
    else:
        require(type(claims) is list and len(claims)<=10000)
        for c in claims:
            require(type(c) is dict and c.keys()=={'op','refs','loc','group'})
            refs=c['refs']
            require(type(refs) is list and all(
                type(i) is int and 0<=i<len(rows) for i in refs))
            require(c['op'] in ('term','age'))
            if c['op']=='term':
                require(len(refs)==1 and type(c['group']) is int and 0<=c['group']<len(groups))
            else:
                require(len(set(refs))==len(refs)==2 and c['group'] is None)
            require(type(c['loc']) is str and 0<len(c['loc'])<=1500)
            field='Name' if c['op']=='age' else 'Title'
            fields=[s.partition(':')[2].strip() for s in rows[refs[0]]['text'].splitlines()
                    if s.startswith(field+':')]
            require(fields==[c['loc']])
        data['claims']=claims
    return data


def restricted(name,program,digest,rows,labels,groups,claims=None):
    require(sha256(program).hexdigest()==digest)
    authorize(program)
    payload=route(name,rows,labels,groups,claims)
    raw=json.dumps(payload,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
    require(len(raw)<BOUND)
    with subprocess.Popen([sys.executable,'-I','-B','-S',str(EARLIER/'isolate.py')],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                          close_fds=True,env={'LC_ALL':'C.UTF-8'},cwd=HERE) as proc:
        try:
            proc.stdin.write(str(len(program)).encode()+b'\n'+program)
            proc.stdin.flush()
            require(select.select([proc.stdout],[],[],12)[0] and proc.stdout.readline(64)==READY)
            data,_=proc.communicate(raw,timeout=55)
            require(proc.returncode==0 and len(data)<=BOUND)
            output=json.loads(data)
            require(type(output) is list and len(output)<=10000)
            require(name=='writer' or len(output)==len(claims))
            return output
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
