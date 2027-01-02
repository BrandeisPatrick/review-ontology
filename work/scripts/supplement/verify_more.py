"""Independent record checks for supplementary claims."""

import datetime
import re
import unicodedata


_PARTY = {
    "company_register": "Name",
    "contracts_finder": "Awarded to",
    "find_a_tender": "Awarded to",
    "contracts_register": "Supplier",
    "payments": "Supplier",
    "payment_reports": "Company",
    "slavery_register": "Organisation",
    "ownership": "Firm",
}
_NOTICES = ("contracts_finder", "find_a_tender")
_SEPARATORS = r"[;|/；｜／∕⁄¦]"
_CONTACT = (
    r"(?i)(?:(?<!\w)(tel(?:ephone)?|phone|mob(?:ile)?|fax|call|contact|"
    r"direct line|ext(?:ension)?)\b(?:\s+(?:no|number)\b)?[.:=#\s-]*)?"
    r"(?:\+\s*)?\(?\d(?:[\d.()\s/-]*\d)?"
)
_WEB = (
    r"(?i)@|://|//|\b(?:https?|ftp|mailto|tel):|\bwww\.|"
    r"[\w-]\.[^\W\d_]{2,}(?!\w)|\b(?:redacted|masked|placeholder)\b|"
    r"\*{3}|#{3}|\bx{3,}\b"
)
_EMPTY = {
    "na", "n a", "none", "nil", "null", "unknown", "tba", "tbc", "tbd",
    "not applicable", "not available", "not known", "not stated", "not given",
    "not disclosed", "not provided", "not specified", "to be confirmed",
    "to be announced", "redacted", "withheld", "masked", "undisclosed",
}


def _integer(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _tokens(text):
    folded = unicodedata.normalize("NFC", text).casefold().replace("&", " and ")
    return tuple(re.findall(r"[^\W_]+", folded))


def _present(text):
    key = " ".join(_tokens(text))
    return bool(key) and key not in _EMPTY


def _one(fields, label):
    values = fields.get(label, ())
    if len(values) == 1 and _present(values[0]):
        return values[0]
    return ""


def _party(text):
    tokens = _tokens(text)
    if tokens and tokens[0] == "the":
        tokens = tokens[1:]
    return tuple("limited" if t == "ltd" else t for t in tokens)


def _valid_party(text, key):
    literal = re.findall(r"[^\W_]+", unicodedata.normalize("NFC", text).casefold())
    if literal and literal[0] == "the":
        literal = literal[1:]
    return ("[" not in text and "]" not in text and _present(text)
            and " ".join(key) not in _EMPTY
            and any(ch.isalpha() for word in literal for ch in word))


def _risks(text):
    # Match on the original character positions. Folding is only used for
    # classifying entire tokens and never for indexing the original text.
    ranges = []
    depth = 0
    left = 0
    for pos, char in enumerate(text):
        if char in "[{<【［〈｛":
            if not depth:
                left = pos
            depth += 1
        elif char in "]}>】］〉｝":
            if depth:
                depth -= 1
                if not depth:
                    ranges.append((left, pos + 1))
            else:
                ranges.append((0, pos + 1))
    if depth:
        ranges.append((left, len(text)))
    for part in re.finditer(r"\S+", text):
        token = unicodedata.normalize("NFKC", part.group())
        if (re.search(_WEB, token)
                or any(unicodedata.category(c) in ("Cc", "Cf", "Cs") for c in token)):
            ranges.append(part.span())
    for number in re.finditer(_CONTACT, text):
        if number.group(1) or sum(c.isdigit() for c in number.group()) >= 7:
            ranges.append(number.span())
    return ranges


def _day(value):
    iso = re.fullmatch(r"([0-9]{4})-([0-9]{2})-([0-9]{2})", value)
    if iso:
        y, m, d = iso.groups()
    else:
        local = re.fullmatch(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})", value)
        if not local:
            return None
        d, m, y = local.groups()
    try:
        return datetime.date(int(y), int(m), int(d))
    except ValueError:
        return None


def _fiscal(header):
    match = re.search(r"(?<!\w)financial year ([0-9]{4})[-_/]([0-9]{2})\Z",
                      header.strip())
    if match:
        start = int(match.group(1))
        if 1 <= start < 9999 and (start + 1) % 100 == int(match.group(2)):
            return start
    return None


def _parse(row):
    source = row["source"]
    lines = row["text"].splitlines()
    fields = {}
    for line in lines:
        label, sep, value = line.partition(":")
        if sep:
            fields.setdefault(label, []).append(value.strip())

    names = []
    keys = set()
    label = _PARTY.get(source)
    for raw in fields.get(label, ()):
        # Keep explicit repeated labels even after a metadata suffix.
        for value in raw.split(label + ":"):
            if source in _NOTICES:
                value = value.partition(",")[0].partition(". Award")[0].strip()
            keys.add(_party(value))
            for part in re.split(_SEPARATORS, value):
                name = part.strip()
                names.append(name)
                keys.add(_party(name))
    visible = None
    if len(names) == 1:
        key = _party(names[0])
        if _valid_party(names[0], key):
            visible = key

    firm = row["firm"]
    if not _integer(firm) or firm < 1:
        firm = None
    return {
        "source": source,
        "practice": row["practice"] is True,
        "firm": firm,
        "eligible": firm is not None and _integer(row["flags"]) and row["flags"] == 0,
        "visible": visible,
        "trusted": visible is not None and _integer(row["flags"]) and not (row["flags"] & 4),
        "keys": keys,
        "lines": lines,
        "fields": fields,
        "year": _fiscal(lines[0]) if source == "payments" and lines else None,
    }


def _inventory(records, practice):
    parties = {}
    registrations = {}
    summaries = {}
    notices = {}
    for item in records:
        if practice and not item["practice"]:
            continue
        firm = item["firm"]
        for key in item["keys"]:
            if key:
                parties.setdefault(key, set()).add(firm if item["trusted"] else None)
        source = item["source"]
        if source == "company_register":
            registrations[firm] = registrations.get(firm, 0) + 1
        elif source == "payments":
            pair = (firm, item["year"])
            summaries[pair] = summaries.get(pair, 0) + 1
        elif source in _NOTICES:
            fields = item["fields"]
            titles = {_tokens(value) for value in fields.get("Title", ())}
            days = {_day(value) for value in fields.get("Published", ())}
            # A malformed row may still name an otherwise valid locator.
            for title in titles:
                for day in days:
                    if day and title:
                        key = (title, day)
                        notices[key] = notices.get(key, 0) + 1
    return parties, registrations, summaries, notices


def _lexicon(groups):
    lookup = {}
    for number, phrases in enumerate(groups):
        if not isinstance(phrases, list) or not phrases:
            continue
        if any(not isinstance(phrase, str) or
               not re.fullmatch(r"[a-z0-9]+(?: [a-z0-9]+)*", phrase)
               for phrase in phrases):
            continue
        for phrase in phrases:
            key = tuple(phrase.split())
            lengths = lookup.setdefault(key[0], {})
            words = lengths.setdefault(len(key), {})
            words.setdefault(key, set()).add(number)
    return lookup


def _intervals(tokens, lookup):
    # Starts increase monotonically. A later hit extending beyond the first
    # start's longest interval can never be contained together with it.
    found = {}
    for start, word in enumerate(tokens):
        if word not in lookup:
            continue
        for length, phrases in lookup[word].items():
            end = start + length
            for group in phrases.get(tokens[start:end], ()):
                if group not in found:
                    found[group] = (start, end)
                elif found[group] is not None:
                    left, right = found[group]
                    if start == left:
                        found[group] = (left, max(right, end))
                    elif end > right:
                        found[group] = None
    return found


def _literal(description, tokens, start, end, risks):
    phrase = " ".join(tokens[start:end])
    pattern = r"(?<!\w)(?ai:" + re.escape(phrase) + r")(?!\w)"
    for hit in re.finditer(pattern, description):
        if any(left < hit.end() and right > hit.start() for left, right in risks):
            continue
        # Python word boundaries alone can split a combining sequence.
        if hit.end() < len(description) and unicodedata.category(description[hit.end()]).startswith("M"):
            continue
        # Case folding and NFC can change lengths. Confirm the full context
        # instead of treating normalized offsets as original character offsets.
        if (_tokens(description[:hit.start()]) == tokens[:start]
                and _tokens(description[hit.end():]) == tokens[end:]):
            return hit.group()
    return None


def _in_other_text(parts, phrase):
    for words in parts:
        for offset, token in enumerate(words):
            if token == phrase[0] and words[offset:offset + len(phrase)] == phrase:
                return True
    return False


def _description(item, lookup):
    text = _one(item["fields"], "Description")
    if not text:
        return None
    words = re.findall(r"[^\W_]+", unicodedata.normalize("NFC", text))
    tokens = _tokens(text)
    found = {}
    if sum(word.isalpha() for word in words) >= 8:
        found = _intervals(tokens, lookup)
    # Retain the label and other fields, excluding only the value of the
    # exact field. Another field may itself contain the same label string.
    for pos, line in enumerate(item["lines"]):
        if line.startswith("Description:"):
            before = "\n".join(item["lines"][:pos] + ["Description:"])
            after = "\n".join(item["lines"][pos + 1:])
            return text, tokens, found, (_tokens(before), _tokens(after)), _risks(text)
    return None


def _result(status, answer=None):
    return {"status": status, "answer": answer}


def _notice(item, claim, notices, lookup, cache):
    fields = item["fields"]
    title = _one(fields, "Title")
    if not title or claim["loc"] != title:
        return _result("locator")
    day = _day(_one(fields, "Published"))
    if not day:
        return _result("period")
    if notices.get((_tokens(title), day)) != 1:
        return _result("collision")

    ref = claim["refs"][0]
    if ref not in cache:
        cache[ref] = _description(item, lookup)
    if cache[ref] is None:
        return _result("format")
    text, tokens, found, outside, risks = cache[ref]
    span = found.get(claim["group"])
    if span is None:
        return _result("term")
    start, end = span
    if _in_other_text(outside, tokens[start:end]):
        return _result("term")
    answer = _literal(text, tokens, start, end, risks)
    if answer is None:
        return _result("term")
    return _result("ok", answer)


def _months(payment, formed):
    fields = payment["fields"]
    annual = re.fullmatch(
        r"GBP (-?[0-9]+)\.([0-9]{2}) on [0-9]+ lines, [0-9]+ invoice numbers",
        _one(fields, "Total paid"))
    monthly = _one(fields, "By month")
    if not annual or not monthly:
        return _result("format")
    origin = 12 * formed.year + formed.month
    april = 12 * payment["year"] + 4
    amounts = {}
    try:
        stated = int(annual.group(1) + annual.group(2))
        for entry in monthly.split(";"):
            part = re.fullmatch(r"([0-9]{4})-([0-9]{2}) (-?[0-9]+)\.([0-9]{2})",
                                entry.strip())
            if not part:
                return _result("format")
            year, month = int(part.group(1)), int(part.group(2))
            index = 12 * year + month
            if not 1 <= month <= 12 or not april <= index < april + 12 or index < origin:
                return _result("period")
            if index in amounts:
                return _result("collision")
            amounts[index] = int(part.group(3) + part.group(4))
    except ValueError:
        return _result("format")
    if sum(amounts.values()) != stated:
        return _result("arithmetic")
    positive = [index for index, amount in amounts.items() if amount > 0]
    if not positive:
        return _result("arithmetic")
    first = min(positive)
    year, month = divmod(first - 1, 12)
    return _result("ok", [f"{year:04d}-{month + 1:02d}", first - origin])


def _age(company, payment, locator, registrations, summaries):
    fields = company["fields"]
    if _one(fields, "Name") != locator:
        return _result("locator")
    firm = company["firm"]
    if registrations.get(firm) != 1:
        return _result("collision")
    formed = _day(_one(fields, "Formed on"))
    year = payment["year"]
    if not formed or not year or (firm, None) in summaries:
        return _result("period")
    if summaries.get((firm, year)) != 1:
        return _result("collision")
    return _months(payment, formed)


def _check(records, index, claim, lookup, cache):
    parties, registrations, summaries, notices = index
    locator = claim["loc"]
    if _risks(locator) or any(unicodedata.category(c) == "Cc" for c in locator):
        return _result("locator")
    selected = [records[ref] for ref in claim["refs"]]
    first = selected[0]
    if claim["op"] == "term":
        if first["source"] not in _NOTICES:
            return _result("role")
    elif first["source"] != "company_register" or selected[1]["source"] != "payments":
        return _result("role")
    for item in selected:
        if not item["eligible"] or item["firm"] != first["firm"]:
            return _result("scope")
        if not item["visible"] or item["visible"] != first["visible"]:
            return _result("role")
        if parties.get(item["visible"]) != {item["firm"]}:
            return _result("collision")
    if claim["op"] == "term":
        return _notice(first, claim, notices, lookup, cache)
    return _age(first, selected[1], claim["loc"], registrations, summaries)


def _shape(claim, groups):
    if set(claim) != {"op", "refs", "loc", "group"} or not isinstance(claim["loc"], str):
        return False
    group = claim["group"]
    refs = claim["refs"]
    if claim["op"] == "term":
        return len(refs) == 1 and _integer(group) and 0 <= group < len(groups)
    return claim["op"] == "age" and group is None and len(refs) == 2 and refs[0] != refs[1]


def process(payload):
    rows, groups, claims = payload["rows"], payload["groups"], payload["claims"]
    records = [_parse(row) for row in rows]
    lookup = _lexicon(groups)
    main = _inventory(records, False)
    practice = _inventory(records, True)
    cache = {}
    results = []
    for claim in claims:
        refs = claim.get("refs") if isinstance(claim, dict) else None
        usable = (isinstance(refs, list) and bool(refs)
                  and all(_integer(i) and 0 <= i < len(records) for i in refs))
        small = usable and all(records[i]["practice"] for i in refs)
        if not usable or not _shape(claim, groups):
            full = _result("role")
            subset = _result("role") if small else None
        else:
            full = _check(records, main, claim, lookup, cache)
            subset = _check(records, practice, claim, lookup, cache) if small else None
        results.append({"main": full, "practice": subset})
    return results
