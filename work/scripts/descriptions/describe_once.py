"""Single offline header and balance check. Prior ledgers are immutable."""
import sys
from pathlib import Path
import json
import os
import resource
import subprocess
import time
from hashlib import sha256

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
from fields_only import require, restricted, authorize, projection as headers
from prior_inputs import load_pools, MARKS, checked
from balance import evaluate
from wording import candidates, combine, resolutions
from header_fixtures import synthetic
import dispatch
from admission import projection, no_inline_ids
import control as base
from control import (at, digest, encode, durable, git, write, source, no_network,
                     BRANCH, STEPS)

HOME=ROOT/'.git'/'proof-descriptions-v1'
HISTORY=HOME/'attempt'
CODE=HOME/'author'


def inputs():
    for folder in (HOME,CODE):
        source.local.directory(folder)
    a=source.local.read_local(CODE/'write_headers.py',180000)
    b=(HERE/'resolve_headers.py').read_bytes()
    test=source.local.read_local(CODE/'test_headers.py',180000)
    parents,_,_,labels,groups=dispatch.inputs()
    spec=dict(writer=digest(a),validator=digest(b),examples=digest(test),groups=parents['groups'])
    require(spec==json.loads((HERE/'versions.json').read_bytes()))
    authorize(a)
    authorize(b)
    return spec,a,b,labels,groups


def clean(pin):
    require(len(pin)==40 and all(c in '0123456789abcdef' for c in pin))
    require(not git('status','--porcelain') and git('rev-parse','HEAD').decode().strip()==pin)
    require(git('branch','--show-current').strip()==BRANCH)
    subprocess.run([sys.executable,'-I','-B',str(ROOT/'work/checks/locked_pages.py')],
                   cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
    modules={HERE:'fields_only prior_inputs balance check_balance wording header_fixtures',
             HERE.parent/'notices':'notice_view resources frontier check_frontier notice_fixtures execute_notices',
             HERE.parent/'supplement':'channels pool fixtures dispatch',
             HERE.parent/'proposals':'admission confirm fit fixture control isolate summary',
             HERE.parent/'preparation':'positions restricted source',
             HERE.parent/'inspection':('local_source records prepare_review independent_privacy '
                 'mask_local reconcile report_pair screen_text review_local seal_local')}
    paths={ROOT/n for n in ('AGENTS.md','HANDOFF.md','plan/GOAL.md','plan/PLAN.md','plan/scoring.md',
           'plan/proof-checks.md','plan/local-drafts.md','plan/additional-evidence.md',
           'work/checks/locked_pages.py','work/checks/locks.json',
           'checkpoints/02-questions-and-scoring.md','checkpoints/02-local-privacy.md',
           'work/scripts/proposals/roles.json','work/scripts/proposals/validator.py',
           'work/scripts/proposals/interface.md','work/scripts/supplement/verify_more.py',
           'work/scripts/supplement/interface.md','work/scripts/supplement/versions.json',
           'work/scripts/notices/verify_notice.py','work/scripts/notices/interface.md',
           'work/scripts/notices/versions.json','plan/notice-coverage.md','plan/descriptions.md')}
    for folder,names in modules.items():
        for n in names.split():
            p=folder/(n+'.py')
            require(Path(sys.modules[n].__file__).resolve()==p)
            paths.add(p)
    paths.update(HERE.glob('*.py'))
    paths.update(HERE/n for n in ('versions.json','interface.md','README.md'))
    pinned={}
    for p in sorted(paths):
        name=p.relative_to(ROOT).as_posix()
        b=git('show',pin+':'+name)
        require(p.resolve()==p and p.read_bytes()==b)
        pinned[name]=sha256(b).hexdigest()
    require(pinned['plan/GOAL.md']==source.seal_local.GOAL)
    require(pinned['plan/scoring.md']=='9b6cb13b1a8c6f4c8f12950267195d1fe30c67eac2a7c3a1ef21b6c31e3cd34e')
    return pinned


def sealed():
    source.local.directory(HISTORY)
    require({p.name for p in HISTORY.iterdir()}==set(STEPS))
    idx={key:digest(source.local.read_local(HISTORY/key,134_217_728)) for key in STEPS}
    def header(name):
        return json.loads(source.local.read_local(HISTORY/name,65536))
    report=header('report.json')
    require(report['receipts']=={n:idx[n] for n in STEPS[:-1]})
    start=header('started.json')
    require(start['roles']==inputs()[0] and start['parent_reports']==list(MARKS))
    for path,value in start['files'].items():
        require(sha256(git('show',start['commit']+':'+path)).hexdigest()==value)
    return dict(index=idx,pinned=len(start['files']),commit=start['commit'])


def single(pin):
    require(not HISTORY.exists() and not HISTORY.is_symlink())
    settings=base.platform()
    files=clean(pin)
    roles,a,b,lab,groups=inputs()
    dry=synthetic(a,b)['eligible_intents']
    require(dry==8)
    HISTORY.mkdir(mode=0o700)
    durable(HOME)
    start=time.monotonic_ns()
    receipts={}
    stage='start'
    try:
        receipts['started.json']=write(HISTORY,'started.json',dict(commit=pin,utc=at(),files=files,
            roles=roles,platform=settings,synthetic_intents=dry,parent_reports=list(MARKS)))
        stage='source'
        private,keys,near,modified=source.load()
        no_inline_ids(private,keys)
        rows=projection(private,keys,near,modified)
        src=digest(encode(rows))
        stage='prior_index'
        claims,materials,receipts_in=load_pools(rows,keys,lab)
        main_idx,large=headers(rows)
        small_idx,small=headers(rows,True)
        stage='writing'
        offers=restricted(a,roles['writer']['sha256'],large)
        receipts['drafts.json']=write(HISTORY,'drafts.json',dict(version=1,source=src,
            parents=receipts_in,headers=digest(encode(large)),main_idx=main_idx,offers=offers))
        stage='validation'
        patterns,choices=candidates(offers,main_idx)
        large_result=restricted(b,roles['validator']['sha256'],large)
        small_result=restricted(b,roles['validator']['sha256'],small)
        big=resolutions(large_result,main_idx)
        sub=resolutions(small_result,small_idx)
        stage='join'
        resources,outcomes,info=combine(rows,claims,materials,large,main_idx,patterns,choices,big,sub)
        receipts['validation.json']=write(HISTORY,'validation.json',dict(
            source=src,proposal=receipts['drafts.json'],version=1,
            small_idx=small_idx,small_headers=digest(encode(small)),
            main_results=large_result,small_results=small_result,bindings=outcomes))
        stage='balance'
        joint_result=evaluate(rows,resources)
        stage='integrity'
        require(clean(pin)==files and inputs()[0]==roles)
        require(checked()==receipts_in)
        source.seal_local.verify()
        require(digest(encode(rows))==src)
        result=dict(utc=at(),elapsed_ns=time.monotonic_ns()-start,counts=info,
                    opportunities=joint_result,receipts=receipts)
        idx=write(HISTORY,'report.json',result)
        require(sealed()['index']['report.json']==idx)
    except BaseException as error:
        write(HISTORY,'failure.json',dict(utc=at(),stage=stage,kind=type(error).__name__,
                                         completed=receipts))
        raise
    print(json.dumps(dict(report=result,index=idx),sort_keys=True))


if __name__=='__main__':
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    sys.addaudithook(no_network)
    try:
        if sys.argv[1:]==['--synthetic']:
            base.platform()
            spec,a,b,labels,groups=inputs()
            info=synthetic(a,b)
            print('Invented rows only',info['eligible_intents'],sum(info['scope_variants'].values()))
        elif sys.argv[1:]==['--index']:
            base.platform()
            print(json.dumps(sealed(),sort_keys=True))
        else:
            require(len(sys.argv)==3 and sys.argv[1]=='--once')
            single(sys.argv[2])
    except BaseException as e:
        import traceback
        marks=[f.lineno for f in traceback.extract_tb(e.__traceback__)][-4:]
        print('HOLD',type(e).__name__,marks,'reserved',HISTORY.exists())
        sys.exit(1)
