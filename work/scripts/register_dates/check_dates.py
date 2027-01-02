"""Independently check register editions and ordered date evidence in memory."""

import datetime
import re


_HEADING = re.compile(
    r"Contracts register entry, Trafford Council, (([1-9][0-9]{3})-([0-9]{2})-Q[1-4])"
)
_ISO = re.compile(r"([1-9][0-9]{3})-([0-9]{2})-([0-9]{2})")
_DMY = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([1-9][0-9]{3})")
_LABELS = ("Start date", "First end date", "Current end date", "Last possible end date")


def _edition(first):
    match = _HEADING.fullmatch(first.strip())
    if match:
        literal, year, following = match.groups()
        if int(year) <= 9998 and (int(year) + 1) % 100 == int(following):
            return literal
    return None


def _normalize(value):
    match = _ISO.fullmatch(value)
    if match:
        year, month, day = match.groups()
    else:
        match = _DMY.fullmatch(value)
        if not match:
            return None
        day, month, year = match.groups()
    try:
        return datetime.date(int(year), int(month), int(day)).isoformat()
    except ValueError:
        return None


def _eligible(edition, dates):
    if edition is None or not dates[0]:
        return False
    previous = None
    for occurrences in dates:
        if not occurrences:
            continue
        if len(occurrences) != 1 or occurrences[0] is None:
            return False
        # Fixed-width Gregorian ISO dates sort in calendar order, even across gaps.
        value = occurrences[0]
        if previous is not None and value < previous:
            return False
        previous = value
    return True


def process(payload):
    """Return evidence for every row, preserving invalid and repeated fields."""
    if type(payload) is not dict or payload.keys() != {"rows"}:
        raise ValueError("Expected only rows")
    rows = payload["rows"]
    if type(rows) is not list or len(rows) > 2717:
        raise ValueError("Invalid row collection")
    results = []
    for row in rows:
        if type(row) is not list or any(type(line) is not str for line in row):
            raise ValueError("Expected a list of lines")
        edition = _edition(row[0]) if row else None
        dates = [[] for label in _LABELS]
        for line in row:
            label, separator, value = line.partition(":")
            if separator and label in _LABELS:
                dates[_LABELS.index(label)].append(_normalize(value.strip()))
        results.append({
            "edition": edition,
            "dates": dates,
            "eligible": _eligible(edition, dates),
        })
    return results
