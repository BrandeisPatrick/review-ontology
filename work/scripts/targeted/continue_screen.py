"""Checkpoint 1B. Default to offline verification of the one authorized ledger."""
import argparse
import fcntl
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_first as audit
import screen as s
import sources
from screen import require, digest, encode, Hold

STATUS = s.EVIDENCE / 'continuation.json'
FIRST_TICKET = '518d965315259b2ae2b83ea416ffc4bf14bab3a3096b0cee2b5513754481a753'
LIMIT = 1024
HOLD = 16000 * 100 + LIMIT * 500
INITIAL_COST = 551700


def body(packet):
    return encode(dict(packet, max_tokens=LIMIT, output_config={'effort': 'low'},
                       thinking={'type': 'disabled'}))


def inspect_receipt(receipt):
    result = json.loads(receipt)
    require(result['model'] == s.MODEL and result['type'] == 'message'
            and result['role'] == 'assistant', 'Unexpected model or message')
    u = result['usage']
    a, b = u['input_tokens'], u['output_tokens']
    require(type(a) is int and 0 < a <= s.MAX_INPUT and type(b) is int and 0 < b <= LIMIT,
            'Unexpected usage')
    require(u['service_tier'] == u['speed'] == 'standard' and u['inference_geo'] == 'global'
            and u['cache_creation_input_tokens'] == u['cache_read_input_tokens'] == 0
            and not any((u.get('server_tool_use') or {}).values()), 'Tariff mismatch')
    reason = result.get('stop_reason')
    blocks = result.get('content', [])
    if reason == 'max_tokens':
        outcome = 'cutoff'
    elif (reason == 'end_turn' and blocks and all(x['type'] == 'text' for x in blocks)
          and len(' '.join(x['text'] for x in blocks).split()) >= 12):
        outcome = 'complete'
    else:
        outcome = 'stop'
    return dict(event=outcome, input_tokens=a, output_tokens=b, nano_usd=a*100 + b*500,
                receipt_sha256=digest(receipt), http=200)


def slot(index, attempt, packets):
    require(1 <= index < len(s.IDS) and attempt in (1, 2), 'Invalid slot')
    key = s.IDS[index]
    return dict(stage='continuation', id=key, attempt=attempt, model=s.MODEL,
                request_sha256=digest(body(packets[key])))


def filename(task, suffix):
    return f"v2.{task['id']}.{task['attempt']}.{suffix}"


def replay(rows, packets, read, files):
    """Verify every reservation and receipt in order. No skipping on a failed check."""
    require(len(rows) % 2 == 0 and len(rows) <= 22, 'Unresolved delivery or excess attempts')
    index, attempt, paid, expected = 1, 2, INITIAL_COST, set()
    for start in range(0, len(rows), 2):
        task = slot(index, attempt, packets)
        opening, closing = rows[start:start+2]
        require(all(row.get(k) == v for row in (opening, closing) for k, v in task.items()),
                'Attempt mismatch')
        require(opening['event'] == 'reserve' and opening['hold'] == HOLD and paid + HOLD <= s.CAP,
                'Reservation mismatch')
        require(closing['event'] in ('complete', 'cutoff'), 'Unresolved or invalid response')
        expected.update(filename(task, part) for part in ('request', 'receipt'))
        require(read(filename(task, 'request')) == body(packets[task['id']]), 'Request mismatch')
        verified = inspect_receipt(read(filename(task, 'receipt')))
        require(all(closing[k] == v for k, v in verified.items()), 'Receipt mismatch')
        paid += verified['nano_usd']
        if verified['event'] == 'complete':
            index, attempt = index + 1, 1
        else:
            require(attempt == 1, 'Second cutoff. Pause.')
            attempt = 2
    require(expected == files, 'Missing file or delivery outside the ledger')
    if index == len(s.IDS):
        return None, paid
    require(paid + HOLD <= s.CAP, 'Cost limit')
    return slot(index, attempt, packets), paid


def unique_ids(receipts):
    seen = set()
    for raw in receipts:
        value = json.loads(raw)['id']
        require(isinstance(value, str) and value and value not in seen, 'Response identity missing or reused')
        seen.add(value)


def checked_state():
    packets = s.packets()
    original = s.TICKET.read_bytes()
    require(digest(original) == FIRST_TICKET, 'Prior dispatch record changed')
    ticket = json.loads(original)
    require(digest((s.PRIVATE / 'identity').read_bytes()) == ticket['ledger_identity'],
            'Private run mismatch')
    require(not (s.PRIVATE / 'open').exists(), 'Original dispatch must remain closed')
    first = {key+'.count.json' for key in s.IDS} | {key+'.send.json' for key in s.IDS[:2]}
    require({p.name for mask in ('*.count.json', '*.send.json') for p in s.PRIVATE.glob(mask)}
            == first, 'Original receipt set differs')
    lines = s.LEDGER.read_bytes().splitlines(keepends=True)
    require(lines and all(x.endswith(b'\n') for x in lines), 'Incomplete ledger')
    def read(name):
        return (s.PRIVATE / name).read_bytes()
    require(audit.audit_first(b''.join(lines[:19]), ticket, packets,
            lambda k, stage: read(f'{k}.{stage}.json')) == INITIAL_COST, 'First cost changed')
    rows = [json.loads(line) for line in lines[19:]]
    task, paid = replay(rows, packets, read, {p.name for p in s.PRIVATE.glob('v2.*')})
    unique_ids([read(key+'.send.json') for key in s.IDS[:2]] +
               [read(filename(row, 'receipt')) for row in rows[::2]])
    return task, paid, packets


def exclusive_write(name, content):
    with (s.PRIVATE / name).open('xb') as f:
        f.write(content)
        f.flush()
        os.fsync(f.fileno())


def send_one(task, raw, key):
    require(digest(raw) == task['request_sha256'], 'Payload drift')
    client = urllib.request.build_opener(s.NoRedirect,
            urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    headers = {'x-api-key': key, 'anthropic-version': '2023-06-01',
               'Content-Type': 'application/json', 'Accept': 'application/json'}
    request = urllib.request.Request(s.API, headers=headers, data=raw, method='POST')
    exclusive_write(filename(task, 'request'), raw)
    s.write_row(dict(task, event='reserve', hold=HOLD))
    start = time.monotonic()
    try:
        with client.open(request, timeout=75) as response:
            require(response.status == 200, 'Unexpected status')
            receipt = response.read(131072)
        exclusive_write(filename(task, 'receipt'), receipt)
        settlement = inspect_receipt(receipt)
    except Exception as exc:
        if isinstance(exc, urllib.error.HTTPError):
            try:
                exclusive_write(filename(task, 'http-error'), exc.read(131072))
            except Exception:
                pass  # The open reservation still blocks progress.
        s.write_row(dict(task, event='unresolved', http=getattr(exc, 'code', None),
                         error=type(exc).__name__, seconds=round(time.monotonic()-start, 3)))
        raise Hold('Do not resend. Verify delivery, response and billing privately.') from None
    s.write_row(dict(task, **settlement, seconds=round(time.monotonic()-start, 3)))
    print(task['id'], task['attempt'], settlement['event'], settlement['nano_usd'], 'nano-USD', flush=True)


def check_ticket():
    ticket = json.loads(STATUS.read_bytes())
    require(ticket['status'] == 'armed' and ticket['nano_usd_cap'] == s.CAP == 50_000_000
            and ticket['model'] == s.MODEL and ticket['first_ledger'] == audit.FIRST_HASH,
            'Continuation not armed')
    paths = [Path(x.__file__) for x in (audit, sources, s)] + [Path(__file__)]
    require(ticket['scripts'] == {p.name: digest(p.read_bytes()) for p in paths},
            'Changed runner')
    page = sources.ROOT / 'checkpoints/01-truncation.md'
    require(ticket['amendment'] == digest(page.read_bytes()), 'Exception changed')
    require((s.PRIVATE / 'paused').is_file() and not (s.PRIVATE / 'closed').exists(),
            'Run not available')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', nargs='?', choices=['verify', 'send-one'], default='verify')
    parser.add_argument('--expect', help='Specific paper and attempt after private review, e.g. paper:1')
    args = parser.parse_args()
    os.umask(0o077)
    with s.LEDGER.open('rb') as log:
        fcntl.flock(log, fcntl.LOCK_EX | fcntl.LOCK_NB)
        task, paid, packets = checked_state()
        if args.mode == 'send-one':
            require(task, 'All screens complete')
            require(args.expect == f"{task['id']}:{task['attempt']}", 'Unexpected next attempt')
            check_ticket()
            key = os.getenv('ANT_KEY')
            require(key, 'Account unavailable')
            send_one(task, body(packets[task['id']]), key)
            task, paid, _ = checked_state()
            if task is None:
                (s.PRIVATE / 'paused').rename(s.PRIVATE / 'closed')
        print('Verified cost USD', format(paid/1e9, '.7f'),
              'next', (task['id'], task['attempt']) if task else 'none')


if __name__ == '__main__':
    try:
        main()
    except Hold as exc:
        sys.exit('PAUSE ' + str(exc))
    except Exception:
        sys.exit('PAUSE. Verify all prior ledger entries and receipts. Do not resend.')
