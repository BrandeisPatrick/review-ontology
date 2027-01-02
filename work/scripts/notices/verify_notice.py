"""Independent in-memory checks of claims about notice prose."""
import datetime
import re
import unicodedata


NOTICES = frozenset(("contracts_finder", "find_a_tender"))
PARTY = {
    "contracts_finder": "Awarded to", "find_a_tender": "Awarded to",
    "contracts_register": "Supplier", "company_register": "Name",
    "payments": "Supplier", "payment_reports": "Company",
    "slavery_register": "Organisation", "ownership": "Firm",
}
TYPES = frozenset((
    "Academy Act Agency Agreement Alliance Authority Board Building Centre College "
    "Council Court Department Framework Fund Hospital Hub Library Network Park "
    "Programme Project Regulations Road Scheme School Service Services Station "
    "Strategy Street System Trust University Works"
).split())
BANNED = frozenset((
    "A An Our We This That These Those Its Their To Of For On In As With At And "
    "From By Is Under Provision Procurement Supply Contract Delivery New Proposed"
).split())
ADDRESS_FORMS = frozenset("mr mrs ms miss dr prof sir lady".split())
CONNECTORS = frozenset(("of", "for", "in", "and", "to", "on", "the", "&"))
BOUNDARY_EXCEPTIONS = "'‘’ʼ/_-‐‑"
CAPITAL = re.compile(r"(?:[A-Z][a-z]+|[A-Z]{2,})")
CUE = re.compile(r"[A-Z]{2,7}")
PHRASE = re.compile(r"[a-z0-9]+(?: [a-z0-9]+)*")
WORD = re.compile(r"[^\W_]+")
ORIGINAL = re.compile(r"[^\W_]+|&")
MENTION = re.compile(r"\(([A-Z]{2,7})\)")
ISO = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
LOCAL = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
HEADING = re.compile(r"[A-Za-z][A-Za-z0-9 /_-]{0,54}:")
LOT = re.compile(r"Lot [A-Za-z0-9._-]+")
END_SECTION = re.compile(r"(?:Lot [A-Za-z0-9._-]+ award criteria:|Contract signed\b)")
UNSAFE = re.compile(
    r"[\[\]@\x00-\x08\x0b-\x1f]|://|\b(?:www\.|mailto:|tel:|https?:)|"
    r"\b[a-z0-9][a-z0-9-]{0,62}\.[a-z]{2,63}\b|"
    r"\b(?:contact(?:s|ed|ing)?|e[ -]?mail|phone|telephone|mobile phone|fax|tel|"
    r"(?:call|ring|write to) (?:us|me|the team)|"
    r"redacted|placeholder|withheld|unknown|masked)\b|"
    r"(?<!\d)(?:\+?\d[ ().-]{0,3}){9,}\d(?!\d)", re.IGNORECASE)
IDENTIFIER = re.compile(
    r"\b(?:identifier|id|reference|ref|uuid|urn)\b\s*(?:no\.?\s*)?"
    r"(?:[=:#-]\s*)?[a-z0-9_/-]*\d", re.IGNORECASE)
EMPTY = frozenset((
    "n a", "na", "none", "nil", "null", "tbc", "tba", "tbd", "unspecified",
    "unavailable", "not known", "not available", "not provided", "not specified",
    "not applicable", "not supplied", "no data", "to be confirmed", "undisclosed",
    "unknown", "redacted", "masked", "withheld", "not disclosed", "not stated",
    "to be announced", "placeholder",
))


def words(text):
    return WORD.findall(unicodedata.normalize("NFC", text).casefold().replace("&", " and "))


def unusable(text):
    if UNSAFE.search(text) or IDENTIFIER.search(text):
        return True
    tokens = words(text)
    return not any(c.isalpha() for t in tokens for c in t) or " ".join(tokens) in EMPTY


def day(text):
    match = ISO.fullmatch(text)
    if match:
        y, m, d = map(int, match.groups())
    else:
        match = LOCAL.fullmatch(text)
        if not match:
            return None
        d, m, y = map(int, match.groups())
    try:
        return datetime.date(y, m, d)
    except ValueError:
        return None


def party_key(value):
    parts = words(value)
    if parts and parts[0] == "the":
        parts = parts[1:]
    return tuple("limited" if p == "ltd" else p for p in parts)


def fields(lines, source):
    """Keep every party occurrence, including prefixes on multi-award rows."""
    label = PARTY[source]
    values = {label: []}
    if source in NOTICES:
        values.update({"Title": [], "Published": [], "Description": []})
    for number, line in enumerate(lines):
        head, sep, tail = line.partition(":")
        if sep and head in values:
            if head == "Awarded to":
                tail = tail.partition(",")[0].partition(". Award")[0]
            values[head].append((number, tail.strip()))
    return values


def index_size(rows, small, needed):
    """Index all competitors. Repeated fields form a product within each row."""
    owners, titles, records = {}, {}, {}
    for i, row in enumerate(rows):
        if small and not row["practice"]:
            continue
        source = row["source"]
        info = fields(row["text"].splitlines(), source)
        for _, name in info[PARTY[source]]:
            key = party_key(name)
            if key:
                firm = row["firm"]
                if key not in owners:
                    owners[key] = firm
                elif owners[key] != firm:
                    owners[key] = None
        if source not in NOTICES:
            continue
        days = {day(value) for _, value in info["Published"]}
        days.discard(None)
        if days:
            for title in {tuple(words(value)) for _, value in info["Title"]}:
                if title:
                    titles.setdefault(title, []).append((i, days))
        if i in needed:
            records[i] = info
    return owners, titles, records


def prose(lines, start, end):
    """Do not concatenate physical lines or resume after an unrelated field."""
    yield False, lines[start].partition(":")[2].strip(), not UNSAFE.search(lines[start])
    active = True
    for line in lines[start + 1:end]:
        field, sep, body = line.partition(":")
        if sep and field in ("More details", "Notice note"):
            active = True
            text = body.strip()
        elif sep and LOT.fullmatch(field):
            active = True
            text = body.partition(".")[2].strip()
        elif END_SECTION.match(line) or HEADING.match(line):
            active = False
            continue
        elif active:
            text = line.strip()
        else:
            continue
        if text:
            # A redacted or unsafe lot heading also disqualifies its remainder.
            # Still pass the remainder through the ambiguity checks.
            yield True, text, not UNSAFE.search(line)


def prior(line, end):
    """One token ending exactly at end. Return its start and original text."""
    start = end
    if start and line[start - 1] == "&":
        start -= 1
    else:
        while start and line[start - 1].isalnum():
            start -= 1
    return start, line[start:end]


def clipped(line, start, named):
    if not start:
        return False
    ch = line[start - 1]
    if ch.isalnum() or ch in BOUNDARY_EXCEPTIONS:
        return True
    if not ch.isspace():
        return named and ch == "&"
    _, before = prior(line, len(line[:start].rstrip()))
    if before and before[0].isupper() and before != "The":
        return True
    return named and before != "the" and before in CONNECTORS


def expansion(line, pos, cue):
    """Work backwards from the exact parentheses, accounting for every initial."""
    if pos < 2 or line[pos - 1] != " " or line[pos - 2].isspace():
        return None
    end = pos - 1
    remaining = len(cue)
    for n in range(8):
        start, token = prior(line, end)
        if CAPITAL.fullmatch(token):
            remaining -= 1
            if token[0] != cue[remaining] or token.casefold() in ADDRESS_FORMS:
                return None
            if remaining == 0:
                if token == "The" or clipped(line, start, False):
                    return None
                return line[start:pos - 1]
        elif not n or token not in CONNECTORS:
            return None
        if not start or line[start - 1] != " ":
            return None
        end = start - 1
    return None


def more_name(line, end):
    if end == len(line):
        return False
    if line[end] in BOUNDARY_EXCEPTIONS or line[end].isalnum():
        return True
    if not line[end].isspace():
        return False
    tail = line[end:].lstrip()
    if not tail:
        return False
    if tail[0].isupper() or tail[0].isdigit() or tail[0] in "-‐‑&":
        return True
    word = WORD.match(tail)
    return bool(word and (word[0] in CONNECTORS or tail[word.end():].startswith(("-", "‐", "‑"))))


def named_entity(line, start, end):
    if more_name(line, end):
        return None
    parts = [(start, line[start:end])]
    while start and line[start - 1] == " ":
        offset, token = prior(line, start - 1)
        if not CAPITAL.fullmatch(token):
            break
        if len(parts) == 8 or token.casefold() in ADDRESS_FORMS:
            return None
        parts.append((offset, token))
        start = offset
    if parts[-1][1] == "The":
        parts.pop()
    if not 2 <= len(parts) <= 7:
        return None
    start, first = parts[-1]
    if first in BANNED or clipped(line, start, True):
        return None
    return line[start:end]


def lexicon(groups, requested):
    """Only index cue groups actually needed. Each terminal keeps all its groups."""
    root = {}
    for group in requested:
        for phrase in groups[group]:
            node = root
            for token in phrase.split():
                node = node.setdefault(token, {})
            node.setdefault(None, set()).add(group)
    return root


def match_phrases(tokens, root, allowed, hits, number):
    """Increasing starts make it sufficient to discard ends already covered."""
    for start in range(len(tokens)):
        node = root
        longest = {}
        for j in range(start, len(tokens)):
            node = node.get(tokens[j])
            if not node:
                break
            if None in node:
                for group in node[None] & allowed:
                    longest[group] = j + 1
        for group, end in longest.items():
            if group not in hits:
                hits[group] = (number, start, end)
            elif hits[group] is not None:
                old, _, covered = hits[group]
                if old != number or end > covered:
                    hits[group] = None


def literal(line, tokens, start, end, matches):
    """Normalized hits count even when the original spelling cannot be returned."""
    target = " ".join(tokens[start:end])
    if len(target) > 120:
        return None
    if line.isascii():
        if not matches:
            matches.extend(ORIGINAL.finditer(line))
        value = line[matches[start].start():matches[end - 1].end()]
        if value.lower() == target:
            return value
        return None
    # NFC and case folding can change both token count and character offsets.
    # Verify each possible original span against the normalized prefix and suffix.
    for token in WORD.finditer(line):
        left = token.start()
        right = left + len(target)
        raw = line[left:right]
        if raw.isascii() and raw.lower() == target and (
                right == len(line) or not line[right].isalnum()):
            if words(line[:left]) == tokens[:start] and words(line[right:]) == tokens[end:]:
                return raw
    return None


def derive(text, info, keys, root):
    """Track cue ambiguity across lines, then test answers against the full row."""
    starts = info["Description"][0][0]
    stops = info["Awarded to"][0][0]
    groups = {cue for op, cue in keys if op == "continuation"}
    suffixes = {cue.casefold(): cue for op, cue in keys if op == "named"}
    initials = {cue for op, cue in keys if op == "expansion"}
    frequencies = {}
    if initials:
        for mention in MENTION.finditer(text):
            cue = mention[1]
            if cue in initials:
                frequencies[cue] = frequencies.get(cue, 0) + 1
    found, hits, lines = {}, {}, []
    count = 0
    for later, line, safe in prose(text.splitlines(), starts, stops):
        tokens = words(line)
        if safe:
            count += sum(w.isalpha() for w in WORD.findall(unicodedata.normalize("NFC", line)))
        if groups:
            match_phrases(tokens, root, groups, hits, len(lines))
            lines.append((later and safe, line, tokens, []))
        if initials and safe:
            for mention in MENTION.finditer(line):
                cue = mention[1]
                if frequencies.get(cue) == 1:
                    found[("expansion", cue)] = expansion(line, mention.start(), cue)
        if suffixes:
            for token in WORD.finditer(line):
                cue = suffixes.get(token[0].casefold())
                if cue:
                    key = ("named", cue)
                    if key in found or token[0] != cue or not safe:
                        found[key] = None
                    else:
                        found[key] = named_entity(line, token.start(), token.end())
    if count < 8:
        return {}
    for group, hit in hits.items():
        if hit is not None:
            number, start, end = hit
            eligible, line, tokens, matches = lines[number]
            if eligible:
                found[("continuation", group)] = literal(line, tokens, start, end, matches)
    complete = words(text)
    positions = {}
    for j, token in enumerate(complete):
        positions.setdefault(token, []).append(j)
    verified = {}
    for key, value in found.items():
        if not value or len(value) > 120 or unusable(value):
            continue
        parts = words(value)
        occurrences = 0
        for j in positions.get(parts[0], ()):
            if complete[j:j + len(parts)] == parts:
                occurrences += 1
                if occurrences > 1:
                    break
        if occurrences == 1:
            verified[key] = value
    return verified


def eligible(i, row, info, owners, titles):
    if row["source"] not in NOTICES:
        return "role"
    if row["flags"] or row["firm"] is None:
        return "scope"
    if any(len(values) != 1 or not values[0][1] for values in info.values()):
        return "format"
    if info["Description"][0][0] >= info["Awarded to"][0][0]:
        return "format"
    description = info["Description"][0][1]
    body = words(description)
    if not body or " ".join(body) in EMPTY or re.fullmatch(r"\[[^\]]*\]", description):
        return "format"
    name = info["Awarded to"][0][1]
    party = party_key(name)
    if not party or not any(c.isalpha() for token in party for c in token) or unusable(name):
        return "role"
    if owners.get(party) != row["firm"]:
        return "collision"
    title = info["Title"][0][1]
    published = day(info["Published"][0][1])
    if published is None or unusable(title):
        return "locator"
    if any(index != i and published in days for index, days in titles[tuple(words(title))]):
        return "collision"
    return None


def evaluate(rows, jobs, needed, root, small):
    owners, titles, records = index_size(rows, small, needed)
    checked = {}
    for i, keys in needed.items():
        row = rows[i]
        if small and not row["practice"]:
            continue
        info = records.get(i)
        failure = eligible(i, row, info, owners, titles)
        if failure:
            checked[i] = (failure, "", {})
        else:
            checked[i] = (None, info["Title"][0][1], derive(row["text"], info, keys, root))
    results = []
    for i, loc, key in jobs:
        if small and not rows[i]["practice"]:
            results.append(None)
            continue
        answer = None
        if key is None:
            status = "format"
        else:
            status, title, values = checked[i]
            if status is None:
                if loc != title:
                    status = "locator"
                else:
                    answer = values.get(key)
                    status = "ok" if answer is not None else "term"
        results.append({"status": status, "answer": answer})
    return results


def check(condition):
    if not condition:
        raise ValueError("invalid projection")


def process(payload):
    check(type(payload) is dict and payload.keys() == {"rows", "groups", "claims"})
    rows, groups, claims = payload["rows"], payload["groups"], payload["claims"]
    check(type(rows) is list and len(rows) <= 2717 and type(groups) is list
          and type(claims) is list and len(claims) <= 10000)
    for row in rows:
        check(type(row) is dict and row.keys() == {"source", "text", "firm", "flags", "practice"})
        check(type(row["source"]) is str and row["source"] in PARTY
              and type(row["text"]) is str and bool(row["text"])
              and type(row["practice"]) is bool and type(row["flags"]) is int
              and 0 <= row["flags"] < 8)
        firm = row["firm"]
        check((firm is None and row["flags"] & 4) or
              (type(firm) is int and 1 <= firm <= len(rows) and not row["flags"] & 4))
    for group in groups:
        check(type(group) is list and group and all(
            type(term) is str and PHRASE.fullmatch(term) for term in group))
    jobs, needed, requested = [], {}, set()
    for claim in claims:
        check(type(claim) is dict and claim.keys() == {"op", "refs", "loc", "cue"})
        refs = claim["refs"]
        check(type(refs) is list and len(refs) == 1 and type(refs[0]) is int
              and 0 <= refs[0] < len(rows))
        i = refs[0]
        op, cue, loc = claim["op"], claim["cue"], claim["loc"]
        key = None
        if type(loc) is str and 0 < len(loc) <= 1200 and (
                (op == "continuation" and type(cue) is int and 0 <= cue < len(groups))
                or (op == "expansion" and type(cue) is str and CUE.fullmatch(cue))
                or (op == "named" and type(cue) is str and cue in TYPES)):
            key = (op, cue)
            needed.setdefault(i, set()).add(key)
            if op == "continuation":
                requested.add(cue)
        jobs.append((i, loc, key))
    root = lexicon(groups, requested)
    main = evaluate(rows, jobs, needed, root, False)
    practice = evaluate(rows, jobs, needed, root, True)
    return [{"main": full, "practice": small} for full, small in zip(main, practice)]
