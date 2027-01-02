"""One additive, offline notice preparation. No replay of the original roles."""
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
from notice_view import require, restricted, authorize
from resources import previous, prepare, review, SECOND, CHAIN
from frontier import comparison
from notice_fixtures import synthetic
import dispatch
import pool
from admission import projection, no_inline_ids
import control as base
from control import (at, digest, encode, durable, git, write, source, no_network,
                     BRANCH, STEPS)

HOME=ROOT/'.git'/'proof-notices-v1'
HISTORY=HOME/'attempt'
CODE=HOME/'author'


def inputs():
    for folder in (HOME,CODE):
        source.local.directory(folder)
    a=source.local.read_local(CODE/'write_notices.py',180000)
    b=(HERE/'verify_notice.py').read_bytes()
    test=source.local.read_local(CODE/'test_notices.py',180000)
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
    modules={HERE:'notice_view resources frontier check_frontier notice_fixtures',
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
           'plan/notice-coverage.md')}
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
    require(start['roles']==inputs()[0] and start['parent_report']==CHAIN and start['parent']==SECOND)
    for path,value in start['files'].items():
        require(sha256(git('show',start['commit']+':'+path)).hexdigest()==value)
    return dict(index=idx,pinned=len(start['files']),commit=start['commit'])


def single(pin):
    require(not HISTORY.exists() and not HISTORY.is_symlink())
    settings=base.platform()
    files=clean(pin)
    roles,a,b,lab,groups=inputs()
    dry=synthetic(a,b)['drafts']
    require(dry==30)
    HISTORY.mkdir(mode=0o700)
    durable(HOME)
    start=time.monotonic_ns()
    receipts={}
    stage='start'
    try:
        receipts['started.json']=write(HISTORY,'started.json',dict(commit=pin,utc=at(),files=files,
            roles=roles,platform=settings,synthetic_drafts=dry,parent_report=CHAIN,parent=SECOND))
        stage='source'
        private,keys,near,modified=source.load()
        no_inline_ids(private,keys)
        rows=projection(private,keys,near,modified)
        src=digest(encode(rows))
        stage='prior_index'
        old,submitted=previous(rows,keys)
        stage='writing'
        drafts=restricted('writer',a,roles['writer']['sha256'],rows,lab,groups)
        receipts['drafts.json']=write(HISTORY,'drafts.json',dict(version=1,
            source=src,keys=digest(encode(keys)),parent_report=CHAIN,ordered_proposals=drafts))
        stage='admission'
        pre=prepare(rows,drafts,submitted,lab)
        stage='verification'
        results=restricted('validator',b,roles['validator']['sha256'],rows,lab,groups,pre[2])
        stage='review'
        accepted,audits,info=review(rows,keys,drafts,pre,results,submitted)
        receipts['validation.json']=write(HISTORY,'validation.json',dict(
            stripped=digest(encode(pre[2])),source=src,proposal=receipts['drafts.json'],
            version=1,ordered_decisions=audits))
        stage='coverage'
        joint_result=comparison(rows,old,accepted)
        stage='integrity'
        require(clean(pin)==files and inputs()[0]==roles)
        require(base.sealed_index()['index']['report.json']['sha256']==pool.INDEX)
        require(dispatch.sealed()['index']['report.json']['sha256']==CHAIN)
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
            print('Invented rows only',info['drafts'],len(groups),sum(map(len,groups)))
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
