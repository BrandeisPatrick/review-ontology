"""Read only the specified visible fields, in input order, without retaining rows."""

from datetime import date
import re
from unicodedata import normalize


_PARTY = {
    "contracts_register": "Supplier",
    "payments": "Supplier",
    "payment_reports": "Company",
    "company_register": "Name",
    "slavery_register": "Organisation",
    "ownership": "Firm",
    "contracts_finder": "Awarded to",
    "find_a_tender": "Awarded to",
}
_NOTICES = ("contracts_finder", "find_a_tender")
_WORDS = re.compile(r"[^\W_]+")
_QUANTITY = re.compile(
    r"(?<![\w.])\d+(?:[.,]\d+)?[ \t-]+(?:years?|months?|weeks?|days?|hours?|"
    r"units?|homes?|dwellings?|beds?|places?|sites?|lots?|properties|schools?|vehicles?)\b",
    re.IGNORECASE,
)
_YEAR = re.compile(r"financial year ([0-9]{4})[-/_]([0-9]{2})\Z")
_TOTAL = re.compile(r"GBP (-?[0-9]+)\.([0-9]{2}) on [0-9]+ lines, [0-9]+ invoice numbers")
_ISO = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_DMY = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")


def _single(lines, label):
    result = None
    for line in lines:
        key, colon, value = line.partition(":")
        if colon and key == label:
            if result is not None:
                return ""
            result = value.strip()
    return result or ""


def _name(value):
    if "[" in value or "]" in value:
        return ""
    words = _WORDS.findall(normalize("NFC", value).casefold().replace("&", " and "))
    if not any(char.isalpha() for word in words for char in word):
        return ""
    return " ".join("limited" if word == "ltd" else word for word in words)


def _has_prose(description):
    count = 0
    in_word = False
    for char in description:
        letter = char.isalpha()
        if letter and not in_word:
            count += 1
            if count == 8:
                return True
        in_word = letter
    return False


def _year(first):
    match = _YEAR.search(first.rstrip())
    if match:
        year, following = map(int, match.groups())
        if (year + 1) % 100 == following:
            return year
    return None


def _pence(value):
    match = _TOTAL.fullmatch(value)
    if not match:
        return None
    whole, fraction = match.groups()
    # Preserve the sign on negative sub-pound values. Avoid a conversion
    # limit on individual integer strings by accumulating decimal digits.
    amount = 0
    for digit in whole.lstrip("-") + fraction:
        amount = 10 * amount + int(digit)
    return -amount if whole.startswith("-") else amount


def _formed(value):
    match = _ISO.fullmatch(value)
    if match:
        year, month, day = match.groups()
    else:
        match = _DMY.fullmatch(value)
        if not match:
            return ""
        day, month, year = match.groups()
    try:
        return date(int(year), int(month), int(day)).isoformat()
    except ValueError:
        return ""


def _read(source, text):
    lines = text.splitlines()
    party = _single(lines, _PARTY[source])
    start = ""
    description = ""
    year = pence = None
    formed = ""
    if source in _NOTICES:
        party = party.partition(",")[0].partition(". Award")[0]
        start = _single(lines, "Title")
        description = _single(lines, "Description")
    elif source == "contracts_register":
        start = _single(lines, "Contract")
    elif source == "payments":
        year = _year(lines[0]) if lines else None
        pence = _pence(_single(lines, "Total paid"))
    elif source == "company_register":
        formed = _formed(_single(lines, "Formed on"))
    prose = _has_prose(description)
    return {
        "party": _name(party),
        "start": _name(start),
        "prose": prose,
        "quantity": prose and _QUANTITY.search(description) is not None,
        "year": year,
        "pence": pence,
        "formed": formed,
    }


def extract(rows):
    """Return the seven specified fields per row. Reject unexpected input."""
    if type(rows) is not list:
        raise ValueError("Expected a list of records")
    output = []
    for row in rows:
        if type(row) is not dict or row.keys() != {"source", "text"}:
            raise ValueError("Unexpected record shape")
        source, text = row["source"], row["text"]
        if type(source) is not str or type(text) is not str or source not in _PARTY:
            raise ValueError("Invalid source or text")
        output.append(_read(source, text))
    return output
