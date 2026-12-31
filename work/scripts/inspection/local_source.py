"""Original S2 inputs and token lengths. Use only in the project owner's checkout.

No provider calls, no study input exports and no changes to the curated source.
Use --stage-originals to obtain only the nine authorized inputs plus manifest.
An ordinary invocation is offline and reads only a pre-existing private cache.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import records as m
import prepare_review as review

HOME = m.ROOT / '.git' / 's2-20261231'
DATA = ('records.jsonl','update_records.jsonl')
VOCAB = 'https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken'
VOCAB_SHA = '446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d'


def directory(p, *, create=False):
    if create:
        p.mkdir(exist_ok=True, mode=0o700)
    m.ensure(not p.is_symlink() and p.is_dir() and p.stat().st_uid==os.getuid()
             and stat.S_IMODE(p.stat().st_mode)==0o700,'protected directory required')
    return p


def base(create=False):
    git = m.ROOT/'.git'
    m.ensure(git.is_dir() and not git.is_symlink() and git.stat().st_uid==os.getuid(),
             'a local project checkout is required')
    return directory(HOME, create=create)


def read_local(path, limit):
    m.ensure(not path.is_symlink() and path.is_file()
             and path.stat().st_uid==os.getuid() and path.stat().st_nlink==1
             and stat.S_IMODE(path.stat().st_mode)==0o600 and path.stat().st_size<=limit,
             'unsafe or missing private file')
    with os.fdopen(os.open(path, os.O_RDONLY|os.O_NOFOLLOW), 'rb') as f:
        b=f.read(limit+1)
    m.ensure(len(b)<=limit,'unexpected private size')
    return b


def write_once(path, b):
    directory(path.parent)
    if not path.exists():
        with os.fdopen(os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600),'wb') as f:
            f.write(b)
            f.flush()
            os.fsync(f.fileno())
    m.ensure(read_local(path,len(b))==b,'immutable copy differs')


def original(*, stage=False):
    folder=directory(base(stage)/'source',create=stage)
    def fetch(name, limit):
        m.ensure(name in m.INPUTS+['MANIFEST.csv'],'not an approved input')
        path=folder/name.replace('/','--')
        if stage and not path.exists():
            data=m.get(name,limit)
            if name=='MANIFEST.csv':
                m.ensure(m.sha(data)==m.MANIFEST,'wrong manifest')
            else:
                rows=m.csv_rows(read_local(folder/'MANIFEST.csv',250_000))
                spec=next(x for x in rows if x['file']==name)
                m.ensure(int(spec['bytes'])==len(data) and spec['sha256']==m.sha(data),
                         'source failed verification')
            write_once(path,data)
        return read_local(path,limit)
    data=m.load(fetch)
    expected=json.loads((m.ROOT/'work/inspection/summary.json').read_text())
    m.ensure(m.audit(data)==expected,'inspection drift')
    contacts, names=review.collect(data)
    m.ensure(len(names)==321 and sum(len(x) for _,x in contacts)==4,
             'historical inspection disagrees')
    previous=HOME.parent/'owner-review'/review.OUT
    if previous.exists() or previous.is_symlink():
        directory(previous.parent)
        m.ensure(read_local(previous,500_000)==review.render(contacts,names).encode(),
                 'historical checklist differs')
    return data


def tools():
    # Check a local, preinstalled vocabulary before constructing the encoder.
    # The offline path never invokes tiktoken's automatic file download.
    root=base()
    vocab=directory(root/'enc')/hashlib.sha1(VOCAB.encode()).hexdigest()
    raw=read_local(vocab,4_000_000)
    m.ensure(m.sha(raw)==VOCAB_SHA,'tokenizer vocabulary mismatch')
    sys.path[:0]=[str(directory(root/sub)) for sub in ('tokenizer','language')]
    from importlib.metadata import version
    import base64
    import tiktoken
    from tiktoken_ext import openai_public
    from unittest.mock import patch
    m.ensure(tiktoken.__version__=='0.14.0' and version('Faker')=='37.12.0',
             'private tool version mismatch')
    vocabulary={base64.b64decode(token):int(i) for token,i in
                (line.split() for line in raw.splitlines())}
    m.ensure(len(vocabulary)==199998,'unexpected rank count')
    with patch.object(openai_public,'load_tiktoken_bpe',return_value=vocabulary):
        encoder=tiktoken.Encoding(**openai_public.o200k_base())
    return encoder


def lengths(data, encoder):
    counts={}
    for name in DATA:
        mismatches=0
        for row in data[name]:
            n=len(encoder.encode(row['text'],disallowed_special=()))
            mismatches+=int(n!=row['tokens'])
        m.ensure(mismatches==0,'token totals disagree')
        counts[name]=sum(x['tokens'] for x in data[name])
    return counts


def main():
    os.umask(0o077)
    p=argparse.ArgumentParser()
    p.add_argument('--stage-originals',action='store_true')
    args=p.parse_args()
    d=original(stage=args.stage_originals)
    print('Pinned inputs verified. Token totals', lengths(d, tools()))


if __name__=='__main__':
    try:
        main()
    except Exception as error:
        sys.exit('HOLD '+type(error).__name__+' while checking private originals.')
