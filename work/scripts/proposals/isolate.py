"""Bind an offline role before accepting a restricted input. Never log its payload."""
import ast
import builtins
import calendar
import collections
import datetime
import decimal
import functools
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import re
import select
import socket
import string
import subprocess
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'preparation'))
from restricted import require, limit, require_denied

READY = b'restricted-role-v1\n'
BOUND = 96 * 1024 * 1024
PRELOAD = {m.__name__:m for m in (calendar,collections,datetime,decimal,functools,
                                    itertools,math,re,string,unicodedata)}
BUILTINS = ('abs all any bool bytes callable chr dict divmod enumerate filter float format '
            'frozenset hash hex int isinstance issubclass iter len list map max min next '
            'object ord pow range repr reversed round set slice sorted str sum tuple type zip '
            'AssertionError Exception ArithmeticError OverflowError LookupError ValueError '
            'IndexError KeyError TypeError StopIteration RuntimeError ZeroDivisionError').split()
DENIED = {'eval','exec','compile','print','open','breakpoint','input','help','vars',
          'locals','globals','super','dir','getattr','setattr','delattr','memoryview',
          'os','sys','io','subprocess','ctypes','inspect','traceback','importlib','builtins'}
SOURCES = frozenset(('contracts_register','contracts_finder','find_a_tender','company_register',
                     'payments','payment_reports','slavery_register','ownership'))
OPS = {'formed':1,'paid':1,'passage':1,'supplier_date':2,'supplier_spend':2,
       'supplier_pair':3,'supplier_total':3,'fiscal_total':2,'absent_year':1}


def authorize(script):
    """Reviewable static restrictions for known programs. OS controls handle access."""
    require(type(script) is bytes and 0 < len(script) <= 180_000)
    tree=ast.parse(script)
    names=[n.name for n in tree.body if isinstance(n,ast.FunctionDef)]
    require(names.count('process')==1)
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):
            require(all(a.name in PRELOAD for a in node.names))
        if isinstance(node,ast.ImportFrom):
            require(not node.level and node.module in PRELOAD
                    and all(a.name!='*' and not a.name.startswith('_') for a in node.names))
        if isinstance(node,ast.Name):
            require(not node.id.startswith('__') and node.id not in DENIED)
        if isinstance(node,ast.Attribute):
            regex=(node.attr=='compile' and isinstance(node.value,ast.Name) and node.value.id=='re')
            require(regex or (not node.attr.startswith('_') and node.attr not in DENIED))
        require(not isinstance(node,(ast.ClassDef,ast.AsyncFunctionDef,ast.AsyncFor,ast.AsyncWith)))
    return compile(tree,'<isolated-role>','exec',dont_inherit=True)


def allowed(name,globals=None,locals=None,fromlist=(),level=0):
    require(not level and name in PRELOAD)
    return PRELOAD[name]


def view(role, data):
    require(role in ('writer','validator') and type(data) is dict)
    require(data.keys()==({'rows'} if role=='writer' else {'rows','claims'}))
    rows=data['rows']
    require(type(rows) is list and len(rows)<=2717)
    for row in rows:
        require(type(row) is dict and row.keys()=={'source','text','practice','flags','firm'})
        require(type(row['text']) is str and bool(row['text']) and row['source'] in SOURCES)
        require(type(row['practice']) is bool and type(row['flags']) is int and 0<=row['flags']<8)
        f=row['firm']
        require((f is None and row['flags']&4) or
                (type(f) is int and 1<=f<=len(rows) and not row['flags']&4))
    if role=='validator':
        require(type(data['claims']) is list and len(data['claims'])<=65000)
        for job in data['claims']:
            require(type(job) is dict and job.keys()=={'op','refs','loc','year','span'})
            op=job['op']
            require(op in OPS)
            ids=job['refs']
            require(type(ids) is list and len(ids)==len(set(ids))==OPS[op])
            require(all(type(i) is int and 0<=i<len(rows) for i in ids))
            loc=job['loc']
            require(type(loc) is list and len(loc)==2 and loc[0] in {'firm','title','dated','fragment'}
                    and type(loc[1]) is str and len(loc[1])<=1500)
            require((loc[1]=='' if loc[0]=='firm' else
                     bool(loc[1]) and loc[1] in rows[ids[0]]['text']))
            yr=job['year']
            require((type(yr) is int and 1000<=yr<=9999) if op=='absent_year' else yr is None)
            span=job['span']
            if op=='passage':
                require(type(span) is list and len(span)==2 and all(type(i) is int for i in span))
                require(0<=span[0]<span[1]<=len(rows[ids[0]]['text']))
            else:
                require(span=='')


def child():
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__)
    require(not set(os.environ)-{'LC_ALL','LC_CTYPE'})
    # Compile only the reviewed source supplied down the pipe. No role code
    # runs before filesystem and socket denials and no inputs arrive before READY.
    length=int(sys.stdin.buffer.readline(10))
    require(0<length<=180_000)
    script=sys.stdin.buffer.read(length)
    require(len(script)==length)
    code=authorize(script)
    env={name:getattr(builtins,name) for name in BUILTINS}
    env['__import__']=allowed
    space={'__builtins__':env}
    limit()
    require_denied(lambda:os.open(str(HERE),os.O_RDONLY))
    require_denied(lambda:socket.socket(socket.AF_INET,socket.SOCK_STREAM))
    require_denied(lambda:socket.socket(socket.AF_UNIX,socket.SOCK_STREAM))
    require_denied(lambda:os.open('/proc/self/environ',os.O_RDONLY))
    exec(code,space)
    require(callable(space['process']))
    sys.stdout.buffer.write(READY)
    sys.stdout.buffer.flush()
    payload=sys.stdin.buffer.read(BOUND+1)
    require(0<len(payload)<=BOUND)
    args=json.loads(payload)
    del payload
    values=space['process'](args)
    require(type(values) is list and len(values)<=65000)
    sys.stdout.buffer.write(b'[')
    used=2
    for j,value in enumerate(values):
        raw=json.dumps(value,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
        used+=len(raw)+int(j!=0)
        require(used<=BOUND)
        if j:
            sys.stdout.buffer.write(b',')
        sys.stdout.buffer.write(raw)
    sys.stdout.buffer.write(b']')
    sys.stdout.buffer.flush()


def run(role, script, digest, data):
    require(hashlib.sha256(script).hexdigest()==digest)
    authorize(script)
    view(role,data)
    raw=json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
    require(0<len(raw)<=BOUND)
    with subprocess.Popen([sys.executable,'-I','-B','-S',str(Path(__file__).resolve())],
                  stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                  env={'LC_ALL':'C.UTF-8'},close_fds=True,cwd=HERE) as worker:
        try:
            worker.stdin.write(str(len(script)).encode()+b'\n'+script)
            worker.stdin.flush()
            require(select.select([worker.stdout],[],[],12)[0])
            require(worker.stdout.readline(64)==READY)
            output,_=worker.communicate(raw,timeout=55)
            require(worker.returncode==0 and len(output)<=BOUND)
            answer=json.loads(output)
            require(type(answer) is list and len(answer)<=65000)
            if role=='validator':
                require(len(answer)==len(data['claims']))
            return answer
        finally:
            if worker.poll() is None:
                worker.kill()
                worker.wait()


if __name__=='__main__':
    try:
        child()
    except BaseException:
        os._exit(2)
