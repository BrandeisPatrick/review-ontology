"""Single-role inputs. No assignment, identifier or answer supplied to a reader."""
from hashlib import sha256
from pathlib import Path
import json
import re
import select
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROLES=HERE.parent/'proposals'
sys.path[:0]=[str(ROLES),str(HERE.parent/'descriptions')]
from isolate import authorize, require, READY, BOUND, SOURCES
from admission import day


def projection(rows,small):
    pos=[i for i,r in enumerate(rows) if not small or r['practice']]
    return pos,[dict(text=rows[i]['text'],source=rows[i]['source']) for i in pos]


def safe_view(data):
    require(type(data) is list and len(data)<=2717)
    for r in data:
        require(type(r) is dict and r.keys()=={'text','source'} and
                r['source'] in SOURCES and type(r['text']) is str and r['text'].strip())


def form(result,source):
    require(type(result) is dict and result.keys()=={
        'parties','also','former','basis','header','year','total','months','consistent','first'})
    for name in ('parties','also','former','basis','months'):
        require(type(result[name]) is list)
    def term(s):
        return type(s) is str and s==s.strip() and len(s.splitlines())<=1
    require(all(term(v) for v in result['parties']+result['also']))
    for v in result['former']:
        require(type(v) is list and len(v)==2 and term(v[0]) and (v[1] is None or day(v[1])))
    require(all(v is None or day(v) for v in result['basis']))
    if source!='company_register':
        require(not result['former'])
    if source in {'payment_reports','ownership','slavery_register'}:
        require(result['header'] is None)
    else:
        require(type(result['header']) is bool)
    if source not in {'contracts_finder','find_a_tender','contracts_register','company_register'}:
        require(not result['basis'])
    def month(s):
        return type(s) is str and re.fullmatch('[1-9][0-9]{3}-(?:0[1-9]|1[0-2])',s)
    year=result['year']
    require(year is None or type(year) is int and 1000<=year<=9998)
    if source!='payments':
        require(not result['also'] and not result['months'] and
                all(result[k] is None for k in ('year','total','consistent','first')))
        return
    require(result['total'] is None or type(result['total']) is int)
    require(type(result['consistent']) is bool)
    parts=result['months']
    for t in parts:
        require(type(t) is list and len(t)==2 and month(t[0]) and type(t[1]) is int)
    ok=bool(year and parts and len({m for m,_ in parts})==len(parts) and
            all(f'{year:04}-04'<=m<=f'{year+1:04}-03' for m,_ in parts)
            and sum(n for _,n in parts)==result['total'])
    require(result['consistent']==ok)
    first=min((m for m,n in parts if n>0),default=None) if ok else None
    require(result['first']==first)


def restricted(program,digest,rows):
    require(sha256(program).hexdigest()==digest)
    authorize(program)
    safe_view(rows)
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
            require(type(output) is list and len(output)==len(rows))
            for r,x in zip(rows,output,strict=True):
                form(x,r['source'])
            return output
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()


def compare(prog,rows):
    main=[]
    views={}
    for size in (False,True):
        idx,view=projection(rows,size)
        a,b=[restricted(p,sha256(p).hexdigest(),view) for p in prog]
        require(a==b)
        if not size:
            main=a
        else:
            require(a==[main[i] for i in idx])
        views['practice' if size else 'main']=len(idx)
    return main,views
