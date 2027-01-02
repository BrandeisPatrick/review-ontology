"""Independent subject and date-window check for the isolated reader."""

import datetime
import re
import unicodedata


def _machine(groups):
    """Token trie with suffix links and a bit set of all matching groups."""
    if type(groups) is not list or not 1 <= len(groups) <= 350:
        raise ValueError
    edges = [{}]
    suffix = [0]
    emit = [0]
    count = 0
    pattern = re.compile(r"[a-z]+(?: [a-z]+){0,4}")
    for index, group in enumerate(groups):
        if type(group) is not list or not group:
            raise ValueError
        for phrase in group:
            if type(phrase) is not str or not pattern.fullmatch(phrase):
                raise ValueError
            count += 1
            if count > 3500:
                raise ValueError
            state = 0
            for word in phrase.split():
                if word not in edges[state]:
                    edges[state][word] = len(edges)
                    edges.append({})
                    suffix.append(0)
                    emit.append(0)
                state = edges[state][word]
            if emit[state] and emit[state] != (1 << index):
                raise ValueError
            emit[state] = 1 << index

    # Breadth first so the shorter suffixes already emit their own suffixes.
    pending = list(edges[0].values())
    for state in pending:
        for word, child in edges[state].items():
            back = suffix[state]
            while back and word not in edges[back]:
                back = suffix[back]
            suffix[child] = edges[back].get(word, 0)
            emit[child] |= emit[suffix[child]]
            pending.append(child)
    return edges, suffix, emit, re.compile(r"[^\W_]+")


def _scan(machine, fields):
    edges, suffix, emit, tokens = machine
    found = 0
    nonempty = False
    for field in fields:
        text = unicodedata.normalize("NFC", field).casefold().replace("&", " and ")
        state = 0
        for token in tokens.finditer(text):
            nonempty = True
            word = token.group()
            while state and word not in edges[state]:
                state = suffix[state]
            state = edges[state].get(word, 0)
            found |= emit[state]
    return found, nonempty


def _period(dates):
    if len(dates) != 1:
        return None
    text = dates[0]
    if re.fullmatch(r"[1-9][0-9]{3}-[0-9]{2}-[0-9]{2}", text):
        year, month, day = map(int, text.split("-"))
    elif re.fullmatch(r"[0-9]{1,2}/[0-9]{1,2}/[1-9][0-9]{3}", text):
        day, month, year = map(int, text.split("/"))
    else:
        return None
    try:
        datetime.date(year, month, day)
    except ValueError:
        return None
    return year, (month - 1) // 3 + 1


def _positions(bits):
    """Enumerate the set bits from least to most significant."""
    while bits:
        one = bits & -bits
        yield one.bit_length() - 1
        bits ^= one


def process(payload):
    if type(payload) is not dict or payload.keys() != {"rows", "groups"}:
        raise ValueError
    rows, groups = payload["rows"], payload["groups"]
    if type(rows) is not list or len(rows) > 2717:
        raise ValueError
    machine = _machine(groups)
    # Each bit represents an input position, including duplicate records.
    members = [0] * len(groups)
    dated = {}
    undated = dict.fromkeys(("contracts_register", "contracts_finder", "find_a_tender"), 0)
    targets = []
    for index, row in enumerate(rows):
        if type(row) is not dict or row.keys() != {"source", "dates", "titles", "bodies"}:
            raise ValueError
        source = row["source"]
        if type(source) is not str or source not in undated:
            raise ValueError
        for key in ("dates", "titles", "bodies"):
            if type(row[key]) is not list or any(type(x) is not str for x in row[key]):
                raise ValueError
        identity = 1 << index
        period = _period(row["dates"])
        if period is None:
            undated[source] |= identity
        else:
            year, quarter = period
            for q in (0, quarter):
                key = source, year, q
                dated[key] = dated.get(key, 0) | identity
        title, has_title = _scan(machine, row["titles"])
        body, _ = _scan(machine, row["bodies"])
        hits = title | body
        for group in _positions(hits):
            members[group] |= identity
        if (period and has_title and len(row["titles"]) == 1 and
                len(row["bodies"]) <= 1 and 1 <= hits.bit_count() <= 32):
            targets.append((index, source, period, title, body))

    result = [[] for row in rows]
    total = 0
    for index, source, (year, quarter), title, body in targets:
        topics = list(_positions(title | body))
        unknown = undated[source]
        for q in (0, quarter):
            known = dated[source, year, q]
            others = (known ^ (1 << index)) | unknown
            rivals = [members[g] & others for g in topics]
            for i, first in enumerate(topics):
                # A group without rivals is a singleton. Otherwise two
                # nonempty rival sets must be disjoint to identify this row.
                if not rivals[i]:
                    choices = [[first]]
                else:
                    choices = [[first, topics[j]] for j in range(i + 1, len(topics))
                               if rivals[j] and not (rivals[i] & rivals[j])]
                total += len(choices)
                if total > 200000:
                    raise ValueError
                for choice in choices:
                    mask = sum(1 << group for group in choice)
                    result[index].append([year, q, choice, known.bit_count(),
                                          unknown.bit_count(), (mask & body).bit_count(),
                                          (mask & title).bit_count()])
    return result
