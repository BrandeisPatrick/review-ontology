"""Independent extraction of visible ledger fields, with no identity inference."""

from datetime import date


PARTY = {
    "contracts_register": "Supplier",
    "payments": "Supplier",
    "company_register": "Name",
    "payment_reports": "Company",
    "ownership": "Firm",
    "slavery_register": "Organisation",
    "contracts_finder": "Awarded to",
    "find_a_tender": "Awarded to",
}
BASIS = {
    "contracts_register": "Start date",
    "company_register": "Formed on",
    "contracts_finder": "Published",
    "find_a_tender": "Published",
}
HEADER_PREFIX = {
    "contracts_register": "Contracts register entry, Trafford Council, ",
    "find_a_tender": "Public notice, Find a Tender ",
    "payments": "Payments summary, Trafford Council, financial year ",
}
HEADER_EXACT = {
    "contracts_finder": "Public notice, Contracts Finder",
    "company_register": "Company record",
}


def digits(value):
    return value.isascii() and value.isdecimal()


def day(value):
    if len(value) == 10 and value[4] == value[7] == "-":
        y, m, d = value[:4], value[5:7], value[8:]
    else:
        parts = value.split("/", 2)
        if len(parts) != 3:
            return None
        d, m, y = parts
        if len(y) != 4 or not (1 <= len(m) <= 2 and 1 <= len(d) <= 2):
            return None
    if not all(digits(v) for v in (y, m, d)):
        return None
    try:
        return date(int(y), int(m), int(d)).isoformat()
    except ValueError:
        return None


def previous(value):
    # Only the last suffix can delimit a date. Names can contain parentheses.
    name, marker, suffix = value.rpartition(" (until ")
    if not marker or not name.strip() or not suffix.endswith(")"):
        return ["", None]
    raw = suffix[:-1]
    if not raw or "(" in raw or ")" in raw:
        return ["", None]
    return [name.strip(), day(raw.strip())]


def header(source, first):
    if source in HEADER_PREFIX:
        return first.startswith(HEADER_PREFIX[source])
    if source in HEADER_EXACT:
        return first == HEADER_EXACT[source]
    return None


def fiscal_year(first):
    prefix, marker, years = first.rpartition("financial year ")
    if not marker or len(years) != 7 or years[4] not in "-/_":
        return None
    if not digits(years[:4]) or not digits(years[5:]):
        return None
    start = int(years[:4])
    if 1000 <= start <= 9998 and (start + 1) % 100 == int(years[5:]):
        return start
    return None


def pence(value):
    negative = value.startswith("-")
    whole, dot, fraction = value.removeprefix("-").partition(".")
    if not dot or len(fraction) != 2 or not digits(whole) or not digits(fraction):
        return None
    amount = 100 * int(whole.lstrip("0") or "0") + int(fraction)
    return -amount if negative else amount


def total_paid(values):
    if len(values) != 1:
        return None
    line = values[0]
    if not line.startswith("GBP ") or not line.endswith(" invoice numbers"):
        return None
    body = line.removeprefix("GBP ").removesuffix(" invoice numbers")
    amount, on, counts = body.partition(" on ")
    lines, sep, invoices = counts.partition(" lines, ")
    if on and sep and digits(lines) and digits(invoices):
        return pence(amount)
    return None


def by_month(values):
    if len(values) != 1:
        return []
    entries = []
    for item in values[0].split(";"):
        period, space, amount = item.strip().partition(" ")
        if not space or len(period) != 7 or period[4] != "-":
            return []
        if not digits(period[:4]) or not digits(period[5:]):
            return []
        if int(period[:4]) < 1000 or not 1 <= int(period[5:]) <= 12:
            return []
        amount = pence(amount)
        if amount is None:
            return []
        entries.append([period, amount])
    return entries


def consistent(year, total, entries):
    if year is None or total is None or not entries:
        return False
    # Validated YYYY-MM pairs sort chronologically, including the year rollover.
    start, end = str(year) + "-04", str(year + 1) + "-03"
    seen = set()
    balance = 0
    for period, amount in entries:
        if period in seen or not start <= period <= end:
            return False
        seen.add(period)
        balance += amount
    return balance == total


def extract(source, text):
    lines = text.splitlines()
    first_line = lines[0].strip() if lines else ""
    result = {
        "parties": [], "also": [], "former": [], "basis": [],
        "header": header(source, first_line), "year": None, "total": None,
        "months": [], "consistent": None, "first": None,
    }
    totals, monthly = [], []
    for line in lines:
        label, colon, value = line.partition(":")
        if not colon:
            continue
        value = value.strip()
        if label == PARTY[source]:
            if label == "Awarded to":
                value = value.partition(",")[0].partition(". Award")[0].strip()
            result["parties"].append(value)
        elif label == BASIS.get(source):
            result["basis"].append(day(value))
        elif source == "company_register" and label == "Earlier name":
            result["former"].append(previous(value))
        elif source == "payments":
            if label == "Also written":
                result["also"].extend(part.strip() for part in value.split(";"))
            elif label == "Total paid":
                totals.append(value)
            elif label == "By month":
                monthly.append(value)
    if source == "payments":
        year = fiscal_year(first_line)
        total = total_paid(totals)
        entries = by_month(monthly)
        result["year"] = year
        result["total"] = total
        result["months"] = entries
        result["consistent"] = consistent(year, total, entries)
        if result["consistent"]:
            result["first"] = min((period for period, amount in entries if amount > 0),
                                  default=None)
    return result


def process(payload):
    if type(payload) is not dict or payload.keys() != {"rows"}:
        raise ValueError
    rows = payload["rows"]
    if type(rows) is not list or len(rows) > 2717:
        raise ValueError
    results = []
    for row in rows:
        if type(row) is not dict or row.keys() != {"source", "text"}:
            raise ValueError
        source, text = row["source"], row["text"]
        if type(source) is not str or source not in PARTY or type(text) is not str:
            raise ValueError
        results.append(extract(source, text))
    return results
