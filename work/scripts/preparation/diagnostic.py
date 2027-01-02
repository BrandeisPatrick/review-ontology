"""One narrow pre-allocation diagnostic. No study questions, transfers or model access."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0,str(HERE))
from positions import QUOTAS, MIX, structure, require
from opportunities import MODES, project, profiles
from packing import solve
from restricted import compare

STORE = ROOT/'.git'/'visible-20270102'
DESIGN = 'plan/visible-evidence.md'


def count(rows, keys, facts, near, edited):
    from witness import verify
    entries, exclusions = project(rows, keys, facts, near, edited)
    reports = {}
    for mode in MODES:
        packages, counts = profiles(entries, mode)
        nkept, capacity, floor, assignment = solve(packages)
        structure_rows = [{f:r[f] for f in ('id','set','source')} for r in rows]
        require(verify(structure_rows,keys,facts,near,edited,mode,assignment,floor)==nkept)
        require(nkept<=sum(QUOTAS.values()) and all(type(v) is int for v in counts.values()))
        reports[mode] = dict(
            supplier_pools={s:{k:counts[s,k] for k in MIX[s]} for s in MIX},
            maximum_linked_firms=capacity, joint_minimum=floor, filled=nkept,
            quota_gap=sum(QUOTAS.values())-nkept, full_structural_fit=nkept==260 and floor==50)
        del packages, assignment
    for lo,hi in zip(MODES,MODES[1:]):
        a,b = reports[lo],reports[hi]
        require(a['maximum_linked_firms']>=b['maximum_linked_firms'])
        require(all(a['supplier_pools'][s][k]>=b['supplier_pools'][s][k] for s,k in QUOTAS))
        if a['joint_minimum']==b['joint_minimum']:
            require(a['filled']>=b['filled'])
    return dict(positions=structure(),records_checked=len(entries), row_signals=exclusions,
                screens=reports)


def git(*args):
    return subprocess.check_output(['git','-C',str(ROOT),*args],stderr=subprocess.DEVNULL)


def when():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def seal(name, data):
    payload = (json.dumps(data,sort_keys=True,allow_nan=False)+'\n').encode()
    with (STORE/name).open('xb') as out:
        out.write(payload)
        out.flush()
        os.fsync(out.fileno())
    return dict(bytes=len(payload),sha256=sha256(payload).hexdigest())


def resolve_imports():
    expected = {HERE: 'positions opportunities packing restricted source witness',
                HERE.parent/'scoring': 'conditions',
                HERE.parent/'inspection': ('records prepare_review local_source independent_privacy '
                    'mask_local reconcile report_pair screen_text review_local seal_local')}
    paths = {}
    for folder, names in expected.items():
        for name in names.split():
            path = folder/(name+'.py')
            require(Path(sys.modules[name].__file__).resolve()==path and path.resolve()==path)
            paths[name] = path
    return paths


def reserve(pin, pinned, scipy_version, numpy_version):
    STORE.mkdir(mode=0o700)
    start = time.monotonic_ns()
    bound = seal('started.json',dict(commit=pin,utc=when(),files=pinned,
                 python=sys.version.split()[0],scipy=scipy_version,numpy=numpy_version))
    return start,bound


def main(pin):
    import witness
    import scipy
    import numpy
    import source
    sys.path.insert(0,str(HERE.parent/'scoring'))
    import conditions
    require(sys.flags.isolated and sys.dont_write_bytecode and __debug__ and
            sys.version_info[:3]==(3,12,14) and scipy.__version__=='1.17.0' and
            numpy.__version__=='2.3.5')
    require(set(os.environ)<={'PATH','LC_ALL','LC_CTYPE','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'})
    require(conditions.MIX==MIX)
    require(git('branch','--show-current').strip()==b'draft/ontology-researcher-guide-20261228')
    require(not git('status','--porcelain') and git('rev-parse','HEAD').decode().strip()==pin)
    require(len(pin)==40 and all(x in '0123456789abcdef' for x in pin))
    subprocess.run([sys.executable,'-I','-B',str(ROOT/'work/checks/locked_pages.py')],cwd=ROOT,
                   stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
    # Bind the controlling documents and every executed project module.
    paths = [ROOT/n for n in (DESIGN,'plan/GOAL.md','plan/scoring.md','plan/PLAN.md',
             'checkpoints/02-questions-and-scoring.md','plan/proof-checks.md',
             'work/checks/locked_pages.py','checkpoints/02-local-privacy.md')]
    paths += list(HERE.glob('*.py')) + [HERE/'README.md'] + list(resolve_imports().values())
    pinned = {}
    for path in sorted(set(paths)):
        name = path.relative_to(ROOT).as_posix()
        data = git('show',pin+':'+name)
        require(path.resolve()==path and path.read_bytes()==data)
        pinned[name]=sha256(data).hexdigest()
    require(pinned['plan/GOAL.md']==source.seal_local.GOAL)
    require(pinned['plan/scoring.md']=='9b6cb13b1a8c6f4c8f12950267195d1fe30c67eac2a7c3a1ef21b6c31e3cd34e')
    source.local.directory(ROOT/'.git')
    require(not STORE.exists() and not STORE.is_symlink())
    structure()
    # Exercise both subprocess denials and the reader interface before loading rows.
    require(compare([])==[])
    start,bound = reserve(pin,pinned,scipy.__version__,numpy.__version__)
    try:
        source.local.directory(STORE)
        rows,keys,near,modified = source.load()
        fields = compare([{'source':r['source'],'text':r['text']} for r in rows])
        facts = count(rows, keys, fields, near, modified)
        source.seal_local.verify()
        require(not git('status','--porcelain') and git('rev-parse','HEAD').decode().strip()==pin)
        report = dict(summary=facts, start=bound, utc=when(),elapsed_ns=time.monotonic_ns()-start)
        index = seal('aggregate.json',report)
    except BaseException as error:
        seal('failure.json',dict(start=bound,utc=when(),kind=type(error).__name__))
        raise
    print(json.dumps(dict(report=report,index=index),sort_keys=True))


if __name__=='__main__':
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    try:
        require(len(sys.argv)==3 and sys.argv[1]=='--once')
        main(sys.argv[2])
    except BaseException as error:
        import traceback
        frames=[item.lineno for item in traceback.extract_tb(error.__traceback__)][-4:]
        print('STOP',type(error).__name__,frames,'started',(STORE/'started.json').is_file())
        sys.exit(1)
