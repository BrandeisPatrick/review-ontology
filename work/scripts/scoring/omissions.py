"""Draft cross-check of source searches for required records. No data access.

The independent validator must substantiate every claim, including full search
coverage and the contents of any surviving proof, from the private originals.
This module checks consistency of the account. It never approves a question.
"""
from collections import defaultdict
from dataclasses import dataclass

from conditions import check, identifier
from proofs import inspect


@dataclass(frozen=True, repr=False)
class Search:
    allocation: str
    item: str
    size: str
    omitted: str
    examined: frozenset[str]        # Record IDs at this size, minus the omission.
    complete: bool                 # All relevant routes under the search protocol checked.
    # An affirmative witness can stand even if the remaining search is incomplete.
    witness: frozenset[str]        # Smallest known surviving proof. Empty = none yet.
    review: str                    # Private reference to evidence, never in public output.
    # Further substantiated routes, including a multi-row proof alongside a shortcut.
    additional: tuple[frozenset[str], ...] = ()


def _state(values):
    """A known positive survives an incomplete search."""
    states = list(values)
    return True if True in states else (None if None in states else False)


def summarize(*args, **kwargs):
    """Expose counts only. Never publish the private sets used for reconciliation."""
    report, _ = _checked_searches(*args, **kwargs)
    return report


def _checked_searches(items, accounts, verifications, searches, *, revision, practice, main,
              copies, expected_roster, expected_allocation, previous_reviews):
    """Check a private first-round report against separately archived inputs.

    Return counts and private multi-row item IDs. Missing observations stay unknown. Flags
    supplied to the proof or trial accounting must never silently override these.
    """
    items, accounts = tuple(items), tuple(accounts)
    verifications = tuple(verifications)
    report = inspect(items, accounts, verifications, revision=revision, practice=practice,
                     main=main, copies=copies, expected_roster=expected_roster,
                     expected_allocation=expected_allocation)
    expected = {(i.item, size, removed): len(i.omit) for i in items
                for size in (('practice', 'main') if i.split == 'practice' else ('main',))
                for removed in i.omit}
    check(isinstance(previous_reviews, frozenset) and all(map(identifier, previous_reviews)),
          'invalid earlier review register')
    used = set(previous_reviews)
    results = {}
    paths, by_item = defaultdict(set), defaultdict(list)
    multiple = set()
    for s in searches:
        check(isinstance(s, Search) and all(map(identifier, (s.item, s.size, s.omitted, s.review)))
              and s.allocation == expected_allocation, 'invalid or stale search')
        key = s.item, s.size, s.omitted
        check(key in expected and key not in results, 'unplanned or duplicate source search')
        check(s.review not in used, 'reused review reference')
        used.add(s.review)
        available = practice if s.size == 'practice' else main
        check(type(s.complete) is bool and isinstance(s.examined, frozenset)
              and s.omitted not in s.examined and s.examined <= available,
              'search used the removed row or a row outside this size')
        check(not s.complete or len(s.examined) == len(available) - 1,
              'complete search with missing rows')
        check(isinstance(s.witness, frozenset) and s.witness <= s.examined,
              'surviving proof outside searched records')
        by_item[s.item].append(s)
        n = len(s.witness)
        check(type(s.additional) is tuple and (not s.additional or n > 0)
              and all(type(proof) is frozenset and len(proof) >= n and proof <= s.examined
                      for proof in s.additional)
              and len(set(s.additional)) == len(s.additional) and s.witness not in s.additional,
              'invalid additional proof or incorrect minimum')
        if n > 1 or any(len(proof) > 1 for proof in s.additional):
            multiple.add(s.item)
        results[key] = (True if n else (False if s.complete else None),
                        True if n == 1 else (False if s.complete else None), s.complete)
        if n:
            kind = ('single' if n == 1 else 'shorter' if n < expected[key]
                    else 'same_length' if n == expected[key] else 'longer')
            paths[kind].add(s.item)

    # A claimed minimum cannot be longer than a known proof still available.
    # Check both collections, including a witness from an incomplete search.
    # If the changed context invalidates a proof, reconcile it at source first.
    for rows in by_item.values():
        for row in rows:
            if row.complete:
                for other in rows:
                    for proof in (other.witness,) + other.additional:
                        if proof and proof <= row.examined:
                            check(row.witness and len(row.witness) <= len(proof),
                                  'surviving proof conflicts with another complete search')

    # A purported independent proof cannot just pad a sufficient subset.
    # Compare across omissions and practice sizes, including partial searches.
    for rows in by_item.values():
        proofs = {proof for row in rows for proof in (row.witness,) + row.additional if proof}
        check(not any(a < b for a in proofs for b in proofs),
              'nested proofs need source review')

    any_path, single = defaultdict(list), defaultdict(list)
    open_items = set()
    missing = incomplete = 0
    for key in expected:
        item, size, _ = key
        survives, shortcut, complete = results.get(key, (None, None, False))
        if not complete:
            open_items.add(item)
            incomplete += 1
            missing += int(key not in results)
        any_path[item, size].append(survives)
        single[item].append(shortcut)

    for i in items:
        if i.omit:
            check(i.shortcut is _state(single[i.item]), 'shortcut disagrees with source searches')
    verified = {(v.item, v.size): v for v in verifications}
    for key, outcomes in any_path.items():
        if key in verified:
            check(verified[key].alternate_survives is _state(outcomes),
                  'alternative disagrees with source searches')
        else:
            open_items.add(key[0])

    report.update({
        'source_searches_required': len(expected),
        'missing_source_searches': missing,
        'incomplete_source_searches': incomplete,
        'open_linked_source_items': len(open_items),
        'items_with_multi_record_proof': len(multiple),
        'items_with_surviving_proof': len(set().union(*paths.values())),
        **{'items_with_' + kind + '_proof': len(paths[kind])
           for kind in ('single', 'shorter', 'same_length', 'longer')},
    })
    return report, frozenset(multiple)
