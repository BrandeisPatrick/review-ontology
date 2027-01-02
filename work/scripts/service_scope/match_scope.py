"""Exact topic and calendar-window matcher for the restricted reader."""

import datetime
import re
import unicodedata


def _vocabulary(groups):
    if type(groups) is not list or not 1 <= len(groups) <= 350:
        raise ValueError
    phrase = re.compile(r"[a-z]+(?: [a-z]+){0,4}")
    root = {}
    count = 0
    for index, terms in enumerate(groups):
        if type(terms) is not list or not terms:
            raise ValueError
        count += len(terms)
        if count > 3500:
            raise ValueError
        for term in terms:
            if type(term) is not str or not phrase.fullmatch(term):
                raise ValueError
            node = root
            for word in term.split(" "):
                node = node.setdefault(word, {})
            # No word can collide with the terminal key. Prefixes can be terms.
            if node.setdefault(None, index) != index:
                raise ValueError
    return root


def _scan(fields, root, tokens):
    found = set()
    nonempty = False
    for field in fields:
        normalized = unicodedata.normalize("NFC", field).casefold().replace("&", " and ")
        # Keep all active prefixes and start a new one at every token. Reset
        # between fields, even when a row has multiple titles or bodies.
        active = [root]
        for match in tokens.finditer(normalized):
            nonempty = True
            word = match.group()
            following = [root]
            for node in active:
                child = node.get(word)
                if child is not None:
                    if None in child:
                        found.add(child[None])
                    following.append(child)
            active = following
    return found, nonempty


def _period(dates):
    if len(dates) != 1:
        return None
    raw = dates[0]
    if re.fullmatch(r"[1-9][0-9]{3}-[0-9]{2}-[0-9]{2}", raw):
        year, month, day = map(int, raw.split("-"))
    elif re.fullmatch(r"[0-9]{1,2}/[0-9]{1,2}/[1-9][0-9]{3}", raw):
        day, month, year = map(int, raw.split("/"))
    else:
        return None
    try:
        datetime.date(year, month, day)
    except ValueError:
        return None
    return year, (month - 1) // 3 + 1


def _descriptions(topics, by_topic, window, target):
    # The bit for the target is always present. Remove it before checking
    # whether the remaining competitors overlap for two ambiguous terms.
    rivals = [(group, by_topic[group] & window & ~target) for group in topics]
    for pos, (group, others) in enumerate(rivals):
        if not others:
            yield [group]
        else:
            for second, more in rivals[pos + 1:]:
                if more and not (others & more):
                    yield [group, second]


def process(payload):
    """Return all valid descriptions in row order, including date-only windows."""
    if type(payload) is not dict or payload.keys() != {"rows", "groups"}:
        raise ValueError
    rows = payload["rows"]
    if type(rows) is not list or len(rows) > 2717:
        raise ValueError
    root = _vocabulary(payload["groups"])
    tokens = re.compile(r"[^\W_]+")
    by_topic = [0] * len(payload["groups"])
    dated = {}
    unknown = {}
    targets = []
    result = [[] for row in rows]
    for idx, row in enumerate(rows):
        if type(row) is not dict or row.keys() != {"source", "dates", "titles", "bodies"}:
            raise ValueError
        source = row["source"]
        if source not in ("contracts_register", "contracts_finder", "find_a_tender"):
            raise ValueError
        for key in ("dates", "titles", "bodies"):
            if type(row[key]) is not list or any(type(s) is not str for s in row[key]):
                raise ValueError
        # Index every occurrence by row position. Repeated evidence in one row
        # counts once, while even identical rows at two positions compete.
        bit = 1 << idx
        title, has_title = _scan(row["titles"], root, tokens)
        body, _ = _scan(row["bodies"], root, tokens)
        topics = title | body
        for group in topics:
            by_topic[group] |= bit
        period = _period(row["dates"])
        if period is None:
            unknown[source] = unknown.get(source, 0) | bit
            continue
        year, quarter = period
        for q in (0, quarter):
            key = (source, year, q)
            dated[key] = dated.get(key, 0) | bit
        if (len(row["titles"]) == 1 and has_title and len(row["bodies"]) <= 1
                and 1 <= len(topics) <= 32):
            targets.append((idx, source, year, quarter, sorted(topics), title, body))

    total = 0
    for idx, source, year, quarter, topics, title, body in targets:
        undated = unknown.get(source, 0)
        n_unknown = undated.bit_count()
        for q in (0, quarter):
            known = dated[source, year, q]
            n_known = known.bit_count()
            for groups in _descriptions(topics, by_topic, known | undated, 1 << idx):
                total += 1
                if total > 200000:
                    raise OverflowError
                result[idx].append([year, q, groups, n_known, n_unknown,
                                    sum(g in body for g in groups),
                                    sum(g in title for g in groups)])
    return result
