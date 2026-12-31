"""Private validator support, no study I/O or decisions. Use opaque IDs only.

The future independent validator must establish any factual assertions from
original proofs. These checks detect incomplete or inconsistent accounts.
They cannot prove that the submitted supplier or evidence inventory is true.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import json

from conditions import LINKS, check, identifier, roster_id


@dataclass(frozen=True, repr=False)
class Account:
    item: str
    suppliers: frozenset[str] | None  # None = unknown. Empty = checked supplier-free.
    support: frozenset[str] | None  # Trusted supporting suppliers for linked items.
    records: frozenset[str]         # Fixed positive proof and omission targets.
    key_digest: str                 # Independently sealed question, answer and proof.


@dataclass(frozen=True, repr=False)
class Verification:
    item: str
    size: str                      # 'practice' or 'main'
    key_digest: str
    allocation: str                # Archived before validation. Never backfill from current state.
    same_answer: bool | None       # Checked against the same fixed answer at this size.
    absence_program: bool | None = None
    absence_helper: bool | None = None
    # For a linked item check the whole available size, including unindexed copies.
    alternate_survives: bool | None = None
    # Which known near copies were inspected for this specific proof?
    inspected: frozenset[str] = frozenset()


def _ids(values):
    check(isinstance(values,frozenset) and all(identifier(x) for x in values),
          'invalid identifier set')
    return sorted(values)


def _one_per_item(items, accounts):
    by_item = {}
    for a in accounts:
        check(isinstance(a,Account) and identifier(a.item) and identifier(a.key_digest)
              and a.item not in by_item, 'missing or duplicate proof identifier')
        if a.suppliers is not None:
            _ids(a.suppliers)
        if a.support is not None:
            _ids(a.support)
        _ids(a.records)
        by_item[a.item] = a
    check(set(by_item)=={x.item for x in items}, 'incorrect proof roster')
    return by_item


def allocation_id(items, accounts, *, revision, practice, main, copies):
    """Archive this binding independently before validation. Never publish it."""
    items = tuple(items)
    key = roster_id(items)
    check(identifier(revision), 'missing source revision')
    small, full = _ids(practice), _ids(main)
    check(len(small)==1242 and len(full)==2717 and practice < main,
          'wrong record sets or update-only source')
    groups = []
    for group in copies:
        group_ids = _ids(group)
        check(len(group)>=2 and group <= main, 'invalid near-copy inventory')
        groups.append(group_ids)
    proof = _one_per_item(items,accounts)
    rows = [(q, None if a.suppliers is None else sorted(a.suppliers),
             None if a.support is None else sorted(a.support),
             sorted(a.records),a.key_digest) for q,a in sorted(proof.items())]
    binding = (key,revision,small,full,sorted(groups),rows)
    return hashlib.sha256(json.dumps(binding,separators=(',',':')).encode()).hexdigest()


def inspect(items, accounts, verifications, *, revision, practice, main, copies,
            expected_roster, expected_allocation):
    """Return aggregate flags only. No state, record, trial or decision is modified."""
    items,accounts,copies = tuple(items),tuple(accounts),tuple(copies)
    check(roster_id(items)==expected_roster, 'wrong first-round roster')
    bound = allocation_id(items,accounts,revision=revision,practice=practice,main=main,copies=copies)
    check(bound==expected_allocation, 'allocation changed')
    proof = _one_per_item(items,accounts)
    planned = {(i.item,size) for i in items for size in
               (('practice','main') if i.split=='practice' else ('main',))}
    verify = {}
    for row in verifications:
        check(isinstance(row,Verification) and identifier(row.item) and identifier(row.size),
              'invalid verification')
        key = row.item,row.size
        check(key in planned and key not in verify, 'unexpected or repeated verification')
        check(row.allocation==bound, 'verification belongs to a different allocation')
        check(row.key_digest==proof[row.item].key_digest,'verification belongs to a different key')
        check(all(v is None or type(v) is bool for v in
                  (row.same_answer,row.absence_program,row.absence_helper,row.alternate_survives)),
              'invalid verification flag')
        _ids(row.inspected)
        check(row.inspected <= (practice if row.size=='practice' else main),
              'wrong verification source')
        verify[key] = row
    peers = defaultdict(set)
    for group in copies:
        for record in group:
            peers[record].update(group - {record})

    firms = {'practice': Counter(), 'hidden': Counter()}
    records = {'practice': set(), 'hidden': set()}
    linked_firms = set()
    unverified_suppliers, unverified_links = set(), set()
    unsupported, open_checks, uncertain_alternates, survives, unchecked_copy = (set() for _ in range(5))
    verified_hidden,verified_linked = 0,0
    for item in items:
        q,split = item.item,item.split
        a = proof[q]
        linked,missing = item.kind in LINKS,item.kind=='missing'
        check(a.records <= (practice if split=='practice' else main), 'proof outside assigned input')
        check(bool(a.records) != missing, 'incorrect positive proof presence')
        if item.kind in ('field', 'prose'):
            check(len(a.records) == 1, 'single-record question needs exactly one record')
        if a.suppliers is None:
            unverified_suppliers.add(q)
        else:
            firms[split].update(a.suppliers)
        if linked:
            check(set(item.omit)==a.records,'proof and omission targets differ')
            if not a.support or a.suppliers is None:
                unverified_links.add(q)
            else:
                check(a.support <= a.suppliers,'supporting supplier missing from allocation')
        else:
            check(not a.support,'unexpected linked supplier credit')
        records[split].update(a.records)
        for size in (('practice','main') if split=='practice' else ('main',)):
            review = verify.get((q,size))
            available = practice if size=='practice' else main
            inspected = frozenset() if review is None else review.inspected
            if any(not (peers[r] & available) <= inspected for r in a.records):
                unchecked_copy.add(q)
            if review is None:
                open_checks.add(q)
                if linked:
                    uncertain_alternates.add(q)
                continue
            if not missing:
                check(review.absence_program is None and review.absence_helper is None,
                      'absence checks on a positive proof')
            flags = [review.same_answer]
            if missing:
                flags.extend((review.absence_program,review.absence_helper))
            if False in flags:
                unsupported.add(q)
            if None in flags:
                open_checks.add(q)
            if linked:
                if review.alternate_survives is True:
                    survives.add(q)
                elif review.alternate_survives is None:
                    uncertain_alternates.add(q)
            else:
                check(review.alternate_survives is None, 'unexpected omission check')
        if split=='hidden' and q not in unsupported and q not in open_checks:
            # A supported answer alone does not prove the item needs linked records.
            verified_hidden += 1
            if linked and q not in unverified_links and q not in uncertain_alternates \
                    and q not in survives and q not in unchecked_copy and item.shortcut is False:
                linked_firms.update(a.support)
                verified_linked += 1

    # A shared record or near-copy is a risk signal only. It is not automatic leakage.
    potential = {r for r in records['hidden']
                 if r in records['practice'] or not peers[r].isdisjoint(records['practice'])}
    return {
        'missing_verifications':len(planned-verify.keys()),
        'incomplete_answer_checks':len(open_checks),
        'failed_answer_checks':len(unsupported),
        'unchecked_supplier_scope':len(unverified_suppliers),
        'unverified_link_support':len(unverified_links),
        'suppliers_across_splits':len(firms['practice'].keys() & firms['hidden'].keys()),
        'hidden_suppliers_over_two':sum(n>2 for n in firms['hidden'].values()),
        'possible_cross_split_records':len(potential),
        'items_with_unchecked_indexed_copies':len(unchecked_copy),
        'reported_alternate_proofs':len(survives),
        'unresolved_alternate_proofs':len(uncertain_alternates),
        'hidden_answers_supported':verified_hidden,
        'hidden_linked_with_structural_checks':verified_linked,
        'hidden_distinct_linked_support':len(linked_firms),
        'current_support_below_150':verified_hidden < 150,
        'current_linked_suppliers_below_50':len(linked_firms) < 50,
    }
