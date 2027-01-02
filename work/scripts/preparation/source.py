"""Trusted local projection of the reviewed derivative. Never return study content to a console."""
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0,str(HERE.parent/'inspection'))
import local_source as local
import records
import seal_local
from positions import require


def load():
    # Verify the reviewed derivative, never use original unmasked text for this work.
    folder = seal_local.verify()
    index = json.loads(local.read_local(folder/'manifest.json',65536))
    def revised(name):
        data = local.read_local(folder/name,16_000_000)
        require([len(data),sha256(data).hexdigest()] == index['files'][name])
        return [json.loads(line) for line in data.splitlines()]
    base = local.directory(local.base()/'source')
    manifest = local.read_local(base/'MANIFEST.csv',250_000)
    require(records.sha(manifest)==records.MANIFEST)
    info = records.csv_rows(manifest)
    def original_key(name):
        require(name in ('record_keys.jsonl','near_copies.jsonl'))
        location = 'dataset/keys/'+name
        data = local.read_local(base/location.replace('/','--'),4_000_000)
        spec, = [row for row in info if row['file']==location]
        require(len(data)==int(spec['bytes']) and records.sha(data)==spec['sha256'])
        return [json.loads(line) for line in data.splitlines()]
    rows = revised('records.jsonl')
    unit = {r['id'] for r in rows}
    updates = {r['id'] for r in revised('update_records.jsonl')}
    require(len(rows)==len(unit)==2717 and len(updates)==190 and unit.isdisjoint(updates))
    require(sum(r['set']=='practice' for r in rows)==1242 and
            all(set(r)==records.FIELDS and r['source'] in records.SOURCES
                and r['set'] in ('practice','main only') and type(r['text']) is str
                and r['text'].strip() for r in rows))
    raw_keys = original_key('record_keys.jsonl')
    index_by_id = {k['id']:k for k in raw_keys}
    require(len(index_by_id)==len(raw_keys)==2907 and index_by_id.keys()==unit|updates)
    fields = ('id','company_numbers','suppliers_named','all_linked','linked_by_same_name','doubtful')
    keys = [{f:index_by_id[r['id']][f] for f in fields} for r in rows]
    primary = {n for k in keys for n in k['company_numbers']}
    require(all(type(n) is str and n and n==n.strip() for n in primary))
    require(primary.isdisjoint(n for k in updates for n in index_by_id[k]['company_numbers']))
    copies = original_key('near_copies.jsonl')
    near = {x for item in copies for x in item['ids']}
    changed = {v['id'] for v in revised('edits.jsonl')}
    require(len(copies)==41 and len(near)==96 and near<=unit and
            len(changed)==9 and changed<=unit)
    require(seal_local.verify()==folder)
    return rows, keys, near, changed
