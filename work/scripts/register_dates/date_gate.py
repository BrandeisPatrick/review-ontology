"""Only register edition and the four date fields, never claims or reference keys."""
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
sys.path.insert(0,str(HERE.parent/'service_scope'))
from fields_only import REGISTER
from admission import day

LABELS=('Start date','First end date','Current end date','Last possible end date')
EDITIONS={'2025-26-Q4','2026-27-Q2'}


DATE_SHAPE=re.compile(r'(?:[0-9]{4}-[0-9]{2}-[0-9]{2}|[0-9]{1,2}/[0-9]{1,2}/[0-9]{4})')


def date_label(line):
    key,colon,value=line.partition(':')
    require(colon and key in LABELS)
    t=value.strip()
    return key+': '+(t if DATE_SHAPE.fullmatch(t) else '?')


def projection(rows,small):
    positions=[]
    payload=[]
    for i,r in enumerate(rows):
        if r['source']!=REGISTER or small and not r['practice']:
            continue
        lines=r['text'].splitlines()
        require(lines)
        positions.append(i)
        payload.append(lines[:1]+[date_label(x) for x in lines[1:]
                                  if x.startswith(tuple(v+':' for v in LABELS))])
    return positions,payload


def prepare(rows):
    require(type(rows) is list and len(rows)<=2717)
    for item in rows:
        require(type(item) is list and item and type(item[0]) is str and
                item[0] in {'Contracts register entry, Trafford Council, '+key for key in EDITIONS})
        require(all(type(x) is str and len(x.splitlines())==1 and
                    x==date_label(x) for x in item[1:]))
    data=json.dumps(dict(rows=rows),ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
    require(len(data)<BOUND)
    return data


def independent(raw):
    # Calendar arithmetic without the role parsers' shared calendar library.
    text=raw.partition(':')[2].strip()
    if not text.isascii():
        return None
    if '/' in text:
        values=text.split('/')[::-1]
        sizes=(range(4,5),range(1,3),range(1,3))
    else:
        values=text.split('-')
        sizes=(range(4,5),range(2,3),range(2,3))
    if len(values)!=3 or any(len(v) not in n or not v.isdigit()
                             for v,n in zip(values,sizes,strict=True)):
        return None
    y,m,d=map(int,values)
    leap=y%4==0 and (y%100!=0 or y%400==0)
    lengths=[31,28+leap,31,30,31,30,31,31,30,31,30,31]
    if y<1000 or not 1<=m<=12 or not 1<=d<=lengths[m-1]:
        return None
    return f'{y:04}-{m:02}-{d:02}'


def valid(result,rows):
    require(type(result) is list and len(result)==len(rows))
    for info,lines in zip(result,rows,strict=True):
        require(type(info) is dict and info.keys()=={'edition','dates','eligible'})
        edition=info['edition']
        require(edition in EDITIONS and lines[0].strip()=='Contracts register entry, Trafford Council, '+edition)
        lists=info['dates']
        require(type(lists) is list and len(lists)==4)
        for kind,xs in zip(LABELS,lists,strict=True):
            require(type(xs) is list and xs==[independent(x) for x in lines if x.startswith(kind+':')])
            require(all(x is None or day(x) and int(x[:4])>=1000 for x in xs))
        known=[z for xs in lists for z in xs if z is not None]
        ok=bool(lists[0] and all(len(xs)<=1 and None not in xs for xs in lists)
                and known==sorted(known))
        require(type(info['eligible']) is bool and info['eligible']==ok)


def restricted(program,digest,rows):
    require(sha256(program).hexdigest()==digest)
    authorize(program)
    raw=prepare(rows)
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
            valid(output,rows)
            return output
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()


def compare(programs,pins,rows):
    views={}
    counts={}
    for small in (False,True):
        idx,view=projection(rows,small)
        a,b=[restricted(code,pins[key]['sha256'],view)
             for code,key in zip(programs,('primary','check'),strict=True)]
        require(a==b)
        # Independently check that replacing non-date text preserved every
        # invalid occurrence. Full source lines never leave the controller.
        valid(a,[rows[j]['text'].splitlines() for j in idx])
        name='practice' if small else 'main'
        views[name]=dict(zip(idx,a,strict=True))
        counts[name]=dict(records=len(view),ordered=sum(r['eligible'] for r in a),
                          repeated=sum(any(len(xs)>1 for xs in r['dates']) for r in a),
                          malformed=sum(any(None in xs for xs in r['dates']) for r in a))
    require(all(views['main'][j]==data for j,data in views['practice'].items()))
    require(all(rows[i]['practice'] is (r['edition']=='2026-27-Q2')
                for i,r in views['main'].items()))
    return views['main'],counts
