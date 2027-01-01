"""One-shot offline audit controller. See plan/scorer-check.md before use.

No network, study records or automatic retries. Keep case-level files in the
owner-only administration area. Public output contains aggregate counts only.
"""
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STORE = ROOT / '.git' / 'scorer-20270101'
sys.path.insert(0,str(HERE))

import numpy as np
import calibration as sim
import case_adapter as adapter

PROCEDURE = ROOT / 'plan/scorer-check.md'
FORMAT = HERE / 'audit-format.md'
SHEET = ROOT / 'plan/scoring.md'
PAGE = ROOT / 'checkpoints/02-questions-and-scoring.md'
PREREG = 'f1fbc367c92257c0183d7f58fbbb06563eb48b58'
SCHEDULE = '7e90525bbae3f2b264644fca0ae3b027ff5682fab379bbdab5350205d64cb257'
INPUTS = ('author.json','blind.json','checker.json')
BINDINGS = (*INPUTS,'pin.json','schedule.json','blind-binding.json')
OUTPUTS = ('cases.json','draws.jsonl','calibration.json')
canonical = adapter.canonical
parse = adapter.parse
check = adapter.check


def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def checksum(data):
    return sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(['git','-C',str(ROOT),*args],stderr=subprocess.DEVNULL)


def file_info(data):
    return {'bytes':len(data),'sha256':checksum(data)}


def private(path, *, directory=False):
    meta = path.lstat()
    check(meta.st_uid==os.getuid() and (meta.st_mode & 0o077)==0)
    check(stat.S_ISDIR(meta.st_mode) if directory else
          stat.S_ISREG(meta.st_mode) and meta.st_nlink==1)


def read(name):
    path = STORE/name
    private(path)
    return path.read_bytes()


def save(name, obj):
    with (STORE/name).open('xb') as f:
        f.write(canonical(obj) + b'\n')
        f.flush()
        os.fsync(f.fileno())


def files(names):
    return {k:file_info(read(k)) for k in names}


def bindings(revision):
    """Match reviewed rules, executable bytes, environment and schedule."""
    check(len(revision)==40 and all(c in '0123456789abcdef' for c in revision))
    check(sys.version_info[:3]==(3,12,14) and np.__version__=='2.3.5' and
          sys.flags.isolated and sys.dont_write_bytecode and __debug__)
    check(git('branch','--show-current').strip()==b'draft/ontology-researcher-guide-20261228')
    git('merge-base','--is-ancestor',PREREG,revision)
    git('merge-base','--is-ancestor',revision,'HEAD')
    pinned = {}
    sources = [HERE/name for name in ('answers.py','comparison.py','evidence.py','hops.py',
                                      'calibration.py','case_adapter.py','checkpoint2d.py')]
    for path in [PROCEDURE,FORMAT,SHEET,PAGE,ROOT/'plan/GOAL.md',
                 ROOT/'work/checks/locked_pages.py',*sources]:
        name = path.relative_to(ROOT).as_posix()
        data = git('show',revision+':'+name)
        if path.suffix=='.md':
            check(git('show',PREREG+':'+name)==data)
        if path==PAGE:
            # Results are appendable outside the protected body.
            def body(blob):
                return blob[blob.index(b'\n## Question'):blob.index(b'<!-- LOCK LINE')]
            check(body(path.read_bytes())==body(data))
        else:
            check(path.read_bytes()==data)
        pinned[name] = file_info(data)
    check(checksum(canonical(sim.schedule()))==SCHEDULE)
    return {'commit':revision,'preregistration':PREREG,'files':pinned,'python':sys.version,
            'numpy':np.__version__,'schedule':SCHEDULE}


def preflight(revision, *, require_clean=True):
    if require_clean:
        check(not git('status','--porcelain'))
        # Permit only handoff records between the two checks. bindings() still
        # checks exact source bytes, ancestry and the protected page body.
        allowed = {'HANDOFF.md','log/journal.md','log/decisions.md','log/runs.md',
                   'checkpoints/README.md','work/DATA.md',
                   'checkpoints/02-questions-and-scoring.md'}
        changed = git('diff','--name-only','-z',revision,'HEAD').decode().split(chr(0))
        check(set(filter(None,changed))<=allowed)
    subprocess.run([sys.executable,'-I','-B',str(ROOT/'work/checks/locked_pages.py')],
                   cwd=ROOT,stdout=subprocess.DEVNULL,check=True)
    check(parse(read('pin.json'))==bindings(revision))
    check(checksum(canonical(parse(read('schedule.json'))))==SCHEDULE)


def sealed_cases():
    seal = parse(read('seal.json'))
    check(files(BINDINGS)==seal['files'])
    cases,blind,key = (parse(read(n)) for n in INPUTS)
    check(not adapter.verify_keys(cases,blind,key))
    return cases,blind,key


def case_totals():
    cases,_,_ = sealed_cases()
    result = parse(read('cases.json'))
    check(result['seal']==checksum(read('seal.json')))
    for case,obs in zip(cases,result['results'],strict=True):
        check(type(obs['id']) is int and obs['id']==case['id'])
        check((obs['state']=='correct')==(canonical(obs['actual'])==canonical(case['expected'])))
    return adapter.totals(result['results'])


def do_cases():
    cases,blind,key = sealed_cases()
    start = time.monotonic_ns()
    save('cases.started',{'utc':now(),'seal':checksum(read('seal.json'))})
    results = adapter.score_all(cases,blind,key)
    save('cases.json',{'seal':checksum(read('seal.json')),'results':results,
                       'end_utc':now(),'elapsed_ns':time.monotonic_ns()-start})
    counts = case_totals()
    print(counts)
    check(counts['correct']==30)


def do_draws():
    check(case_totals()['correct']==30)
    entries = parse(read('schedule.json'))
    start = time.monotonic_ns()
    save('draws.started',{'utc':now(),'cases':checksum(read('cases.json'))})
    with (STORE/'draws.jsonl').open('xb') as f:
        for entry in entries:
            # Reserve before computing. Incomplete attempts stay visible.
            f.write(canonical({'started':entry[:2]})+b'\n')
            f.flush()
            os.fsync(f.fileno())
            result = sim.draw(entry)
            f.write(canonical(result)+b'\n')
            f.flush()
            os.fsync(f.fileno())
    summary = read_draws()
    save('calibration.json',{'summary':stored_summary(summary),'end_utc':now(),
                             'elapsed_ns':time.monotonic_ns()-start})
    save('archive.json',files((*BINDINGS,'seal.json',
                                'cases.started','draws.started',*OUTPUTS)))
    print(summary)
    check(all(x['threshold_met'] for x in summary))


def stored_summary(summary):
    # Round-trip decimal displays as strings. Keep all inputs and receipts
    # on the same strict reader. canonical() rejects NaN and infinities.
    return json.loads(canonical(summary),parse_float=str)


def read_draws():
    entries = parse(read('schedule.json'))
    lines = read('draws.jsonl').splitlines()
    check(len(lines)==2*len(entries))
    for e,line in zip(entries,lines[::2],strict=True):
        check(canonical({'started':e[:2]})==line)
    return sim.summary(entries,[parse(line) for line in lines[1::2]])


def main(action, revision):
    os.umask(0o077)
    private(ROOT/'.git',directory=True)
    if action=='init':
        check(git('rev-parse','HEAD').strip().decode()==revision and not git('status','--porcelain'))
        pin = bindings(revision)
        STORE.mkdir(mode=0o700)
        save('pin.json',pin)
        save('schedule.json',sim.schedule())
    private(STORE,directory=True)
    preflight(revision,require_clean=action!='verify')
    if action=='init':
        print('Pinned reviewed code and schedule. No cases or outcomes generated.')
    elif action=='blind':
        author = parse(read('author.json'))
        save('blind.json',adapter.inputs_only(author))
        save('blind-binding.json',files(('author.json','blind.json')))
        print('Prepared the 30 unlabeled inputs. No scoring.')
    elif action=='seal':
        check(parse(read('blind-binding.json'))==files(('author.json','blind.json')))
        entries = [parse(read(n)) for n in INPUTS]
        different = adapter.verify_keys(*entries)
        print('Key discrepancies:',len(different))
        check(not different)
        save('seal.json',{'utc':now(),'files':files(BINDINGS)})
        sealed_cases()
        print('Sealed both independently supplied keys. No scores.')
    elif action=='cases':
        do_cases()
    elif action=='draws':
        do_draws()
    elif action=='verify':
        inventory = files((*BINDINGS,'seal.json',
                           'cases.started','draws.started',*OUTPUTS))
        check(parse(read('archive.json'))==inventory)
        check(parse(read('cases.started'))['seal']==checksum(read('seal.json')))
        check(parse(read('draws.started'))['cases']==checksum(read('cases.json')))
        summary = read_draws()
        report = parse(read('calibration.json'))
        check(canonical(report['summary'])==canonical(stored_summary(summary)))
        print({'cases':case_totals(),'cases_seconds':round(parse(read('cases.json'))['elapsed_ns']/10**9,4),
               'calibration_seconds':round(report['elapsed_ns']/10**9,3),'scenarios':summary,
               'archived_files':len(inventory),'archive':file_info(read('archive.json'))})
    else:
        raise ValueError('unknown audit action')


if __name__=='__main__':
    try:
        main(*sys.argv[1:])
    except Exception as e:
        # Never display case data, keys or raw exception text in the terminal.
        print('Audit stopped.',type(e).__name__,'Preserve all files and review before resuming.')
        sys.exit(1)
