"""One offline register analysis. No roster. Never replay previous roles."""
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
from date_gate import require, authorize, compare
from lineage import histories, load_choices, source_risks, existing, MARKS
from date_examples import synthetic
import service_once
import offers
import date_fit
import history
from admission import projection, no_inline_ids
import control as base
from control import (at, digest, encode, durable, git, write, source, no_network,
                     BRANCH, STEPS)

HOME=ROOT/'.git'/'proof-dates-v1'
HISTORY=HOME/'attempt'
AUTHOR=HOME/'author'


def inputs():
    source.local.directory(HOME)
    source.local.directory(AUTHOR)
    programs=[(HERE/n).read_bytes() for n in ('read_dates.py','check_dates.py')]
    language=source.local.read_local(AUTHOR/'questions.json',10000)
    spec={k:digest(b) for k,b in zip(('primary','check'),programs,strict=True)}
    previous,_,labels,_,templates=service_once.inputs()
    spec.update(questions=digest(language),templates=previous['templates'],topics=previous['topics'])
    require(spec==json.loads((HERE/'versions.json').read_bytes()))
    for code in programs:
        authorize(code)
    forms=json.loads(language)
    offers.validate(forms)
    return spec,programs,labels,templates,forms


def clean(pin):
    require(len(pin)==40 and all(c in '0123456789abcdef' for c in pin))
    require(not git('status','--porcelain') and git('rev-parse','HEAD').decode().strip()==pin)
    require(git('branch','--show-current').strip()==BRANCH)
    subprocess.run([sys.executable,'-I','-B',str(ROOT/'work/checks/locked_pages.py')],
                   cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
    modules={HERE:'date_gate lineage date_examples date_fit verify_dates offers',
             HERE.parent/'service_scope':'service_once service_gate prior_scope phrasing scenarios joint check_options service_examples',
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
           'work/scripts/service_scope/versions.json','work/scripts/service_scope/interface.md',
           'work/scripts/service_scope/solver.md','work/scripts/service_scope/match_scope.py',
           'work/scripts/service_scope/confirm_scope.py','work/scripts/v2_data/build_corpus.py',
           'work/scripts/v2_data/measure_corpus.py','plan/service-scope.md','plan/register-dates.md')}
    for folder,names in modules.items():
        for n in names.split():
            p=folder/(n+'.py')
            require(Path(sys.modules[n].__file__).resolve()==p)
            paths.add(p)
    paths.update(HERE.glob('*.py'))
    paths.update(HERE/n for n in ('versions.json','interface.md','README.md','optimization.md'))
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
    roles,programs,labels,templates,forms=inputs()
    dry=synthetic(programs,roles,templates,forms)
    require(dry==9)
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
        require(len(rows)==2717 and sum(r['practice'] for r in rows)==1242)
        stage='date_reading'
        dates,coverage=compare(programs,roles,rows)
        require(len(dates)==coverage['main']['records'] and
                {x['edition'] for x in dates.values()}=={'2026-27-Q2','2025-26-Q4'})
        readings=[[j,v] for j,v in dates.items()]
        frozen=digest(encode(readings))
        receipts['drafts.json']=write(HISTORY,'drafts.json',dict(version=1,source=src,
            parents=parents,readings=readings,coverage=coverage))
        stage='register_history'
        picks=load_choices(rows,parents)
        flags,reuse,ref=source_risks(private,rows,keys,parents,dates,picks)
        stage='eligible_forms'
        checked,options=offers.build(rows,dates,picks,flags,labels,templates,forms)
        totals=offers.summary(rows,checked,options)
        require(len(checked)==len(dates) and len(options)==3*totals['anchors'] and
                len(options)<=3*449 and digest(encode(readings))==frozen)
        require(all(o['state'] in {'offer','no_listed_control','variants','party','unsafe',
                                   'binding','title','answer','collision'} for o in options))
        receipts['validation.json']=write(HISTORY,'validation.json',dict(
            source=src,reference=ref,proposal=receipts['drafts.json'],version=1,
            risks=[[j,sorted(flags[j])] for j in sorted(flags)],checks=checked,options=options))
        stage='resource_check'
        existing_offers,attributes=existing(rows,keys,parents)
        pools=date_fit.compare_pools(rows,existing_offers,attributes,options)
        require(pools['date_only']['added']==totals['listed']['offered'] and
                pools['with_leads']['added']==totals['leads']['offered'])
        stage='integrity'
        require(clean(pin)==files and inputs()[0]==roles and histories()==parents)
        require(history.registry(private,keys)[1]==ref)
        source.seal_local.verify()
        require(digest(encode(rows))==src)
        result=dict(utc=at(),elapsed_ns=time.monotonic_ns()-start,counts=totals,
                    views=coverage,history=reuse,scenarios=pools,receipts=receipts)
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
            spec,programs,labels,templates,forms=inputs()
            print('Invented cases only',synthetic(programs,spec,templates,forms))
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
