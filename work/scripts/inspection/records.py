"""Read-only S2 inspection of v1. The console output contains only aggregate counts.
Private evidence never leaves this project's pinned storage and local memory.
No installation, data mutation, token purchase, question generation or model call.
"""
import argparse
import collections
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[3]
REVISION = '1b889c30f5c6e9c65a70908a4d29de194e517ac6'
MANIFEST = '58ca6d6cd8cf1f2116a724c38e87a0248a6a32d58fd1504ee2c9c2f2a257e278'
EXPECTED = {
    'records.jsonl': (2717, '19b4d4f740e469b4'),
    'update_records.jsonl': (190, 'b4dea36f184d002b'),
    'keys/record_keys.jsonl': (2907, '93c91b8745cb280d'),
    'keys/companies.jsonl': (517, 'beb7511bd82fc06b'),
    'keys/near_copies.jsonl': (41, '494abc1c56ddfa2c'),
    'sources.csv': (9, '6f700b053b6aa72c'),
    'left_out.csv': (7, '17ce617dbaa8708f'),
}
INPUTS = ['dataset/'+n for n in EXPECTED] + ['dataset/README.md', 'draft_records/masks.json']
SOURCES = {'contracts_register', 'contracts_finder', 'find_a_tender', 'payments',
           'company_register', 'slavery_register', 'ownership', 'payment_reports'}
FIELDS = {'id', 'source', 'period', 'set', 'text', 'tokens', 'cleaned'}
CONTACT = {
    'email': re.compile(r'[\w.%+-]+@[\w.-]+\.[a-z]{2,}', re.I),
    'phone': re.compile(r'(?<![\d./-])(?:\+44(?:\s*\(0\))?|0)(?:[\s()-]*\d){9,10}(?![\d/-])'),
    'number_hint': re.compile(r'(?i)\bcompany (?:registration )?(?:number|no\.?)[: ]*(?:[a-z]{2}\d{6}|\d{7,8})\b'),
}


class AuditError(Exception):
    pass


def ensure(test, why):
    if not test:
        raise AuditError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def get(name, limit):
    ensure(name in INPUTS + ['MANIFEST.csv'], 'unexpected file')
    ensure(0 < limit < 5_000_000, 'input size out of bounds')
    slug = re.search(r'`([\w.-]+/review-ontology-private)`', (ROOT/'work/DATA.md').read_text())[1]
    url = f'https://huggingface.co/datasets/{slug}/resolve/{REVISION}/{name}'
    client = urllib.request.build_opener(NoRedirect)
    key = os.environ.get('HF_TOKEN')
    ensure(key, 'project storage credentials missing')
    for _ in range(5):
        target = urllib.parse.urlsplit(url)
        ensure(target.scheme == 'https' and target.hostname in
               {'huggingface.co', 'cas-bridge.xethub.hf.co', 'cdn-lfs.hf.co', 'cdn-lfs-us-1.hf.co'}
               and target.port in (None, 443) and target.username is None, 'unexpected redirect')
        headers = {}
        if target.hostname == 'huggingface.co':
            ensure(target.path.startswith((f'/datasets/{slug}/resolve/', f'/api/resolve-cache/datasets/{slug}/')),
                   'unexpected project path')
            headers['Authorization'] = 'Bearer '+key
        try:
            with client.open(urllib.request.Request(url, headers=headers), timeout=25) as response:
                ensure(response.status == 200, 'unexpected file status')
                data = response.read(limit+1)
                ensure(len(data) <= limit, 'response larger than manifest')
                return data
        except urllib.error.HTTPError as e:
            if e.code not in (301, 302, 303, 307, 308):
                raise AuditError('storage HTTP '+str(e.code)) from None
            url = urllib.parse.urljoin(url, e.headers['Location'])
    raise AuditError('redirect limit')


def csv_rows(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))


def load(fetch):
    manifest = fetch('MANIFEST.csv', 250_000)
    ensure(sha(manifest) == MANIFEST, 'manifest identity')
    entries = csv_rows(manifest)
    catalog = {v['file']: v for v in entries}
    ensure(len(entries) == len(catalog) and set(INPUTS) <= set(catalog), 'manifest entries')
    result = {}
    for name in INPUTS:
        desc = catalog[name]
        size = int(desc['bytes'])
        b = fetch(name, size)
        ensure(len(b) == size and sha(b) == desc['sha256'], 'file digest or size')
        path = name.removeprefix('dataset/')
        if path in EXPECTED:
            n, prefix = EXPECTED[path]
            ensure(sha(b).startswith(prefix), 'published fingerprint')
            rows = csv_rows(b) if path.endswith('.csv') else [json.loads(line) for line in b.splitlines()]
            ensure(n == len(rows), 'published row count')
            result[path] = rows
        elif path.endswith('masks.json'):
            result['masks'] = json.loads(b)
        else:
            ensure(b.startswith(b'# Curated data set, version 1'), 'card version')
    return result


def normalized(name):
    raw = re.sub(r'[^a-z0-9]+', ' ', name.lower().replace('&', ' and '))
    return ''.join(re.sub(r'\b(ltd|limited|plc|llp|the|uk|cic)\b', ' ', raw).split())


def raw_names(text):
    direct = re.findall(r'(?mi)^(?:Supplier|Company|Name|Firm|Organisation): ([^\r\n]+)', text)
    winners = re.findall(r'(?mi)^Awarded to: (.+?)(?:,|\. Award|$)', text)
    return {n.strip() for n in direct + winners if n.strip()}


def audit(dataset):
    base, extra = dataset['records.jsonl'], dataset['update_records.jsonl']
    keys, companies = dataset['keys/record_keys.jsonl'], dataset['keys/companies.jsonl']
    copies = dataset['keys/near_copies.jsonl']
    all_rows = base + extra
    records = {r['id']:r for r in all_rows}
    main, update = ({r['id'] for r in rows} for rows in (base, extra))
    practice = {r['id'] for r in base if r['set']=='practice'}
    ensure(len(records) == len(all_rows) and not main & update, 'record identity')
    ensure(all(set(r)==FIELDS and r['text'].strip() and r['tokens']>0 for r in all_rows), 'record schema')
    ensure(len(practice) == 1242 and {r['set'] for r in base} == {'main only','practice'}
           and {r['set'] for r in extra} == {'update'}, 'split labels')
    ensure({r['source'] for r in all_rows} == SOURCES, 'source inventory')
    ensure({r['source'] for r in dataset['sources.csv']} == SOURCES | {'emails'}, 'licence inventory')
    for src in dataset['sources.csv']:
        k = src['source']
        if k == 'emails':
            continue
        matching = [r for r in base if r['source']==k]
        ensure(src['licence'] and int(src['main_records']) == len(matching)
               and int(src['update_records']) == sum(r['source']==k for r in extra)
               and int(src['main_tokens']) == sum(r['tokens'] for r in matching), 'source totals')
    by_id = {k['id']:k for k in keys}
    ensure(set(by_id)==set(records) and len(by_id)==len(keys), 'one key per record')
    ensure(all(len(k['company_numbers'])==len(set(k['company_numbers'])) and
               set(k['linked_by_same_name'])<=set(k['company_numbers']) and
               not {d['number'] for d in k['doubtful']}&set(k['company_numbers']) for k in keys),
           'link consistency')
    links = {(k['id'], n) for k in keys for n in k['company_numbers']}
    reverse = [(rid,c['company_number']) for c in companies for src,ids in c['records'].items()
               for rid in ids if records[rid]['source']==src]
    ensure(len(reverse)==len(links) and links==set(reverse), 'company links')
    ensure(len({c['company_number'] for c in companies})==len(companies), 'company identity')
    ensure(all(records[rid]['source']==src for c in companies for src,ids in c['records'].items()
               for rid in ids), 'company source')
    base_firms, update_firms = ({n for rid,n in links if rid in ids} for ids in (main,update))
    ensure({c['company_number'] for c in companies if c['in_update_set']}==update_firms,
           'update flags')
    ensure(all(len(set(row['ids']))==len(row['ids'])>=2 and set(row['ids'])<=main
               for row in copies), 'duplicate reference')
    def observed(ids):
        return {normalized(n) for rid in ids for n in raw_names(records[rid]['text'])} - {''}
    def trusted(firms):
        names = set()
        for c in companies:
            if c['company_number'] in firms:
                names.update(normalized(n) for aliases in c['names'].values() for n in aliases)
                if c.get('official_name'):
                    names.add(normalized(c['official_name']))
        return names - {''}
    main_all, upd_all = observed(main), observed(update)
    base_alias, update_alias = trusted(base_firms), trusted(update_firms)
    def long(names):
        return {n for n in names if len(n)>=4}
    main_names, upd_names = long(main_all), long(upd_all)
    shared_labels = (main_all | base_alias) & (upd_all | update_alias)
    def count_issues(ids):
        ks = [by_id[k] for k in ids]
        return dict(named_without_trusted_link=sum(k['suppliers_named']>0 and not k['company_numbers'] for k in ks),
                    no_named_supplier=sum(k['suppliers_named']==0 for k in ks),
                    uncertain=sum(bool(k['doubtful']) for k in ks),
                    partial_multi_awards=sum(k['suppliers_named']>1 and not k['all_linked'] for k in ks),
                    with_name_derived_link=sum(bool(k['linked_by_same_name']) for k in ks))
    ensure(dataset['masks'] and all(row['find'] and row['put'] and row['why']
                                   for row in dataset['masks']), 'mask inputs')
    mask_patterns=[re.compile(r'(?<!\w)'+re.escape(row['find'])+r'(?!\w)',re.I)
                   for row in dataset['masks'] if row['find'].casefold()!=row['put'].casefold()]
    unlinked_names={n for rid in records if by_id[rid]['suppliers_named'] and
                    not by_id[rid]['company_numbers'] for n in raw_names(records[rid]['text'])}
    # Do not clear any pattern based on appearance alone. Link exact notice references
    # to independently stored source URLs. Payment line hits still need a human.
    context = collections.Counter()
    record_hits = collections.defaultdict(set)
    for row in all_rows:
        key = by_id[row['id']]
        for match in CONTACT['phone'].finditer(row['text']):
            before = row['text'][:match.start()].rsplit('\n',1)[-1]
            value = match.group()
            if (row['source']=='find_a_tender' and value in key['source_url']
                    and value in key['draft_id'] and re.fullmatch(r'0\d{5}-20[0-2]\d',value)):
                role = 'notice_identifier_confirmed'
            elif (row['source']=='contracts_finder' and before.startswith('Reference: ')
                  and before[-1:].isalpha()):
                role = 'embedded_in_reference'
            elif row['source']=='payments' and before.startswith('Line texts seen: '):
                role = 'payment_line_needs_review'
            else:
                role = 'unresolved'
            context[role] += 1
            record_hits[role].add(row['id'])
    shared = base_firms & update_firms
    info = dict(inputs_verified=len(INPUTS), main=len(main), practice=len(practice), update=len(update),
                record_keys=len(keys), companies=len(companies), sources=len(SOURCES),
                linked_main_firms=len(base_firms), linked_update_firms=len(update_firms),
                shared_company_ids=len(shared), normalized_overlap=len(main_names & upd_names),
                linked_alias_overlap=len(long(base_alias)&long(update_alias)),
                main_names_to_update_aliases=len(main_names & long(update_alias)),
                update_names_to_main_aliases=len(upd_names & long(base_alias)),
                short_label_overlap=len(shared_labels-long(shared_labels)),
                short_main_labels=sum(len(n)<4 for n in main_all|base_alias),
                short_update_labels=sum(len(n)<4 for n in upd_all|update_alias),
                exact_cross_set_text_overlap=len({r['text'] for r in base}&{r['text'] for r in extra}),
                duplicate_groups=len(copies), duplicate_records=len({i for g in copies for i in g['ids']}),
                practice_crossing_groups=sum(bool(set(r['ids'])&practice and set(r['ids'])-practice)
                                             for r in copies),
                unlinked_name_candidates=len(unlinked_names), main_flags=count_issues(main),
                update_flags=count_issues(update),
                pattern_hits={name:sum(bool(rx.search(r['text'])) for r in all_rows)
                              for name,rx in CONTACT.items()},
                phone_occurrences=dict(context), phone_rows={k:len(v) for k,v in record_hits.items()},
                mask_match_rows=sum(any(rx.search(r['text']) for rx in mask_patterns) for r in all_rows))
    return info


if __name__ == '__main__':
    try:
        p = argparse.ArgumentParser()
        p.add_argument('--inspect', action='store_true')
        if p.parse_args().inspect:
            print(json.dumps(audit(load(get)), sort_keys=True, indent=2))
        else:
            print('No reads requested. See the S2 read-only scope.')
    except AuditError as exc:
        sys.exit('STOP: '+str(exc))
    except Exception as exc:
        sys.exit('STOP: '+type(exc).__name__+' during inspection. No private fields shown.')
