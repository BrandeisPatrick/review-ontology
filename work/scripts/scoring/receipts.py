"""Offline planning and reconciliation of a *first* challenge round.

No storage, prompts, provider or dispatch code. All identifiers are private.
The caller verifies actual source files, raw requests, settings and original
provider receipts separately. These functions cannot authenticate a ledger.
"""
from collections import Counter
from dataclasses import dataclass, field
from hashlib import sha256
import json
import re

from conditions import SLOTS, Trial, audit, check, identifier, inventory, roster_id
from omissions import _checked_searches
from proofs import inspect


def _digest(data):
    return sha256(json.dumps(data, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def _hash(value):
    return isinstance(value, str) and re.fullmatch('[0-9a-f]{64}', value) is not None


@dataclass(frozen=True, repr=False)
class Request:
    item: str
    omitted: str | None
    evidence: tuple[str, ...]       # IDs only, in the order submitted.
    question_hash: str              # Derived from the original request text.
    body_hash: str                  # Exact provider payload, including model configuration.


@dataclass(frozen=True, repr=False)
class Plan:
    roster: str
    allocation: str
    run: str
    settings_hash: str              # Provider, model, version, template, generation settings.
    order: tuple[str, ...]          # All main record IDs in frozen source order.
    requests: tuple[Request, ...]


@dataclass(frozen=True, repr=False)
class Slot:
    item: str
    omitted: str | None
    index: int
    body_hash: str
    ticket: str


@dataclass(frozen=True, repr=False)
class Manifest:
    digest: str
    slots: tuple[Slot, ...] = field(repr=False)


@dataclass(frozen=True, repr=False)
class Delivery:
    ticket: str
    body_hash: str                  # Actual bytes, obtained from the independent meter.
    receipt: str                    # Unique provider reply.
    reply_hash: str                 # Equal replies across fresh calls are possible.
    fresh: bool


@dataclass(frozen=True, repr=False)
class Judgment:
    ticket: str
    receipt: str
    reply_hash: str
    correct: bool | None


def prepare(items, accounts, plan, *, revision, practice, main, copies):
    """Create private slot identities. Store the digest independently before use."""
    items, accounts = tuple(items), tuple(accounts)
    check(isinstance(plan, Plan) and identifier(plan.run) and _hash(plan.settings_hash)
          and isinstance(plan.order, tuple) and isinstance(plan.requests, tuple),
          'invalid trial plan')
    check(roster_id(items) == plan.roster, 'roster changed')
    # Validate proof shape and source membership before building any ticket.
    # The intentionally absent reviews give no eligibility finding.
    inspect(items, accounts, (), revision=revision, practice=practice, main=main,
            copies=copies, expected_roster=plan.roster, expected_allocation=plan.allocation)
    frozen = plan.allocation
    check(len(plan.order) == len(main) and frozenset(plan.order) == main,
          'wrong ordered inventory')
    order = {v: i for i, v in enumerate(plan.order)}
    required = {(q, c) for q, conditions in inventory(items).items() for c in conditions}
    proofs = {i.item: i.omit for i in items}
    questions, rows = {}, []
    for request in plan.requests:
        check(isinstance(request, Request) and identifier(request.item)
              and (request.omitted is None or identifier(request.omitted))
              and _hash(request.question_hash) and _hash(request.body_hash),
              'malformed request')
        q, omitted = request.item, request.omitted
        check((q, omitted) in required, 'duplicate or unplanned condition')
        required.remove((q, omitted))
        check(questions.setdefault(q, request.question_hash) == request.question_hash,
              'question changed across conditions')
        check(all(record in main for record in proofs[q]), 'unknown proof record')
        expected = () if omitted is None else tuple(sorted(
            (r for r in proofs[q] if r != omitted), key=order.__getitem__))
        check(request.evidence == expected, 'wrong remaining evidence or order')
        rows.append((q, omitted, request.evidence, request.question_hash, request.body_hash))
    check(not required, 'missing planned conditions')
    # An identical body for different conditions on one item would erase a contrast.
    check(len({(row[0], row[-1]) for row in rows}) == len(rows),
          'indistinguishable conditions')
    # Identical wire bytes cannot stand for different question or evidence inputs.
    bodies = {}
    for _, _, evidence, question, body in rows:
        check(bodies.setdefault(body, (question, evidence)) == (question, evidence),
              'one payload represents different inputs')
    rows.sort(key=lambda row: (row[0], row[1] is not None, row[1]))
    seal = _digest(('first-round-v1', plan.roster, frozen, plan.run,
                    plan.settings_hash, plan.order, rows, SLOTS))
    slots = tuple(Slot(q, removed, k, body, _digest((seal, q, removed, k)))
                  for q, removed, _, _, body in rows for k in SLOTS)
    return Manifest(seal, slots)


def reconcile(items, accounts, verifications, searches, plan, deliveries, judgments, *,
              revision, practice, main, copies, expected_digest,
              previous_receipts, previous_reviews):
    """Aggregate the known findings without suppressing missing or conflicting evidence.

    This accepts completed deliveries only. Timeouts, open reservations, failures
    and all costs must also be reconciled in the separate attempt ledger.
    """
    items, accounts, copies = tuple(items), tuple(accounts), tuple(copies)
    source = dict(revision=revision, practice=practice, main=main, copies=copies)
    manifest = prepare(items, accounts, plan, **source)
    check(manifest.digest == expected_digest, 'wrong archived trial manifest')
    evidence, multiple = _checked_searches(items, accounts, verifications, searches, **source,
                         expected_roster=plan.roster, expected_allocation=plan.allocation,
                         previous_reviews=previous_reviews)
    check(isinstance(previous_receipts, frozenset) and all(map(identifier, previous_receipts)),
          'invalid earlier receipt register')
    used = set(previous_receipts)
    slots = {s.ticket: s for s in manifest.slots}
    received, grades = {}, {}
    for d in deliveries:
        check(isinstance(d, Delivery) and _hash(d.ticket) and d.ticket in slots
              and d.ticket not in received, 'unknown or repeated delivery ticket')
        check(identifier(d.receipt) and d.receipt not in used, 'missing or reused receipt')
        check(d.body_hash == slots[d.ticket].body_hash and _hash(d.reply_hash)
              and d.fresh is True, 'unverified delivery')
        received[d.ticket] = d
        used.add(d.receipt)
    for j in judgments:
        check(isinstance(j, Judgment) and _hash(j.ticket) and j.ticket in received
              and j.ticket not in grades, 'unmatched or repeated judgment')
        d = received[j.ticket]
        check((j.receipt, j.reply_hash) == (d.receipt, d.reply_hash)
              and (j.correct is None or type(j.correct) is bool), 'unverified grade')
        grades[j.ticket] = j.correct
    # A reply-content digest must exclude response IDs and usage metadata.
    # Disagreement needs review, never an automatic override or a pooled grade.
    trials, known = [], {}
    for ticket, d in received.items():
        s = slots[ticket]
        grade = grades.get(ticket)
        if grade is not None:
            key = s.item, d.reply_hash
            check(known.setdefault(key, grade) is grade,
                  'conflicting grades for the same item and reply')
        trials.append(Trial(s.item, s.omitted, s.index, d.receipt, d.fresh, grade))
    tested = audit(items, trials, expected_roster=plan.roster)
    counts = tested.counts()
    # Trial-only totals retain their original scope. Replacement is the union
    # of shortcut/omission, no-record and verified multi-row failures.
    trials_failed = {q for q, row in tested.by_item.items() if row.replace}
    replacements = trials_failed | multiple
    # Decompose the three linked causes, without changing the original trial
    # trigger. One omission condition must independently reach two positives.
    positive = Counter((t.item, t.omitted) for t in trials
                       if t.omitted is not None and t.correct is True)
    omission = {q for (q, _), n in positive.items() if n >= 2}
    single = {i.item for i in items if i.shortcut is True}
    linked = {i.item for i in items if i.omit}
    unaided = {q for q in linked if tested.by_item[q].failed_no_records}
    open_omission = {q for q in linked if tested.by_item[q].open_omissions}
    check(omission | single == {q for q,row in tested.by_item.items()
                               if row.failed_omission_or_shortcut}
          and len(single) == evidence['items_with_single_proof'],
          'inconsistent linked cause accounting')
    reasons = dict(original_linked=len(linked), omission_positive=len(omission),
                   omission_conditions_positive=sum(n >= 2 for n in positive.values()),
                   open_omission_items=len(open_omission),
                   omission_positive_with_open_slots=len(omission & open_omission),
                   single_record=len(single), multi_record=len(multiple),
                   omission_and_single=len(omission & single),
                   omission_and_multi=len(omission & multiple),
                   single_and_multi=len(single & multiple),
                   all_three=len(omission & single & multiple),
                   any_linked_cause=len(omission | single | multiple),
                   no_record_positive=len(unaided),
                   no_record_and_linked_cause=len(unaided & (omission | single | multiple)))
    counts['missing_deliveries'] = len(slots) - len(received)
    counts['delivered_without_grade'] = sum(grades.get(k) is None for k in received)
    check(counts['unresolved_slots'] ==
          counts['missing_deliveries'] + counts['delivered_without_grade'],
          'trial accounting mismatch')
    # A negative recipe trigger is never an eligibility statement.
    open_sources = any(evidence[k] for k in (
        'open_linked_source_items', 'missing_verifications', 'incomplete_answer_checks',
        'unverified_link_support', 'unchecked_supplier_scope',
        'items_with_unchecked_indexed_copies', 'unresolved_alternate_proofs'))
    unique_bodies = len({r.body_hash for r in plan.requests})
    duplicated = len(plan.requests) - unique_bodies
    # Each answerable item has exactly one no-record request. Check identical
    # question content even when wrappers differ. Absent-fact items have no slot.
    questions = [r.question_hash for r in plan.requests if r.omitted is None]
    repeats = len(questions) - len(set(questions))
    incomplete = bool(open_sources or counts['unresolved_items'] or duplicated or repeats)
    source_failures = any(evidence[k] for k in (
        'failed_answer_checks', 'suppliers_across_splits', 'hidden_suppliers_over_two',
        'items_with_single_proof', 'items_with_multi_record_proof'))
    # A confirmed threshold stays confirmed. Missing no-record attempts alone
    # do not change the result for part (a). This is not a replacement decision.
    combined = True if counts['rewrite_required'] is True else (
        None if open_sources or duplicated or repeats else counts['rewrite_required'])
    return {'sources': evidence, 'trials': counts, 'linked_causes': reasons,
            'review': {'distinct_replacements': len(replacements),
                       'additional_multi_record_replacements': len(multiple - trials_failed),
                       'overlapping_multi_record_replacements': len(multiple & trials_failed),
                       'incomplete_or_unresolved': incomplete,
                       'known_source_failures': source_failures,
                       'duplicate_request_bodies': duplicated,
                       'duplicate_answerable_questions': repeats,
                       'support_below_150': evidence['current_support_below_150'],
                       'linked_suppliers_below_50': evidence['current_linked_suppliers_below_50'],
                       'rewrite_with_source_checks': combined}}
