"""Enumerate unique header matches within one view using independent row bitmaps."""

import datetime
import re
import unicodedata


NOTICE = ("Title", "Published", (("scope", "Subject", "Procedure"),))
REGISTER = ("Contract", "Start date", (
    ("scope", "Category", "Department"),
    ("context", "Department", "Agreement type"),
))
SCHEMAS = {
    "contracts_finder": NOTICE,
    "find_a_tender": NOTICE,
    "contracts_register": REGISTER,
}

ISO = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
BRITISH = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
WORDS = re.compile(r"[^\W_]+")
EMPTY = frozenset((
    "n a", "na", "none", "null", "nil", "unknown", "unspecified", "other",
    "tba", "tbc", "not applicable", "not available", "not specified",
    "not provided", "various", "general",
))
UNSAFE = re.compile(
    r"[\[\]{}<>@\x00-\x1f\x7f-\x9f\u2028\u2029]"
    r"|://|www\.|\b(?:https?|ftp|mailto|tel):"
    r"|(?<![^\W_])[^\W_][\w-]*\.(?:[^\W\d_]{2,63}|xn--[a-z0-9-]+)\b"
    r"|\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b"
    r"|\d(?:[\s./_()‐‑–—−+-]*\d){9}"
    r"|\*{3,}|\(\s*at\s*\)"
)
LABELS = re.compile(
    r"\b(?:e ?mail|mailto|contact|contacts|tel|telephone|phone|fax|mobile|"
    r"redact(?:ed|ion)?|masked|withheld|x{3,})\b"
    r"|\bat \w+(?: \w+)* dot \w+\b"
)


def calendar_day(value):
    iso = ISO.fullmatch(value)
    if iso:
        year, month, day = iso.groups()
    else:
        british = BRITISH.fullmatch(value)
        if not british:
            return None
        day, month, year = british.groups()
    try:
        return datetime.date(int(year), int(month), int(day))
    except ValueError:
        return None


def normalize(value):
    folded = unicodedata.normalize("NFC", value).casefold().replace("&", " and ")
    return " ".join(WORDS.findall(folded))


def required(values):
    """Only candidates have to meet safety and single-occurrence requirements."""
    if len(values) != 1:
        return None
    raw = values[0]
    if not raw or len(raw) > 160 or raw != raw.strip():
        return None
    if UNSAFE.search(raw.casefold()):
        return None
    key = normalize(raw)
    if not key or key in EMPTY or LABELS.search(key):
        return None
    run = 0
    for char in unicodedata.normalize("NFC", raw):
        run = run + 1 if char.isalpha() else 0
        if run == 3:
            return key
    return None


def candidates(rows):
    for ref, row in enumerate(rows):
        if type(row) is not dict or row.keys() != {"source", "fields"}:
            raise ValueError
        source, fields = row["source"], row["fields"]
        if type(source) is not str or source not in SCHEMAS or type(fields) is not dict:
            raise ValueError
        title_name, date_name, modes = SCHEMAS[source]
        expected = {title_name, date_name}
        for mode, primary, secondary in modes:
            expected.update((primary, secondary))
        if fields.keys() != expected or any(
            type(items) is not list or any(type(item) is not str for item in items)
            for items in fields.values()
        ):
            raise ValueError
        if len(fields[date_name]) != 1:
            continue
        day = calendar_day(fields[date_name][0])
        title = required(fields[title_name])
        if day is None or title is None:
            continue
        exclusion = " " + title + " "
        for mode, primary, secondary in modes:
            first = required(fields[primary])
            if first is None or exclusion in " " + first + " ":
                continue
            day_key = (source, day)
            first_key = (source, primary, first)
            yield ref, mode, day_key, first_key, None
            second = required(fields[secondary])
            if second is None or first == second or exclusion in " " + second + " ":
                continue
            yield ref, mode, day_key, first_key, (source, secondary, second)


def process(payload):
    if type(payload) is not dict or payload.keys() != {"rows"}:
        raise ValueError
    rows = payload["rows"]
    if type(rows) is not list or len(rows) > 2717:
        raise ValueError
    choices = list(candidates(rows))
    # Bound index size by possible queries. Never index the title. A repeated
    # occurrence sets the same bit, even for alternate spellings of a day.
    dates = {}
    qualifiers = {}
    for ref, mode, day, first, second in choices:
        dates[day] = 0
        qualifiers[first] = 0
        if second is not None:
            qualifiers[second] = 0

    for ref, row in enumerate(rows):
        source, fields = row["source"], row["fields"]
        title_name, date_name, modes = SCHEMAS[source]
        bit = 1 << ref
        relevant = False
        for raw in fields[date_name]:
            key = (source, calendar_day(raw))
            if key in dates:
                dates[key] |= bit
                relevant = True
        if relevant:
            for name, values in fields.items():
                if name == title_name or name == date_name:
                    continue
                for raw in values:
                    key = (source, name, normalize(raw))
                    if key in qualifiers:
                        qualifiers[key] |= bit

    results = []
    for ref, mode, day, first, second in choices:
        # Intersection covers every combination on a competitor without
        # expanding the Cartesian product of repeated header occurrences.
        hits = dates[day] & qualifiers[first]
        if second is not None:
            hits &= qualifiers[second]
        if hits == 1 << ref:
            results.append({
                "ref": ref, "mode": mode, "extra": second is not None,
                "day_count": dates[day].bit_count(),
            })
    return results
