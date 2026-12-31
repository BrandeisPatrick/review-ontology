"""Offline checkpoint 2(a–b) bookkeeping. No prompts, providers, retries or side effects.

Identifiers supplied by a future authorized private validator must be opaque.
One row is the final accounting for one attempt slot, not an HTTP call ledger.
This module cannot verify the truth of the source checks or issue study approval.
"""
from collections import Counter, defaultdict
import hashlib
import json
from dataclasses import dataclass, field


class InvalidTrials(ValueError):
    pass


MIX = {
    'practice': dict(field=8, prose=10, two=16, longer=8, collection=8, missing=10),
    'hidden': dict(field=25, prose=30, two=65, longer=30, collection=20, missing=30),
}
LINKS = {'two': (2,), 'longer': (3, 4)}
SLOTS = (1, 2, 3)


def check(test, message):
    if not test:
        raise InvalidTrials(message)


def identifier(value):
    return isinstance(value, str) and bool(value) and value == value.strip()


@dataclass(frozen=True, repr=False)
class Item:
    item: str
    split: str
    kind: str
    # Omission targets only. The general proof inventory stays separate.
    omit: tuple[str, ...] = ()
    # True means a one-record shortcut was found. None means unchecked.
    shortcut: bool | None = None

    def conditions(self):
        check(identifier(self.item), 'missing item identifier')
        check(self.split in MIX and self.kind in MIX[self.split], 'unknown category')
        check(isinstance(self.omit, tuple) and all(map(identifier, self.omit))
              and len(set(self.omit)) == len(self.omit), 'invalid omission targets')
        check(len(self.omit) in LINKS.get(self.kind, (0,)), 'wrong number of omission targets')
        check(self.shortcut is None or (type(self.shortcut) is bool and self.kind in LINKS),
              'unexpected shortcut flag')
        # None always means no records. Never pool successes across targets.
        return () if self.kind == 'missing' else (None, *self.omit)


@dataclass(frozen=True, repr=False)
class Trial:
    item: str
    omitted: str | None
    slot: int
    receipt: str
    fresh: bool
    # Unresolved grading or execution is not a negative answer.
    correct: bool | None


@dataclass(frozen=True)
class ItemCheck:
    failed_omission_or_shortcut: bool
    failed_no_records: bool
    unchecked_shortcut: bool
    open_omissions: int
    open_no_records: int

    @property
    def unresolved_slots(self):
        return self.open_omissions + self.open_no_records

    @property
    def replace(self):
        return self.failed_omission_or_shortcut or self.failed_no_records

    @property
    def unresolved(self):
        return self.unchecked_shortcut or self.unresolved_slots > 0


@dataclass(frozen=True)
class Audit:
    required_slots: int
    no_record_slots: int
    # Keep this field private. No IDs or individual grades in a public summary.
    by_item: dict[str, ItemCheck] = field(repr=False)

    def counts(self):
        rows = self.by_item.values()
        failed = sum(s.failed_omission_or_shortcut for s in rows)
        return {
            'items': len(rows),
            'required_slots': self.required_slots,
            'no_record_slots': self.no_record_slots,
            'unresolved_slots': sum(s.unresolved_slots for s in rows),
            'open_omission_slots': sum(s.open_omissions for s in rows),
            'open_no_record_slots': sum(s.open_no_records for s in rows),
            'unchecked_shortcuts': sum(s.unchecked_shortcut for s in rows),
            'unresolved_items': sum(s.unresolved for s in rows),
            'failed_a': failed,
            'failed_b': sum(s.failed_no_records for s in rows),
            'distinct_replacements': sum(s.replace for s in rows),
            # A partial tally can establish the trigger but cannot rule it out.
            'rewrite_required': True if failed * 4 > 119 else (
                None if any(s.unchecked_shortcut or s.open_omissions for s in rows) else False),
        }


def inventory(items):
    """Enforce the entire fixed sample, never just those with available receipts."""
    expected = {}
    mix = Counter()
    for item in items:
        conditions = item.conditions()
        check(item.item not in expected, 'repeated item')
        mix[item.split, item.kind] += 1
        expected[item.item] = conditions
    check(mix == Counter({(split, kind): n for split, counts in MIX.items()
                          for kind, n in counts.items()}), 'incomplete or altered sample')
    return expected


def roster_id(items):
    """Bind a privately archived allocation before attempts. Not a digest of question text."""
    items = tuple(items)
    inventory(items)
    rows = sorted((x.item, x.split, x.kind, sorted(x.omit)) for x in items)
    return hashlib.sha256(json.dumps(rows, separators=(',', ':')).encode()).hexdigest()


def audit(items, trials, *, expected_roster):
    """First round only. Supply the previously archived allocation digest."""
    items = tuple(items)
    expected = inventory(items)
    check(roster_id(items) == expected_roster, 'wrong roster or condition inventory')
    replies = defaultdict(dict)
    receipts = set()
    for t in trials:
        check(identifier(t.item) and t.item in expected
              and t.omitted in expected[t.item], 'unplanned condition')
        check(type(t.slot) is int and t.slot in SLOTS, 'unexpected attempt index')
        check(identifier(t.receipt) and t.receipt not in receipts, 'invalid or reused receipt')
        check(t.fresh is True, 'fresh response required')
        check(t.correct is None or type(t.correct) is bool, 'invalid grade')
        slot = replies[t.item, t.omitted]
        check(t.slot not in slot, 'repeat in attempt slot')
        receipts.add(t.receipt)
        slot[t.slot] = t.correct

    checks = {}
    for item in items:
        failed_a = item.shortcut is True
        unchecked = item.kind in LINKS and item.shortcut is None
        failed_b = False
        open_a = open_b = 0
        for condition in expected[item.item]:
            slots = replies[item.item, condition]
            missing = sum(slots.get(i) is None for i in SLOTS)
            if condition is None:
                open_b += missing
            else:
                open_a += missing
            if sum(slots.get(i) is True for i in SLOTS) >= 2:
                if condition is None:
                    failed_b = True
                else:
                    failed_a = True
        checks[item.item] = ItemCheck(failed_a, failed_b, unchecked, open_a, open_b)
    return Audit(3 * sum(map(len, expected.values())),
                 3 * sum(None in values for values in expected.values()), checks)
