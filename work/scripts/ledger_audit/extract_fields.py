"""Read only the labelled fields specified for each masked source."""

from datetime import date
import re


PARTY = {
    "contracts_register": "Supplier",
    "contracts_finder": "Awarded to",
    "find_a_tender": "Awarded to",
    "payments": "Supplier",
    "company_register": "Name",
    "payment_reports": "Company",
    "ownership": "Firm",
    "slavery_register": "Organisation",
}
BASIS = {
    "contracts_register": "Start date",
    "contracts_finder": "Published",
    "find_a_tender": "Published",
    "company_register": "Formed on",
}
EXACT = {
    "contracts_finder": "Public notice, Contracts Finder",
    "company_register": "Company record",
}
PREFIX = {
    "contracts_register": "Contracts register entry, Trafford Council, ",
    "find_a_tender": "Public notice, Find a Tender ",
    "payments": "Payments summary, Trafford Council, financial year ",
}

ISO = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
BRITISH = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
YEAR = re.compile(r"financial year ([0-9]{4})[-/_]([0-9]{2})\Z")
AMOUNT = r"(-?[0-9]+\.[0-9]{2})"
TOTAL = re.compile(r"GBP " + AMOUNT + r" on [0-9]+ lines, [0-9]+ invoice numbers")
MONTH = re.compile(r"([1-9][0-9]{3}-(?:0[1-9]|1[0-2])) " + AMOUNT)


def day(value):
    match = ISO.fullmatch(value)
    if match:
        year, month, number = match.groups()
    else:
        match = BRITISH.fullmatch(value)
        if not match:
            return None
        number, month, year = match.groups()
    try:
        return date(int(year), int(month), int(number)).isoformat()
    except ValueError:
        return None


def former(value):
    # A parenthesis can be part of a name. Only the final suffix conveys a date.
    name, marker, tail = value.rpartition(" (until ")
    when = tail[:-1]
    if (not marker or not name.strip() or not tail.endswith(")") or not when
            or "(" in when or ")" in when):
        return ["", None]
    return [name.strip(), day(when.strip())]


def fiscal_year(line):
    match = YEAR.search(line)
    if match:
        year, suffix = map(int, match.groups())
        if 1000 <= year <= 9998 and (year + 1) % 100 == suffix:
            return year
    return None


def pence(amount):
    # Both callers require exactly two fractional digits and a single dot.
    digits = amount.removeprefix("-").replace(".", "").lstrip("0")
    magnitude = int(digits or "0")
    return -magnitude if amount.startswith("-") else magnitude


def paid(values):
    if len(values) == 1:
        match = TOTAL.fullmatch(values[0])
        if match:
            return pence(match.group(1))
    return None


def schedule(values):
    if len(values) != 1:
        return []
    entries = []
    for token in values[0].split(";"):
        match = MONTH.fullmatch(token.strip())
        if not match:
            return []
        entries.append([match.group(1), pence(match.group(2))])
    return entries


def reconcile(year, total, months):
    if year is None or total is None or not months:
        return False
    start, end = str(year) + "-04", str(year + 1) + "-03"
    seen = set()
    balance = 0
    for period, amount in months:
        if period in seen or not start <= period <= end:
            return False
        seen.add(period)
        balance += amount
    return balance == total


def extract(source, text):
    lines = text.splitlines()
    line = lines[0].strip() if lines else ""
    header = None
    if source in EXACT:
        header = line == EXACT[source]
    elif source in PREFIX:
        header = line.startswith(PREFIX[source])

    fields = {PARTY[source]: []}
    if source in BASIS:
        fields[BASIS[source]] = []
    if source == "company_register":
        fields["Earlier name"] = []
    if source == "payments":
        fields.update({"Also written": [], "Total paid": [], "By month": []})
    for raw in lines:
        label, colon, value = raw.partition(":")
        if colon and label in fields:
            fields[label].append(value.strip())

    parties = fields[PARTY[source]]
    if PARTY[source] == "Awarded to":
        parties = [re.split(r",|\. Award", value, maxsplit=1)[0].strip()
                   for value in parties]
    result = {
        "parties": parties,
        "also": [],
        "former": [former(value) for value in fields.get("Earlier name", [])],
        "basis": [day(value) for value in fields.get(BASIS.get(source), [])],
        "header": header,
        "year": None,
        "total": None,
        "months": [],
        "consistent": None,
        "first": None,
    }
    if source == "payments":
        result["also"] = [part.strip() for value in fields["Also written"]
                          for part in value.split(";")]
        year = result["year"] = fiscal_year(line)
        total = result["total"] = paid(fields["Total paid"])
        months = result["months"] = schedule(fields["By month"])
        result["consistent"] = reconcile(year, total, months)
        if result["consistent"]:
            result["first"] = min((period for period, amount in months if amount > 0),
                                  default=None)
    return result


def process(payload):
    if type(payload) is not dict or payload.keys() != {"rows"}:
        raise ValueError
    rows = payload["rows"]
    if type(rows) is not list or len(rows) > 2717:
        raise ValueError
    for row in rows:
        if (type(row) is not dict or row.keys() != {"source", "text"}
                or type(row["source"]) is not str or type(row["text"]) is not str
                or row["source"] not in PARTY):
            raise ValueError
    return [extract(row["source"], row["text"]) for row in rows]
