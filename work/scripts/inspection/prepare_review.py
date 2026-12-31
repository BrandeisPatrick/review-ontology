"""Generate the S2 human checklist only on the authorized owner's project machine.

No data changes or uploads. Print counts only. This does not adjudicate privacy.
"""
import argparse
import collections
import hashlib
import html
import json
import os
from pathlib import Path
import re
import stat
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import records as m

# Sorting convenience only. An organization word never clears a name.
ORG_WORD = re.compile(r'\b(?:Ltd|Limited|LLP|plc|cic|Council|Trust|University|Foundation|College|'
                      r'Association|School|Hospital|NHS|Authority|Academy)\b', re.I)
VERSION = 'S2-' + m.REVISION[:8] + '-02'
OUT = 'private-check.html'


def collect(data):
    keys = {x['id']: x for x in data['keys/record_keys.jsonl']}
    names = collections.defaultdict(set)
    contacts = []
    doubtful = set()
    award_prefixes = set()
    for row in data['records.jsonl'] + data['update_records.jsonl']:
        key = keys[row['id']]
        text = row['text']
        award = row['source'] in {'contracts_finder','find_a_tender'}
        if award:
            # In the curated format each award line contains one supplier, then
            # a comma and an address. Never send address fields to the checklist.
            lines = re.findall(r'(?mi)^Awarded to: ([^\r\n]*)', text)
            found = {line.partition(',')[0].strip() for line in lines} - {''}
            award_prefixes.update(found)
            if key['suppliers_named'] or found:
                m.ensure(all(x.partition(',')[0].strip() and ',' in x for x in lines)
                         and found == m.raw_names(text), 'ambiguous award structure')
        else:
            found = m.raw_names(text)
        m.ensure(len(found) >= key['suppliers_named'], 'incomplete name extraction')
        if key['doubtful']:
            doubtful.update(found)
        for value in found:
            if key['suppliers_named'] and not key['company_numbers']:
                names[value].add('unlinked')
            if key['suppliers_named'] > 1 and not key['all_linked']:
                names[value].add('partial award')
        snippets = []
        for match in m.CONTACT['phone'].finditer(text):
            v = match.group()
            if (row['source'] == 'find_a_tender' and v in key['source_url']
                    and v in key['draft_id'] and re.fullmatch(r'0\d{5}-20[0-2]\d', v)):
                continue
            # Show only a small amount of context on the same line, never a full key.
            a, b = match.span()
            left = text[max(0, a-32):a].split('\n')[-1]
            right = text[b:b+32].split('\n')[0]
            snippets.append((left, v, right))
        if snippets:
            contacts.append((row['source'], snippets))
    for value in names.keys() & award_prefixes:
        names[value].add('award prefix only')
    m.ensure(doubtful <= names.keys(), 'additional doubtful labels need review')
    priority = sorted(names, key=lambda n:(bool(ORG_WORD.search(n)), n.casefold(), n))
    return contacts, [(name, ', '.join(sorted(names[name]))) for name in priority]


def render(contacts, names):
    def safe(text):
        return html.escape(text, quote=True)

    def row(code, detail, reason):
        return (f'<tr data-id="{code}"><th scope="row">{code}</th>'
                f'<td><div class="value">{detail}</div><small>{safe(reason)}</small></td>'
                f'<td><select aria-label="Review {code}">'
                '<option value="">Pending</option><option value="clear">Clear</option>'
                '<option value="mask">Mask</option><option value="check">Unsure</option>'
                '</select></td></tr>')

    sections = []
    for source,hits in contacts:
        for a,v,b in hits:
            snippet = '…'+safe(a)+'<mark>'+safe(v)+'</mark>'+safe(b)+'…'
            sections.append(row(f'P{len(sections)+1:02}', snippet, source.replace('_',' ')+' · possible contact'))
    for i,(name,reason) in enumerate(names,1):
        label = 'organization word' if ORG_WORD.search(name) else 'no organization keyword'
        sections.append(row(f'N{i:03}',safe(name),reason+' · '+label))
    body = Path(__file__).with_name('review-template.html').read_text()
    m.ensure(body.count('<!--PRIVATE_ROWS-->') == 1 and len(sections)>0, 'template or input')
    rows = '\n'.join(sections)
    fingerprint = hashlib.sha256(rows.encode('utf-8')).hexdigest()[:16]
    return body.replace('S2_VERSION', VERSION+'-'+fingerprint).replace('<!--PRIVATE_ROWS-->', rows)


def save_local(root, content):
    # Only a normal non-symlink .git directory is supported. Never fall back into the worktree.
    git = root/'.git'
    m.ensure(git.is_dir() and not git.is_symlink(), 'private git directory required')
    folder = git/'owner-review'
    folder.mkdir(mode=0o700, exist_ok=True)
    m.ensure(not folder.is_symlink() and folder.is_dir() and folder.stat().st_uid == os.getuid()
             and (stat.S_IMODE(folder.stat().st_mode) & 0o077) == 0, 'folder permissions')
    p = folder/OUT
    content = content.encode('utf-8')
    if p.exists():
        m.ensure(not p.is_symlink() and p.is_file() and p.stat().st_uid == os.getuid()
                 and p.stat().st_nlink == 1 and stat.S_IMODE(p.stat().st_mode) == 0o600
                 and p.read_bytes() == content, 'different checklist exists, preserve and stop')
    else:
        fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, 'wb') as out:
            out.write(content)
    m.ensure(p.read_bytes() == content, 'checklist readback')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--prepare-private-review', action='store_true')
    if not parser.parse_args().prepare_private_review:
        print('No read or write requested.')
        return
    os.umask(0o077)
    data = m.load(m.get)
    summary = m.audit(data)
    m.ensure(summary == json.loads((m.ROOT/'work/inspection/summary.json').read_text()),
             'source summary changed')
    contacts, names = collect(data)
    m.ensure(len(contacts)==2 and sum(len(snippets) for _,snippets in contacts)==4
             and len(names)==321 and sum('unlinked' in x[1] for x in names)==209,
             'review coverage changed')
    save_local(m.ROOT, render(contacts,names))
    print('Prepared an owner-only checklist. Contact records',len(contacts),
          'matches',sum(len(hits) for _,hits in contacts),'name rows',len(names),
          'award prefixes',sum('award prefix' in reason for _,reason in names))
    print('No decisions, data mutations, provider calls or uploads.')


if __name__ == '__main__':
    try:
        main()
    except m.AuditError as exc:
        sys.exit('STOP: '+str(exc))
    except Exception as exc:
        sys.exit('STOP: '+type(exc).__name__+' during preparation. No private fields shown.')
