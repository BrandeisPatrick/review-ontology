"""Independent, in-memory source support checks for stripped draft claims."""

import datetime
import re
import unicodedata


_PARTIES = {
    "company_register": "Name",
    "payments": "Supplier",
    "contracts_finder": "Awarded to",
    "find_a_tender": "Awarded to",
    "contracts_register": "Supplier",
    "payment_reports": "Company",
    "slavery_register": "Organisation",
    "ownership": "Firm",
}
_NOTICES = {"contracts_finder", "find_a_tender"}
_CONTRACT = "contracts_register"
_ROLES = {
    "formed": ("company",),
    "paid": ("payment",),
    "passage": ("notice",),
    "supplier_date": ("anchor", "company"),
    "supplier_spend": ("anchor", "payment"),
    "supplier_pair": ("anchor", "company", "payment"),
    "supplier_total": ("anchor", "payment", "payment"),
    "fiscal_total": ("payment", "payment"),
    "absent_year": ("company",),
}
_ROW_KEYS = {"source", "text", "firm", "practice", "flags"}
_CLAIM_KEYS = {"op", "refs", "loc", "year", "span"}
_LABELS = set(_PARTIES.values()) | {
    "Formed on", "Total paid", "Title", "Published", "Contract",
    "Start date", "Description",
}
_ISO = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_LOCAL = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
_YEAR = re.compile(r"\bfinancial year ([0-9]{4})[-_/]([0-9]{2})\Z")
_MONEY = re.compile(
    r"GBP (-?)([0-9]+)\.([0-9]{2}) on [0-9]+ lines, [0-9]+ invoice numbers"
)
_WORDS = re.compile(r"[^\W_]+")
_SEPARATORS = re.compile(r";|\||\s+/\s+")
_RESTRICTED = re.compile(
    r"\[[^\]]*(?:\]|\Z)|<[^>]*(?:>|\Z)|\{[^}]*(?:\}|\Z)"
    r"|\b(?:[a-z][a-z0-9+.-]*://|www\.|mailto:|tel:)\S*"
    r"|(?<!\S)[^\s@]*@[^\s@]*"
    r"|\b(?:[a-z0-9-]+\.)+[a-z]{2,}\b\S*"
    r"|\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b\S*"
    r"|(?:\+[\s(]*)?(?:[0-9][()/ .-]*){9,}[0-9]"
    r"|\b(?:phone|telephone|fax|mobile|email|e-mail|contact|tel)\s*:\s*\S+",
    re.IGNORECASE,
)


def _integer(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _day(value):
    if not value:
        return None
    match = _ISO.fullmatch(value)
    if match:
        year, month, day = match.groups()
    else:
        match = _LOCAL.fullmatch(value)
        if not match:
            return None
        day, month, year = match.groups()
    try:
        return datetime.date(int(year), int(month), int(day)).isoformat()
    except ValueError:
        return None


def _period(header):
    match = _YEAR.search(header.strip())
    if match:
        year = int(match.group(1))
        if year and (year + 1) % 100 == int(match.group(2)):
            return year
    return None


def _amount(value):
    match = _MONEY.fullmatch(value or "")
    if not match:
        return None
    sign, pounds, pennies = match.groups()
    try:
        amount = int((pounds + pennies).lstrip("0") or "0")
    except ValueError:
        return None
    return -amount if sign else amount


def _tokens(value):
    normalized = unicodedata.normalize("NFC", value).casefold().replace("&", " and ")
    return tuple(_WORDS.findall(normalized))


def _party(value):
    words = _tokens(value)
    if words[:1] == ("the",):
        words = words[1:]
    return tuple("limited" if word == "ltd" else word for word in words)


def _usable_party(value):
    if not value or "[" in value or "]" in value:
        return False
    if not any(char.isalpha() for char in value):
        return False
    if _SEPARATORS.search(value):
        return False
    words = _party(value)
    return any(any(char.isalpha() for char in word) for word in words if word != "and")


def _single(fields, label):
    values = fields.get(label, ())
    return values[0] if len(values) == 1 and values[0] else None


def _record(row):
    if (not isinstance(row, dict) or set(row) != _ROW_KEYS
            or not isinstance(row["source"], str)
            or not isinstance(row["text"], str)
            or not isinstance(row["practice"], bool)
            or not _integer(row["flags"]) or row["flags"] < 0
            or (row["firm"] is not None
                and (not _integer(row["firm"]) or row["firm"] < 1))):
        raise ValueError("Invalid source row")
    source = row["source"]
    lines = row["text"].splitlines()
    fields = {}
    for line in lines:
        key, colon, value = line.partition(":")
        if colon and key in _LABELS:
            fields.setdefault(key, []).append(value.strip())

    parties = fields.get(_PARTIES.get(source), ())
    if source in _NOTICES:
        parties = [item.partition(",")[0].partition(". Award")[0].strip()
                   for item in parties]
    name = None
    if len(parties) == 1 and _usable_party(parties[0]):
        name = _party(parties[0])
    mentions = {_party(item) for item in parties}
    for item in parties:
        mentions.update(_party(part) for part in _SEPARATORS.split(item))
    info = {
        "practice": row["practice"], "blocked": bool(row["flags"]),
        "firm": row["firm"], "visible_firm": None if row["flags"] & 4 else row["firm"],
        "name": name, "mentions": mentions, "kind": "other",
    }
    if source == "company_register":
        info["kind"] = "company"
        info["formed"] = _day(_single(fields, "Formed on"))
    elif source == "payments":
        info["kind"] = "payment"
        info["period"] = _period(lines[0]) if lines else None
        info["pence"] = _amount(_single(fields, "Total paid"))
    elif source in _NOTICES or source == _CONTRACT:
        notice = source in _NOTICES
        title = "Title" if notice else "Contract"
        date = "Published" if notice else "Start date"
        info["kind"] = "notice" if notice else "contract"
        info["title"] = _single(fields, title)
        info["titles"] = {_tokens(item) for item in fields.get(title, ())}
        info["date_text"] = _single(fields, date)
        info["day"] = _day(info["date_text"])
        info["days"] = {_day(item) for item in fields.get(date, ())} - {None}
        info["description"] = _single(fields, "Description")
        info["descriptions"] = [_tokens(item) for item in fields.get("Description", ())]
        info["excluded"] = [match.span() for match in
                            _RESTRICTED.finditer(info["description"] or "")]
    return info


def _bind(index, key, value):
    # A repeated occurrence on the same row is still one competing row.
    # The row itself can only contribute if its required fields are single.
    if key not in index:
        index[key] = value
    elif index[key] != value:
        index[key] = None


def _index(records, practice):
    scope = {
        "parties": {}, "companies": {}, "periods": set(), "unknown": set(),
        "payments": {}, "titles": {}, "dated": {}, "windows": {},
        "fragment_matches": {},
    }
    for index, row in enumerate(records):
        if practice and not row["practice"]:
            continue
        firm = row["firm"]
        for mention in row["mentions"]:
            if mention:
                _bind(scope["parties"], mention, row["visible_firm"])
        kind = row["kind"]
        if kind == "company":
            _bind(scope["companies"], firm, index)
        elif kind == "payment":
            year = row["period"]
            if year is None:
                scope["unknown"].add(firm)
            else:
                scope["periods"].add(year)
                _bind(scope["payments"], (firm, year), index)
        elif kind in ("notice", "contract"):
            for title in row["titles"]:
                _bind(scope["titles"], (kind, title), index)
                for day in row["days"]:
                    _bind(scope["dated"], (kind, day, title), index)
            # Index all descriptions, even those in unusable or repeated fields.
            for day in row["days"]:
                for words in row["descriptions"]:
                    for pos in range(len(words) - 3):
                        key = (kind, day, words[pos:pos + 4])
                        scope["windows"].setdefault(key, set()).add(index)
    return scope


def _positions(words, phrase):
    width = len(phrase)
    if width:
        for start in range(len(words) - width + 1):
            if words[start] == phrase[0] and words[start:start + width] == phrase:
                yield start


def _contains(words, phrase):
    return next(_positions(words, phrase), None) is not None


def _safe(literal):
    return (bool(literal) and literal.strip() == literal
            and not any(mark in literal for mark in "[]{}<>@\r\n")
            and not _RESTRICTED.search(literal))


def _whole(text, start, end, excluded):
    if (start and (unicodedata.category(text[start]).startswith("M")
                   or (text[start - 1].isalnum() and text[start].isalnum()))):
        return False
    if (end < len(text) and (unicodedata.category(text[end]).startswith("M")
                             or (text[end - 1].isalnum() and text[end].isalnum()))):
        return False
    return not any(left < end and right > start for left, right in excluded)


def _literal_ranges(text, literal, excluded):
    start = text.find(literal)
    while start >= 0:
        end = start + len(literal)
        if _whole(text, start, end, excluded):
            yield start, end
        start = text.find(literal, start + 1)


def _fragment_unique(scope, records, kind, day, words, reference):
    key = (kind, day, words)
    matches = scope["fragment_matches"]
    if key not in matches:
        matches[key] = None
        # Matching rows must contain every four-token window. Search the
        # smallest posting list, then verify the entire consecutive sequence.
        candidates = None
        for pos in range(len(words) - 3):
            window = (kind, day, words[pos:pos + 4])
            hits = scope["windows"].get(window, ())
            if candidates is None or len(hits) < len(candidates):
                candidates = hits
        for index in candidates:
            if any(_contains(desc, words) for desc in records[index]["descriptions"]):
                if matches[key] is not None:
                    matches[key] = None
                    break
                matches[key] = index
    return matches[key] == reference


def _located(scope, records, reference, loc):
    if (not isinstance(loc, list) or len(loc) != 2
            or not all(isinstance(item, str) for item in loc)):
        return False
    mode, literal = loc
    row = records[reference]
    kind = row["kind"]
    if kind in ("company", "payment"):
        return mode == "firm" and literal == ""
    if not row["title"] or not _safe(literal):
        return False
    words = _tokens(literal)
    title = _tokens(row["title"])
    if not words or not title:
        return False
    if mode == "title":
        return (literal == row["title"]
                and scope["titles"].get((kind, words)) == reference)
    day = row["day"]
    if not day:
        return False
    if mode == "dated":
        return (literal == row["title"]
                and scope["dated"].get((kind, day, words)) == reference)
    if mode != "fragment" or not 4 <= len(words) <= 14 or _contains(words, title):
        return False
    desc = row["description"]
    if not desc or next(_literal_ranges(desc, literal, row["excluded"]), None) is None:
        return False
    return _fragment_unique(scope, records, kind, day, words, reference)


def _extract(row, span, loc):
    desc = row["description"]
    if (not desc or not isinstance(span, list) or len(span) != 2
            or not all(_integer(n) for n in span)):
        return None
    start, end = span
    if not 0 <= start < end <= len(desc):
        return None
    term = desc[start:end]
    words = _tokens(term)
    if (not 1 <= len(words) <= 8 or not _safe(term)
            or not _whole(desc, start, end, row["excluded"])):
        return None
    if sum(1 for _ in _positions(row["descriptions"][0], words)) != 1:
        return None
    mode, literal = loc
    if _contains(_tokens(literal), words):
        return None
    if mode in ("dated", "fragment") and _contains(_tokens(row["date_text"]), words):
        return None
    if mode == "fragment":
        for left, right in _literal_ranges(desc, literal, row["excluded"]):
            if left < end and right > start:
                return None
    return term


def _result(status, answer=None):
    return {"status": status, "answer": answer}


def _check(claim, refs, records, scope):
    if not refs or set(claim) != _CLAIM_KEYS:
        return _result("format")
    op = claim["op"]
    if not isinstance(op, str) or op not in _ROLES:
        return _result("role")
    roles = _ROLES[op]
    if len(refs) != len(roles) or len(set(refs)) != len(refs):
        return _result("role")
    if op != "absent_year" and claim["year"] is not None:
        return _result("period")
    if op != "passage" and claim["span"] != "":
        return _result("term")
    first = records[refs[0]]
    firm = first["firm"]
    name = first["name"]
    for ref, role in zip(refs, roles):
        row = records[ref]
        if not (role == row["kind"]
                or (role == "anchor" and row["kind"] in ("notice", "contract"))):
            return _result("role")
        if row["blocked"] or not firm or row["firm"] != firm:
            return _result("scope")
        if not row["name"]:
            return _result("format")
        if row["name"] != name or scope["parties"].get(name) != firm:
            return _result("collision")
        if role == "company" and scope["companies"].get(firm) != ref:
            return _result("collision")
    if not _located(scope, records, refs[0], claim["loc"]):
        return _result("locator")

    if op == "passage":
        term = _extract(first, claim["span"], claim["loc"])
        return _result("ok", term) if term else _result("term")
    if op == "absent_year":
        year = claim["year"]
        if (not _integer(year) or year not in scope["periods"]
                or firm in scope["unknown"] or (firm, year) in scope["payments"]):
            return _result("period")
        return _result("absence_pending")

    formed = None
    payments = []
    for ref in refs:
        row = records[ref]
        if row["kind"] == "company":
            formed = row["formed"]
            if not formed:
                return _result("format")
        elif row["kind"] == "payment":
            year = row["period"]
            if (firm in scope["unknown"]
                    or scope["payments"].get((firm, year)) != ref
                    or (payments and year <= payments[-1][0])):
                return _result("period")
            if row["pence"] is None:
                return _result("format")
            payments.append((year, row["pence"]))
    if len(payments) == 2:
        total = payments[0][1] + payments[1][1]
        if not total or any(100 * abs(amount) <= abs(total) for _, amount in payments):
            return _result("arithmetic")
        try:
            str(total)
        except ValueError:
            return _result("arithmetic")
        return _result("ok", total)
    if formed and payments:
        return _result("ok", [formed, payments[0][1]])
    return _result("ok", formed if formed else payments[0][1])


def process(payload):
    """Check claims in order, without access to submitted answers or wording."""
    if (not isinstance(payload, dict) or set(payload) != {"rows", "claims"}
            or not isinstance(payload["rows"], list)
            or not isinstance(payload["claims"], list)):
        raise ValueError("Invalid validation payload")
    records = [_record(row) for row in payload["rows"]]
    results = [{} for _ in payload["claims"]]
    for size in ("main", "practice"):
        practice = size == "practice"
        scope = _index(records, practice)
        for result, claim in zip(results, payload["claims"]):
            refs = claim.get("refs") if isinstance(claim, dict) else None
            if (not isinstance(refs, list) or not refs
                    or any(not _integer(ref) or ref < 0 or ref >= len(records)
                           for ref in refs)):
                result[size] = _result("format")
            elif practice and any(not records[ref]["practice"] for ref in refs):
                result[size] = None
            else:
                result[size] = _check(claim, refs, records, scope)
    return results
