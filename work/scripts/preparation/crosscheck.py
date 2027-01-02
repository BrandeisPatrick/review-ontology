"""Independent, in-memory reader for the visible-fact preparation check."""

import re
from itertools import groupby
from unicodedata import normalize


# The first field is the party. A second field, if present, is the start.
_FIELDS = {
    "contracts_register": ("Supplier", "Contract"),
    "payments": ("Supplier", None, "Total paid"),
    "payment_reports": ("Company",),
    "company_register": ("Name", None, "Formed on"),
    "slavery_register": ("Organisation",),
    "ownership": ("Firm",),
    "contracts_finder": ("Awarded to", "Title", "Description"),
    "find_a_tender": ("Awarded to", "Title", "Description"),
}
_QUANTITY = re.compile(
    r"(?<![\w.])\d+(?:[.,]\d+)?[ \t-]+"
    r"(?:years?|months?|weeks?|days?|hours?|units?|homes?|dwellings?|"
    r"beds?|places?|sites?|lots?|properties|schools?|vehicles?)\b",
    re.IGNORECASE,
)


def _words(value):
    if "[" in value or "]" in value:
        return ""
    folded = normalize("NFC", value).casefold().replace("&", " and ")
    if not any(map(str.isalpha, folded)):
        return ""
    tokens = ("".join(run) for keep, run in groupby(folded, str.isalnum) if keep)
    return " ".join("limited" if token == "ltd" else token for token in tokens)


def _digits(value):
    return value.isascii() and value.isdecimal()


def _year(header):
    header = header.rstrip()
    if not header[:-7].endswith("financial year "):
        return None
    first, last = header[-7:-3], header[-2:]
    if header[-3] in "-/_" and _digits(first) and _digits(last):
        year = int(first)
        if (year + 1) % 100 == int(last):
            return year
    return None


def _pence(value):
    if not value.startswith("GBP ") or not value.endswith(" invoice numbers"):
        return None
    amount, _, counts = value[4:-len(" invoice numbers")].partition(" on ")
    lines, _, invoices = counts.partition(" lines, ")
    if not (_digits(lines) and _digits(invoices)):
        return None
    whole, _, fraction = amount.removeprefix("-").partition(".")
    if not (_digits(whole) and len(fraction) == 2 and _digits(fraction)):
        return None
    # Bounded chunks avoid a platform limit on long decimal-to-int conversions.
    total = 0
    for offset in range(0, len(whole), 9):
        chunk = whole[offset:offset + 9]
        total = total * 10 ** len(chunk) + int(chunk)
    total = total * 100 + int(fraction)
    return -total if amount.startswith("-") else total


def _formed(value):
    if "/" in value:
        parts = value.split("/")
        if len(parts) != 3:
            return ""
        day, month, year = parts
        if len(day) > 2 or len(month) > 2:
            return ""
    else:
        parts = value.split("-")
        if len(parts) != 3:
            return ""
        year, month, day = parts
        if len(day) != 2 or len(month) != 2:
            return ""
    if len(year) != 4 or not all(map(_digits, parts)):
        return ""
    y, m, d = int(year), int(month), int(day)
    leap = y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)
    limits = (31, 28 + leap, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    if y == 0 or not 1 <= m <= 12 or not 1 <= d <= limits[m - 1]:
        return ""
    return f"{y:04d}-{m:02d}-{d:02d}"


def _read(source, text):
    labels = _FIELDS[source]
    lines = text.splitlines()
    fields = {}
    for line in lines:
        label, colon, value = line.partition(":")
        if colon and label in labels:
            # Any second occurrence invalidates the field, even an empty one.
            fields[label] = "" if label in fields else value.strip()

    party = fields.get(labels[0], "")
    if labels[0] == "Awarded to":
        party = party.partition(",")[0].partition(". Award")[0]
    start = fields.get(labels[1], "") if len(labels) > 1 else ""
    description = fields.get("Description", "")
    prose = sum(letters for letters, _ in groupby(description, str.isalpha)) >= 8
    return {
        "party": _words(party),
        "start": _words(start),
        "prose": prose,
        "quantity": prose and _QUANTITY.search(description) is not None,
        "year": _year(lines[0]) if source == "payments" and lines else None,
        "pence": _pence(fields.get("Total paid", "")),
        "formed": _formed(fields.get("Formed on", "")),
    }


def extract(rows):
    """Return seven visible fields per row, without exposing input in errors."""
    if type(rows) is not list:
        raise ValueError("Expected a list")
    output = []
    for row in rows:
        if (type(row) is not dict or row.keys() != {"source", "text"}
                or type(row["source"]) is not str or type(row["text"]) is not str
                or row["source"] not in _FIELDS):
            raise ValueError("Invalid input row")
        output.append(_read(row["source"], row["text"]))
    return output
