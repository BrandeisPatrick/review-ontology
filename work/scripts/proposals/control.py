"""Single private pre-allocation run. Output limited to counts, digests and safe status."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE),str(HERE.parent/'preparation')]
from admission import no_inline_ids, projection, precheck, references, reconcile
from isolate import require, authorize, run, OPS
from summary import conditions, summarize
from fixture import exercise
import source
import numpy
import scipy

LOCAL=ROOT/'.git'/'proof-drafting-v1'
HISTORY=LOCAL/'attempt'
BRANCH=b'draft/ontology-researcher-guide-20261228'
CODE=LOCAL/'writer'
STEPS=('started.json','drafts.json','validation.json','report.json')


def no_network(event,args):
    if event.startswith('socket.'):
        raise PermissionError('offline operation')


def at():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def git(*args):
    return subprocess.check_output(['git','-C',str(ROOT),*args],stderr=subprocess.DEVNULL)


def digest(data):
    return dict(bytes=len(data),sha256=sha256(data).hexdigest())


def encode(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,allow_nan=False,
                      separators=(',',':')).encode()+b'\n'


def durable(folder):
    fd=os.open(folder,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write(folder,name,value):
    require(name in (*STEPS,'failure.json'))
    data=encode(value)
    require(len(data)<=134_217_728)
    source.local.directory(folder)
    with (folder/name).open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    durable(folder)
    require(source.local.read_local(folder/name,len(data))==data)
    return digest(data)


def platform():
    require(sys.flags.isolated and sys.dont_write_bytecode and __debug__)
    require(not set(os.environ)-{'PATH','LC_ALL','LC_CTYPE','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'})
    require(sys.version_info[:3]==(3,12,14) and numpy.__version__=='2.3.5'
            and scipy.__version__=='1.17.0')
    require(git('branch','--show-current').strip()==BRANCH)
    for p in (ROOT/'.git',LOCAL,CODE):
        source.local.directory(p)
    return dict(python=sys.version.split()[0],numpy=numpy.__version__,scipy=scipy.__version__)


def get_code():
    spec=json.loads((HERE/'roles.json').read_bytes())
    author=source.local.read_local(CODE/'author.py',180000)
    tests=source.local.read_local(CODE/'test_author.py',180000)
    validator=(HERE/'validator.py').read_bytes()
    require(spec=={n:digest(b) for n,b in [('writer',author),('writer_tests',tests),
                                            ('validator',validator)]})
    for b in (author,validator):
        authorize(b)
    return spec,author,validator


def identity(pin):
    require(len(pin)==40 and all(c in '0123456789abcdef' for c in pin))
    require(not git('status','--porcelain') and git('rev-parse','HEAD').decode().strip()==pin)
    require(git('branch','--show-current').strip()==BRANCH)
    subprocess.run([sys.executable,'-I','-B',str(ROOT/'work/checks/locked_pages.py')],
                   cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
    modules={HERE:'admission confirm fit fixture isolate summary',
             HERE.parent/'preparation':'positions restricted source',
             HERE.parent/'inspection':('local_source records prepare_review independent_privacy '
               'mask_local reconcile report_pair screen_text review_local seal_local')}
    paths={ROOT/n for n in ('AGENTS.md','HANDOFF.md','plan/GOAL.md','plan/PLAN.md','plan/scoring.md',
            'plan/proof-checks.md','plan/local-drafts.md','work/checks/locked_pages.py',
            'work/checks/locks.json','checkpoints/02-questions-and-scoring.md',
            'checkpoints/02-local-privacy.md')}
    for folder,names in modules.items():
        for n in names.split():
            p=folder/(n+'.py')
            require(Path(sys.modules[n].__file__).resolve()==p)
            paths.add(p)
    paths.update(HERE.glob('*.py'))
    paths.update(HERE/n for n in ('roles.json','interface.md','README.md'))
    pinned={}
    for p in sorted(paths):
        name=p.relative_to(ROOT).as_posix()
        b=git('show',pin+':'+name)
        require(p.resolve()==p and p.read_bytes()==b)
        pinned[name]=digest(b)['sha256']
    require(pinned['plan/GOAL.md']==source.seal_local.GOAL)
    require(pinned['plan/scoring.md']=='9b6cb13b1a8c6f4c8f12950267195d1fe30c67eac2a7c3a1ef21b6c31e3cd34e')
    return pinned


def dry(author,validator):
    result=exercise(author,validator,12)
    require(set(result['details']['accepted_by_op'])==set(OPS))
    require(result['details']['sizes_differ']==0 and result['details']['small_checked']>0)
    return result['details']['drafts']


def sealed_index():
    """Read-only recovery. Never load JSON values from the private proposal files."""
    source.local.directory(HISTORY)
    require({p.name for p in HISTORY.iterdir()}==set(STEPS))
    files={n:digest(source.local.read_local(HISTORY/n,134_217_728)) for n in STEPS}
    report=json.loads(source.local.read_local(HISTORY/'report.json',65536))
    require(report['receipts']=={n:files[n] for n in STEPS[:-1]})
    start=json.loads(source.local.read_local(HISTORY/'started.json',65536))
    require(start['roles']==get_code()[0])
    for path,value in start['files'].items():
        require(sha256(git('show',start['commit']+':'+path)).hexdigest()==value)
    return dict(index=files,pinned=len(start['files']),commit=start['commit'])


def propose(pin):
    require(not HISTORY.exists() and not HISTORY.is_symlink())
    settings=platform()
    files=identity(pin)
    roles,author,validator=get_code()
    trial=dry(author,validator)
    # No seal or rows have been opened for drafting before this exclusive claim.
    HISTORY.mkdir(mode=0o700)
    durable(LOCAL)
    start=time.monotonic_ns()
    receipts={}
    phase='start'
    try:
        receipts['started.json']=write(HISTORY,'started.json',dict(commit=pin,utc=at(),files=files,
                 roles=roles,platform=settings,synthetic_drafts=trial))
        phase='projection'
        private,keys,near,modified=source.load()
        no_inline_ids(private,keys)
        rows=projection(private,keys,near,modified)
        scope=conditions(rows)
        require(scope['records']==2717 and scope['practice']==1242)
        require(scope['near']==96 and scope['edited']==9)
        src=digest(encode(rows))
        seal=digest(source.local.read_local(source.local.base()/source.seal_local.NAME,8192))
        phase='writing'
        drafts=run('writer',author,roles['writer']['sha256'],dict(rows=rows))
        receipts['drafts.json']=write(HISTORY,'drafts.json',dict(
            source=src,seal=seal,keys=digest(encode(keys)),version=1,ordered_proposals=drafts))
        phase='admission'
        pre=precheck(rows,drafts)
        phase='validation'
        stripped=dict(rows=rows,claims=pre[2])
        results=run('validator',validator,roles['validator']['sha256'],stripped)
        phase='reconciliation'
        eligible,history,details=reconcile(rows,drafts,pre,results,references(rows,keys))
        receipts['validation.json']=write(HISTORY,'validation.json',dict(
            input=digest(encode(stripped)),source=src,proposal=receipts['drafts.json'],
            version=1,ordered_decisions=history))
        phase='joint_checks'
        capacity=summarize(rows,eligible)
        phase='integrity'
        require(identity(pin)==files and get_code()[0]==roles)
        source.seal_local.verify()
        require(digest(encode(rows))==src)
        report=dict(sources=scope,counts=details,opportunities=capacity,utc=at(),
                    elapsed_ns=time.monotonic_ns()-start,receipts=receipts)
        index=write(HISTORY,'report.json',report)
        require(sealed_index()['index']['report.json']==index)
    except BaseException as e:
        write(HISTORY,'failure.json',dict(utc=at(),stage=phase,kind=type(e).__name__,
                                          completed=receipts))
        raise
    # These dictionaries contain fixed keys and aggregate counts only.
    print(json.dumps(dict(report=report,index=index),sort_keys=True))


if __name__=='__main__':
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    sys.addaudithook(no_network)
    try:
        if sys.argv[1:]==['--synthetic']:
            platform()
            print('Invented inputs only',dry(*get_code()[1:]))
        elif sys.argv[1:]==['--index']:
            platform()
            print(json.dumps(sealed_index(),sort_keys=True))
        else:
            require(len(sys.argv)==3 and sys.argv[1]=='--once')
            propose(sys.argv[2])
    except BaseException as e:
        import traceback
        lines=[t.lineno for t in traceback.extract_tb(e.__traceback__)][-4:]
        print('HOLD',type(e).__name__,lines,'reserved',HISTORY.exists())
        sys.exit(1)
