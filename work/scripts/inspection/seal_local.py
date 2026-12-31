"""Record or verify the reviewed S2 checksums in the private project directory.

Run with --seal only after the locked local review and independent checks.
No network, model calls, data export or access to questions. An existing
seal is never replaced. Agreement establishes local integrity, not permission.
"""
import argparse
import json
import os
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import local_source as source
import review_local as review
from records import ensure, sha, ROOT, REVISION, MANIFEST

NAME='s2-local-v1.json'
GOAL='bb479bcbcff930401d74581d268f04809c5740055a5e475164ba75fe5a70ab25'
RULE='86f9e56aa86f6c2dd8156ce6f40120884cc443125c0813255ab701b8c0bb52ec'


def check_pages():
    goal=sha((ROOT/'plan/GOAL.md').read_bytes())
    page=(ROOT/'checkpoints/02-local-privacy.md').read_text()
    block=page[page.index('\n## Question'):page.index('<!-- LOCK LINE')]
    ensure(goal==GOAL and sha(block.encode())==RULE,'review basis changed')


def signature(files,audit):
    manifest=files['manifest.json']
    m=json.loads(manifest)
    ensure(m['original']==MANIFEST and m['revision']==REVISION,'incorrect source')
    ensure(audit['proposed']=={'records.jsonl':620871,'update_records.jsonl':25784}
           and audit['resolved']==24 and audit['independent']['edits']==20
           and audit['independent']['edited_rows']==9,'unreviewed variant')
    records={fn:[len(files[fn]),sha(files[fn])] for fn in source.DATA}
    ensure(all(m['files'][fn]==entry for fn,entry in records.items()),'record digest mismatch')
    return review.encoded(dict(scope='local S2 checksum freeze only',version=1,original=MANIFEST,
                               goal=GOAL,rule=RULE,review_manifest=sha(manifest),records=records))


def verify():
    check_pages()
    base=source.base()
    payload=source.read_local(base/NAME,8192)
    seal=json.loads(payload)
    digest=seal['review_manifest']
    ensure(isinstance(digest,str) and len(digest)==64
           and all(x in '0123456789abcdef' for x in digest),'invalid pointer')
    folder=source.directory(base/('candidate-'+digest))
    manifest=source.read_local(folder/'manifest.json',65536)
    ensure(sha(manifest)==digest,'candidate manifest drift')
    m=json.loads(manifest)
    ensure(set(m['scripts'])==set(review.MODULES) and all(
        sha(Path(__file__).with_name(k+'.py').read_bytes())==s
        for k,s in m['scripts'].items()),'script drift')
    expected={*source.DATA,'observations.jsonl','edits.jsonl','before.jsonl',
              'after.jsonl','resolved.jsonl','comparison.json'}
    ensure(set(m['files'])==expected,'private inventory mismatch')
    files={k:source.read_local(folder/k,16_000_000) for k in expected}
    files['manifest.json']=manifest
    review.retain(files,check=True)
    audit=json.loads(files['comparison.json'])
    review.compare_counts(audit['independent'])
    ensure(signature(files,audit)==payload,'incorrect local seal')
    return folder


def main():
    os.umask(0o077)
    p=argparse.ArgumentParser()
    p.add_argument('--seal',action='store_true')
    a=p.parse_args()
    check_pages()
    if a.seal:
        files,audit=review.prepare()
        review.retain(files,check=True)
        source.write_once(source.base()/NAME,signature(files,audit))
    verify()
    print('Verified private S2 local checksums only. No system use or transfer.')


if __name__=='__main__':
    try:
        main()
    except Exception as error:
        import traceback
        marks=[x.lineno for x in traceback.extract_tb(error.__traceback__)][-4:]
        sys.exit('HOLD '+type(error).__name__+' '+str(marks))
