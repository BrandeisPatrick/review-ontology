"""Separate processes for the unused-notice roles. No legacy claims in either."""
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


sys.path.insert(0,str(HERE.parent/'supplement'))
from channels import domains

TYPES=frozenset(('Academy Act Agency Agreement Alliance Authority Board Building Centre College '
                 'Council Court Department Framework Fund Hospital Hub Library Network Park Programme '
                 'Project Regulations Road Scheme School Service Services Station Strategy Street '
                 'System Trust University Works').split())
MOTIFS=frozenset(('continuation','named','expansion'))


def clue(code,cue,n):
    if code=='continuation':
        return type(cue) is int and 0<=cue<n
    if code=='named':
        return type(cue) is str and cue in TYPES
    return code=='expansion' and type(cue) is str and bool(re.fullmatch('[A-Z]{2,7}',cue))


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
            require(type(c) is dict and c.keys()=={'op','refs','loc','cue'})
            refs=c['refs']
            require(type(refs) is list and all(
                type(i) is int and 0<=i<len(rows) for i in refs))
            require(len(refs)==1 and clue(c['op'],c['cue'],len(groups)))
            require(rows[refs[0]]['source'] in ('contracts_finder','find_a_tender'))
            require(type(c['loc']) is str and 0<len(c['loc'])<=1500)
            field='Title'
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
