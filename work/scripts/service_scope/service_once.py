"""One offline subject and payment-scope check. No allocation. Prior ledgers are immutable."""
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
from service_gate import require, authorize, compare
from prior_scope import verified, project, MARKS
from phrasing import check_topics, check_patterns, select, bind
from scenarios import decisions, measure
from evidence import SOURCE, IDENTITY
from service_examples import synthetic
from admission import projection, no_inline_ids
import control as base
from control import (at, digest, encode, durable, git, write, source, no_network,
                     BRANCH, STEPS)

HOME=ROOT/'.git'/'proof-service-v1'
HISTORY=HOME/'attempt'
AUTHOR=HOME/'author'


def inputs():
    source.local.directory(HOME)
    source.local.directory(AUTHOR)
    programs=[(HERE/n).read_bytes() for n in ('match_scope.py','confirm_scope.py')]
    vocabulary=source.local.read_local(AUTHOR/'topics.json',400000)
    language=source.local.read_local(AUTHOR/'templates.json',80000)
    spec={k:digest(b) for k,b in zip(('match','confirm'),programs,strict=True)}
    spec.update(topics=digest(vocabulary),templates=digest(language))
    require(spec==json.loads((HERE/'versions.json').read_bytes()))
    for code in programs:
        authorize(code)
    labels,groups=check_topics(json.loads(vocabulary))
    forms=json.loads(language)
    check_patterns(forms)
    return spec,programs,labels,groups,forms


def clean(pin):
    require(len(pin)==40 and all(c in '0123456789abcdef' for c in pin))
    require(not git('status','--porcelain') and git('rev-parse','HEAD').decode().strip()==pin)
    require(git('branch','--show-current').strip()==BRANCH)
    subprocess.run([sys.executable,'-I','-B',str(ROOT/'work/checks/locked_pages.py')],
                   cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
    modules={HERE:'service_gate prior_scope phrasing scenarios joint check_options service_examples',
             HERE.parent/'ledger_audit':'field_gate history evidence ledger_fixtures ledger_once',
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
           'work/scripts/descriptions/interface.md','plan/ledger-audit.md',
           'work/scripts/ledger_audit/versions.json','work/scripts/ledger_audit/interface.md',
           'work/scripts/ledger_audit/check_fields.py','work/scripts/ledger_audit/extract_fields.py',
           'plan/service-scope.md')}
    for folder,names in modules.items():
        for n in names.split():
            p=folder/(n+'.py')
            require(Path(sys.modules[n].__file__).resolve()==p)
            paths.add(p)
    paths.update(HERE.glob('*.py'))
    paths.update(HERE/n for n in ('versions.json','interface.md','README.md','solver.md'))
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
    roles,programs,labels,groups,forms=inputs()
    dry=synthetic(programs,roles,forms)
    require(dry==8)
    HISTORY.mkdir(mode=0o700)
    durable(HOME)
    start=time.monotonic_ns()
    receipts={}
    stage='start'
    try:
        receipts['started.json']=write(HISTORY,'started.json',dict(commit=pin,utc=at(),files=files,
            roles=roles,platform=settings,synthetic_cases=dry,parent_reports=list(MARKS)))
        stage='prior_index'
        parents=verified()
        stage='source'
        private,keys,near,modified=source.load()
        no_inline_ids(private,keys)
        rows=projection(private,keys,near,modified)
        src=digest(encode(rows))
        stage='service_matching'
        matches,coverage=compare(programs,roles,rows,groups)
        require(coverage['main']['rows']==1002 and coverage['small']['rows']==335)
        choices=select(rows,matches)
        anchors=[[j,v] for j,v in choices.items()]
        chosen=digest(encode(anchors))
        receipts['drafts.json']=write(HISTORY,'drafts.json',dict(version=1,source=src,
            parents=parents,choices=anchors,matches={name:[[j,v] for j,v in items.items()]
                        for name,items in matches.items()},coverage=coverage))
        stage='binding'
        claims=project(rows,keys,parents)
        require(sum((SOURCE|IDENTITY).isdisjoint(c['flags']) for c in claims)==3514)
        require(sum(c['material'] is not None for c in claims)==1319)
        logs,summary=bind(rows,claims,choices,labels,forms)
        require(chosen==digest(encode([[j,v] for j,v in choices.items()])))
        require(len(logs)==len(claims)==3626)
        stage='role_checks'
        filters,attributes,issues=decisions(rows,claims,logs)
        receipts['validation.json']=write(HISTORY,'validation.json',dict(
            source=src,proposal=receipts['drafts.json'],version=1,bindings=logs,
            levels=filters,properties=attributes))
        stage='resource_check'
        pools=measure(rows,claims,logs,filters,attributes)
        stage='integrity'
        require(clean(pin)==files and inputs()[0]==roles)
        require(verified()==parents)
        source.seal_local.verify()
        require(digest(encode(rows))==src)
        result=dict(utc=at(),elapsed_ns=time.monotonic_ns()-start,counts=summary,
                    views=coverage,concerns=issues,scenarios=pools,receipts=receipts)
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
            spec,programs,labels,groups,forms=inputs()
            print('Invented cases only',synthetic(programs,spec,forms))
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
