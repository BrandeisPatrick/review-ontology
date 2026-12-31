"""Read-only validation of the owner's code summaries. No I/O or authorization.

Pass the verified local checklist (regenerated if necessary) and owner-supplied
summaries in memory. A match verifies structure, not who made the decisions.
"""
from collections import Counter
from dataclasses import dataclass, field
import hashlib
import re


class InvalidReview(ValueError):
    """Always use generic messages. Do not log text from a private reply."""


def require(test, reason):
    if not test:
        raise InvalidReview(reason)


STATES = ("Mask", "Unsure", "Clear", "Pending")
CODES = tuple(f'P{i:02}' for i in range(1, 5)) + tuple(f'N{i:03}' for i in range(1, 322))
ORDER = {code: i for i, code in enumerate(CODES)}


def _fingerprint(document, version):
    require(isinstance(document, str) and isinstance(version, str), "missing checklist")
    require(document.count("<tbody>") == document.count("</tbody>") == 1, "bad template")
    rows = document.partition("<tbody>")[2].partition("</tbody>")[0]
    require(tuple(re.findall(r'<tr data-id="([A-Z0-9]+)">', rows)) == CODES
            and rows.count('<tr') == len(CODES), "unexpected checklist layout")
    expected = version + '-' + hashlib.sha256(rows.encode()).hexdigest()[:16]
    require(document.count(expected) == 2, "checklist version or row digest changed")
    return expected


def _expand(packed):
    if packed == "none":
        return ()
    result = []
    for segment in packed.split(", "):
        endpoints = re.split(r"[-–]", segment)
        require(len(endpoints) in (1, 2) and all(s in ORDER for s in endpoints),
                "unknown code or invalid range")
        first, last = endpoints[0], endpoints[-1]
        require(first[0] == last[0] and (len(endpoints) == 1 or ORDER[first] < ORDER[last]),
                "invalid range bounds")
        require(not result or ORDER[result[-1]] < ORDER[first], "repeated or unordered code")
        result.extend(CODES[ORDER[first]:ORDER[last]+1])
    return tuple(result)


def _parse(text, expected):
    require(isinstance(text, str) and len(text) <= 12000, "invalid reply")
    lines = text.strip().splitlines()
    require(len(lines) == 6 and lines[0] == expected, "wrong checklist or incomplete summary")
    status = {}
    for name, line in zip(STATES, lines[2:], strict=True):
        match = re.fullmatch(name + r" (0|[1-9][0-9]{0,2}) · (.+)", line)
        require(match, "missing status or count")
        values = _expand(match[2])
        require(len(values) == int(match[1]), "status count mismatch")
        for code in values:
            require(code not in status, "code in more than one status")
            status[code] = name
    require(status.keys() == ORDER.keys(), "incomplete partition")
    total = len(CODES)
    decided = total - sum(state == "Pending" for state in status.values())
    label = f"Reviewed all {total}" if decided == total else f"Incomplete, {decided} of {total}"
    require(decided > 0 and label == lines[1], "incorrect completion count")
    return status


@dataclass(frozen=True)
class Review:
    # This is private even when it contains only codes. Never write it to Git.
    states: tuple[str, ...] = field(repr=False)

    def counts(self):
        totals = Counter(self.states)
        return {name: totals[name] for name in STATES}

    def outstanding(self):
        return tuple(code for code, state in zip(CODES, self.states, strict=True)
                     if state != "Clear")


def check_replies(document, version, *summaries):
    """Explicit choices accumulate across partial replies. A conflict requires follow-up."""
    require(summaries, "no summary supplied")
    expected = _fingerprint(document, version)
    current = dict.fromkeys(CODES, "Pending")
    for summary in summaries:
        for code, choice in _parse(summary, expected).items():
            if choice == "Pending":
                continue
            require(current[code] in ("Pending", choice), "conflicting decisions need resolution")
            current[code] = choice
    return Review(tuple(current.values()))
