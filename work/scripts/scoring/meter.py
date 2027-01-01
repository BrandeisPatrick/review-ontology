"""Replay only the first-round #2(a,b) attempt ledger on supplied metadata.

No credentials, model, network, storage, retry, runtime budget control or
authorization. Global standard Haiku 5.5 list price as of January 1, 2027.
All money is in integer billionths of a US dollar. Keep all inputs private.
"""
from dataclasses import astuple, dataclass, replace
from hashlib import sha256
import json

from conditions import check, identifier
from payloads import audit as check_projection
from receipts import Delivery, Judgment, prepare, _hash, reconcile as trial_summary

SCREENING = 2_023_900
PRACTICE = 50_000_000_000
INPUT, OUTPUT, THRESHOLD, MULTIPLIER = 100, 500, 100_000, 5


def natural(n):
    return type(n) is int and n >= 0


def price(inputs, outputs):
    check(natural(inputs) and natural(outputs), 'invalid token count')
    return (INPUT * inputs + OUTPUT * outputs) * (MULTIPLIER if inputs > THRESHOLD else 1)


@dataclass(frozen=True, repr=False)
class Reserve:
    ticket: str
    body_hash: str
    input_bound: int


@dataclass(frozen=True, repr=False)
class Close:
    ticket: str
    receipt: str       # unique provider ID or evidence ID for a verified free failure
    state: str         # complete, cutoff, charged_failure, free_failure
    inputs: int
    outputs: int
    nano_usd: int
    elapsed_ns: int
    reply_hash: str | None = None  # content digest for complete or truncated replies


def ledger_id(events, *, expected_manifest, expected_view, previous_receipts,
              previous_tickets, prior_nano, other_held_nano):
    """For independent sealing of the full ordered prefix and fixed cost context."""
    check(natural(prior_nano) and prior_nano >= SCREENING and natural(other_held_nano),
          'incomplete opening balance')
    check(_hash(expected_manifest) and _hash(expected_view), 'invalid archival binding')
    check(type(previous_receipts) is frozenset and all(map(identifier, previous_receipts))
          and type(previous_tickets) is frozenset and all(map(_hash, previous_tickets)),
          'invalid historical evidence register')
    rows = []
    for e in events:
        check(type(e) in (Reserve, Close), 'invalid meter event')
        row = astuple(e)
        check(all(v is None or type(v) in (str,int) for v in row), 'invalid meter field')
        rows.append((type(e).__name__, row))
    profile = ('haiku-5-5-global-20270101', INPUT, OUTPUT, THRESHOLD, MULTIPLIER,
               SCREENING, PRACTICE)
    prefix = ('challenge-meter-v1', profile, expected_manifest, expected_view, prior_nano,
              other_held_nano, sorted(previous_receipts), sorted(previous_tickets), rows)
    return sha256(json.dumps(prefix, separators=(',', ':')).encode('ascii')).hexdigest()


def _replay(items, accounts, plan, view, events, deliveries, *, expected_manifest,
              expected_view, expected_ledger, previous_receipts, previous_tickets,
              prior_nano, other_held_nano, revision, practice, main, copies):
    """Check original sequence, charged failures, open holds and delivery identity.

    prior_nano includes all settled practice charges outside this prefix, with
    screening included once. Keep concurrent external holds separate. Use only
    verified upper bounds for reservations and standard uncached usage. Unknown
    charges stay open. The independent raw meter must establish those inputs.
    """
    items, accounts, events = tuple(items), tuple(accounts), tuple(events)
    source = dict(revision=revision, practice=practice, main=main, copies=tuple(copies))
    projected = check_projection(items, accounts, plan, view, expected_view=expected_view,
                                 expected_manifest=expected_manifest, **source)
    manifest = prepare(items, accounts, plan, **source)
    snapshot = ledger_id(events, expected_manifest=expected_manifest,
                         expected_view=expected_view, previous_receipts=previous_receipts,
                         previous_tickets=previous_tickets, prior_nano=prior_nano,
                         other_held_nano=other_held_nano)
    check(_hash(expected_ledger) and expected_ledger == snapshot, 'attempt history changed')
    receipts = set(previous_receipts)
    bodies = {s.ticket: s.body_hash for s in manifest.slots}
    check(previous_tickets.isdisjoint(bodies), 'history overlaps current run')
    seen, pending, completed, quarantine = set(), {}, {}, set()
    counts = dict(complete=0, cutoff=0, charged_failure=0, free_failure=0)
    spent = held = exceeded = elapsed = inputs = outputs = 0
    opening = prior_nano + other_held_nano
    peak = opening
    for e in events:
        check(_hash(e.ticket) and e.ticket in bodies, 'unplanned attempt')
        if type(e) is Reserve:
            check(e.ticket not in seen, 'attempt repeated')
            check(e.body_hash == bodies[e.ticket] and natural(e.input_bound)
                  and e.input_bound > 0, 'invalid reservation')
            seen.add(e.ticket)
            hold = price(e.input_bound, view.max_output)
            pending[e.ticket] = (e.input_bound, hold)
            held += hold
        else:
            check(e.ticket in pending, 'unmatched or duplicate outcome')
            check(identifier(e.receipt) and e.receipt not in receipts,
                  'absent or reused evidence')
            receipts.add(e.receipt)
            check(e.state in counts and natural(e.elapsed_ns) and natural(e.nano_usd)
                  and e.nano_usd == price(e.inputs, e.outputs), 'inconsistent settlement')
            check((e.state == 'free_failure') == (e.nano_usd == 0)
                  and (e.state == 'free_failure' or e.inputs > 0), 'unverified failure cost')
            if e.state in ('complete', 'cutoff'):
                check(_hash(e.reply_hash) and e.outputs > 0, 'missing response content')
            else:
                check(e.reply_hash is None, 'unexpected failure content')
            bound, hold = pending.pop(e.ticket)
            breach = e.inputs > bound or e.outputs > view.max_output
            exceeded += breach
            held -= hold
            spent += e.nano_usd
            elapsed += e.elapsed_ns
            inputs += e.inputs
            outputs += e.outputs
            counts[e.state] += 1
            if e.state == 'complete':
                completed[e.ticket] = e
                if breach:
                    quarantine.add(e.ticket)
        peak = max(peak, opening + spent + held)
    received = set()
    for d in deliveries:
        check(type(d) is Delivery and _hash(d.ticket) and d.ticket in completed
              and d.ticket not in received, 'delivery without unique completion')
        row = completed[d.ticket]
        check(d.fresh is True and (d.receipt, d.reply_hash, d.body_hash)
              == (row.receipt, row.reply_hash, bodies[d.ticket]), 'meter and reply differ')
        received.add(d.ticket)
    totals = dict(**counts, planned=len(bodies), unattempted=len(bodies)-len(seen),
                  open_attempts=len(pending), unmatched_completions=len(completed)-len(received),
                  quarantined_completions=len(quarantine),
                  quarantined_deliveries=len(received & quarantine),
                  matched_within_bounds=len(received - quarantine),
                  settled_inputs=inputs, settled_outputs=outputs, settled_ns=elapsed,
                  settled_nano=spent, open_hold_nano=held, practice_spent_nano=prior_nano+spent,
                  practice_with_holds_nano=opening+spent+held, peak_nano=peak,
                  over_practice_limit=peak>PRACTICE, bound_violations=exceeded,
                  duplicate_question_texts=projected['duplicate_question_texts'],
                  duplicate_payloads=projected['duplicate_payloads'])
    return totals, frozenset(quarantine), {s.ticket:s.item for s in manifest.slots}


def reconcile(items, accounts, plan, view, events, deliveries, **context):
    """Return aggregate accounting facts only. No verdict or eligible ticket list."""
    return _replay(items, accounts, plan, view, events, deliveries, **context)[0]


def check_trials(items, accounts, plan, view, events, deliveries, judgments,
                 verifications, searches, *, previous_reviews, expected_manifest,
                 previous_receipts, revision, practice, main, copies, **cost_context):
    """Join this exact meter to the first-round receipts inside the private validator.

    Preserve billed outliers as ungraded deliveries. Never edit the original
    judgments or replace an invalid trial. Raw receipts still require review.
    """
    items, accounts, deliveries = tuple(items), tuple(accounts), tuple(deliveries)
    shared = dict(revision=revision, practice=practice, main=main, copies=tuple(copies),
                  expected_manifest=expected_manifest, previous_receipts=previous_receipts)
    totals, withheld, item_ids = _replay(items, accounts, plan, view, events, deliveries,
                                         **shared, **cost_context)
    checked = []
    originals = {}
    excluded = 0
    for grade in judgments:
        check(type(grade) is Judgment and _hash(grade.ticket)
              and (grade.correct is None or type(grade.correct) is bool), 'invalid grade')
        # Preserve the consistency rule even if one or both votes will be withheld.
        check(grade.ticket in item_ids and _hash(grade.reply_hash), 'invalid grade binding')
        if grade.correct is not None:
            key = item_ids[grade.ticket], grade.reply_hash
            check(originals.setdefault(key, grade.correct) is grade.correct,
                  'conflicting original grades for the same item and reply')
        if grade.ticket in withheld and grade.correct is not None:
            grade = replace(grade, correct=None)
            excluded += 1
        checked.append(grade)
    # Match receipt IDs, reply digests and uniqueness even for withheld grades.
    # Preserve source checks, unresolved conditions and any confirmed failures.
    result = trial_summary(items, accounts, verifications, searches, plan, deliveries, checked,
                           previous_reviews=previous_reviews, expected_digest=expected_manifest,
                           previous_receipts=previous_receipts, revision=revision,
                           practice=practice, main=main, copies=shared['copies'])
    trials = result['trials']
    check(trials['required_slots'] == totals['planned']
          and trials['delivered_without_grade'] >= totals['quarantined_deliveries']
          and trials['missing_deliveries'] + totals['matched_within_bounds']
          + totals['quarantined_deliveries'] == totals['planned'], 'inconsistent trial totals')
    return dict(meter=totals, withheld_grades=excluded, **result)
