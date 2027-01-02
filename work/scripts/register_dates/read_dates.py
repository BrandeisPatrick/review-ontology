"""Read only the register edition and four labelled dates from each row."""

import datetime
import re


_HEADER = re.compile(
    r"Contracts register entry, Trafford Council, (([0-9]{4})-([0-9]{2})-Q[1-4])"
)
_ISO = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_UK = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
_FIELDS = ("Start date", "First end date", "Current end date", "Last possible end date")


def _edition(line):
    match = _HEADER.fullmatch(line.strip())
    if match:
        year = int(match[2])
        if 1000 <= year <= 9998 and int(match[3]) == (year + 1) % 100:
            return match[1]
    return None


def _date(value):
    match = _ISO.fullmatch(value)
    if match:
        year, month, day = map(int, match.groups())
    else:
        match = _UK.fullmatch(value)
        if not match:
            return None
        day, month, year = map(int, match.groups())
    if year < 1000:
        return None
    try:
        return datetime.date(year, month, day).isoformat()
    except ValueError:
        return None


def _eligible(edition, dates):
    if edition is None or not dates[0]:
        return False
    previous = None
    for values in dates:
        if not values:
            continue
        if len(values) != 1 or values[0] is None:
            return False
        # Normalized, fixed-width ISO dates sort in calendar order.
        if previous is not None and values[0] < previous:
            return False
        previous = values[0]
    return True


def process(payload):
    if type(payload) is not dict or payload.keys() != {"rows"}:
        raise ValueError("Invalid payload")
    rows = payload["rows"]
    if type(rows) is not list or len(rows) > 2717:
        raise ValueError("Invalid rows")
    results = []
    for row in rows:
        if type(row) is not list or any(type(line) is not str for line in row):
            raise ValueError("Invalid row")
        edition = _edition(row[0]) if row else None
        fields = {label: [] for label in _FIELDS}
        for line in row:
            label, colon, value = line.partition(":")
            if colon and label in fields:
                fields[label].append(_date(value.strip()))
        dates = [fields[label] for label in _FIELDS]
        results.append({"edition": edition, "dates": dates, "eligible": _eligible(edition, dates)})
    return results
