"""Read-only cross-check of the final private ledger and public accounting."""
import json
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import continue_screen as runner
from screen import digest, require, Hold, LEDGER, PRIVATE, EVIDENCE


def verify():
    state = json.loads(runner.STATUS.read_bytes())
    require(state['status'] == 'closed' and (PRIVATE / 'closed').is_file()
            and not (PRIVATE / 'paused').exists(), 'Unexpected state')
    for filename, sha in state['scripts'].items():
        require(digest(Path(__file__).with_name(filename).read_bytes()) == sha, 'Script changed')
    task, cost, _ = runner.checked_state()
    require(task is None, 'Unfinished series')
    log = LEDGER.read_bytes()
    rows = [json.loads(r) for r in log.splitlines()]
    paid = [r for r in rows if r['stage'] != 'count' and r.get('http') == 200]
    amount = sum(r['input_tokens']*100 + r['output_tokens']*500 for r in paid)
    elapsed = sum(Decimal(str(r['seconds'])) for r in paid)
    expected = dict(accepted=len(paid), complete=sum(r['event'] in ('success','complete') for r in paid),
                    cutoff=sum(r['event'] in ('settled_truncation','cutoff') for r in paid),
                    unresolved_delivery=0, input_tokens=sum(r['input_tokens'] for r in paid),
                    output_tokens=sum(r['output_tokens'] for r in paid), settled_nano_usd=amount,
                    call_seconds=float(elapsed), ledger_bytes=len(log), ledger_sha256=digest(log))
    require(expected == state['result'] and cost == amount, 'Ledger and public totals differ')
    report = (EVIDENCE/'README.md').read_text().split('### Closed receipts')[1]
    table = [line.split('|')[1:-1] for line in report.splitlines() if line.startswith('|')][2:-1]
    require(len(table) == len(paid), 'Table length mismatch')
    for line, row in zip(table, paid):
        amounts = [Decimal(cell.strip().removeprefix('$')) for cell in line[3:]]
        require(amounts == [row['input_tokens'], row['output_tokens'], Decimal(str(row['seconds'])),
                            Decimal(row['nano_usd'])/10**9], 'Table entry mismatch')
    print('Closed ledger and public receipts verified:', len(paid), 'calls,', elapsed, 'seconds,',
          amount, 'nano-USD.')


if __name__ == '__main__':
    try:
        verify()
    except (Hold, OSError, KeyError, ValueError, ArithmeticError, TypeError, IndexError):
        sys.exit('PAUSE. Records missing or inconsistent. Do not resend.')
