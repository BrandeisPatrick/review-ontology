"""One offline source challenge, no allocation. Prior ledgers are immutable."""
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
from field_gate import require, authorize, compare
from history import histories, registry, proposals, MARKS
from evidence import challenge, overview
from ledger_fixtures import synthetic
from admission import projection, no_inline_ids
import control as base
from control import (at, digest, encode, durable, git, write, source, no_network,
                     BRANCH, STEPS)

HOME=ROOT/'.git'/'proof-ledger-v1'
HISTORY=HOME/'attempt'


def inputs():
    source.local.directory(HOME)
    programs=[(HERE/n).read_bytes() for n in ('extract_fields.py','check_fields.py')]
    spec={k:digest(b) for k,b in zip(('primary','second'),programs,strict=True)}
    require(spec==json.loads((HERE/'versions.json').read_bytes()))
    for code in programs:
        authorize(code)
    return spec,programs


def clean(pin):
    require(len(pin)==40 and all(c in '0123456789abcdef' for c in pin))
    require(not git('status','--porcelain') and git('rev-parse','HEAD').decode().strip()==pin)
    require(git('branch','--show-current').strip()==BRANCH)
    subprocess.run([sys.executable,'-I','-B',str(ROOT/'work/checks/locked_pages.py')],
                   cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
    modules={HERE:'field_gate history evidence ledger_fixtures',
             HERE.parent/'descriptions':('fields_only prior_inputs balance check_balance '
                                       'wording header_fixtures describe_once'),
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
           'work/scripts/notices/versions.json','plan/notice-coverage.md','plan/descriptions.md',
           'work/scripts/descriptions/versions.json','work/scripts/descriptions/resolve_headers.py',
           'work/scripts/descriptions/interface.md','plan/ledger-audit.md')}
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
    roles,programs=inputs()
    dry=synthetic(programs)
    require(dry==14)
    HISTORY.mkdir(mode=0o700)
    durable(HOME)
    start=time.monotonic_ns()
    receipts={}
    stage='start'
    try:
        receipts['started.json']=write(HISTORY,'started.json',dict(commit=pin,utc=at(),files=files,
            roles=roles,platform=settings,synthetic_cases=dry,parent_reports=list(MARKS)))
        stage='prior_index'
        parents=histories()
        stage='source'
        private,keys,near,modified=source.load()
        no_inline_ids(private,keys)
        rows=projection(private,keys,near,modified)
        src=digest(encode(rows))
        stage='source_readers'
        readings,coverage=compare(programs,rows)
        require(coverage==dict(main=2717,practice=1242))
        receipts['drafts.json']=write(HISTORY,'drafts.json',dict(version=1,source=src,
            parents=parents,readings=readings,coverage=coverage))
        stage='controller'
        firms,ref=registry(private,keys)
        claims=proposals(rows,keys,parents)
        checks,views=challenge(rows,keys,readings,firms,claims)
        require(len(checks)==len(claims)==3626)
        receipts['validation.json']=write(HISTORY,'validation.json',dict(
            source=src,reference=ref,proposal=receipts['drafts.json'],version=1,
            checks=checks,views={name:[[j,sorted(x)] for j,x in v.items()] for name,v in views.items()}))
        stage='conditions'
        # The pinned notice report already established this maximum on the full
        # universe. Never repeat that solve if only duplicate variants are held.
        aggregate=overview(rows,readings,claims,checks,views,
                           previous=dict(filled=260,full_screen_fit=True,carried_from=MARKS[2]))
        require(aggregate['recomputed']==3220 and aggregate['prose_unchecked']==92 and
                aggregate['gaps_unverified']==314)
        stage='integrity'
        require(clean(pin)==files and inputs()[0]==roles)
        require(histories()==parents and registry(private,keys)[1]==ref)
        source.seal_local.verify()
        require(digest(encode(rows))==src)
        result=dict(utc=at(),elapsed_ns=time.monotonic_ns()-start,counts=aggregate,
                    views=coverage,receipts=receipts)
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
            spec,programs=inputs()
            print('Invented cases only',synthetic(programs))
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
