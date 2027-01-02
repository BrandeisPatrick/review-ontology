"""Verify expanded opportunities independently of the package builder and solver.

Only compare fields already extracted by the two readers. No source text, selected
records or derived identifiers are returned or persisted.
"""
from collections import Counter, defaultdict
from datetime import date


# Independent copy of the approved maxima for checking the expanded solution.
_LIMITS = {
    "practice": dict(field=8, prose=10, two=16, longer=8, collection=8, missing=10),
    "hidden": dict(field=25, prose=30, two=65, longer=30, collection=20, missing=30),
}
_NOTICES = {"contracts_finder", "find_a_tender"}
_ANCHORS = _NOTICES | {"contracts_register"}
_SOURCES = _ANCHORS | {"company_register", "payments", "ownership",
                       "payment_reports", "slavery_register"}
_FIELDS = {"party", "start", "prose", "quantity", "year", "pence", "formed"}


def _require(ok):
    if not ok:
        raise ValueError


def _check_fields(source, facts):
    _require(source in _SOURCES and facts.keys() == _FIELDS)
    for field in ("party", "start", "formed"):
        _require(type(facts[field]) is str)
    _require(not facts["start"] or source in _ANCHORS)
    _require(type(facts["prose"]) is bool and type(facts["quantity"]) is bool)
    _require(not facts["prose"] or source in _NOTICES)
    _require(not facts["quantity"] or facts["prose"])
    year, pence = facts["year"], facts["pence"]
    _require(year is None or (source == "payments" and type(year) is int
                             and 0 <= year <= 9999))
    _require(pence is None or (source == "payments" and type(pence) is int))
    formed = facts["formed"]
    if formed:
        _require(source == "company_register" and date.fromisoformat(formed).isoformat() == formed)


def _covers(kind, roles, amounts, notice):
    if kind == "missing":
        return len(roles) == 1
    if kind == "prose":
        return roles == ["anchor"] and notice
    if kind == "field":
        return roles in (["company"], ["payment"])
    roles.sort()
    if kind == "two":
        return roles in (["anchor", "company"], ["anchor", "payment"])
    if kind == "longer" and roles == ["anchor", "company", "payment"]:
        return True
    if kind == "longer":
        if roles != ["anchor", "payment", "payment"]:
            return False
    elif kind != "collection" or roles != ["payment", "payment"]:
        return False
    # Distinct years are already enforced by the one-observation check.
    total = abs(sum(amounts))
    return total > 0 and all(100 * abs(value) > total for value in amounts)


def _verify(rows, keys, parsed, near, edited, mode, selected, minimum):
    _require(type(near) in (set, frozenset) and type(edited) in (set, frozenset))
    _require(mode in ("reference", "visible", "numeric"))
    _require(type(minimum) is int and minimum in (0, 50))
    _require(len(rows) == len(keys) == len(parsed))
    titles, companies, periods = Counter(), Counter(), Counter()
    names = defaultdict(set)
    firms, seen = [], set()

    # Count even excluded or untrusted observations, including every firm of a
    # multi-supplier record. None in a name's set makes that name unusable.
    for row, key, facts in zip(rows, keys, parsed):
        rid, source = row["id"], row["source"]
        _require(type(rid) is str and rid.strip() and rid == key["id"] and rid not in seen)
        seen.add(rid)
        _require(row["set"] in ("practice", "main only"))
        _check_fields(source, facts)
        numbers = key["company_numbers"]
        _require(type(numbers) is list and all(type(n) is str and n.strip() for n in numbers))
        _require(type(key["suppliers_named"]) is int and type(key["all_linked"]) is bool)
        _require(type(key["doubtful"]) is list and type(key["linked_by_same_name"]) is list)
        firm = None
        if (key["suppliers_named"] == len(numbers) == 1 and
                key["all_linked"] and not key["doubtful"]):
            firm = numbers[0]
        firms.append(firm)
        if facts["party"]:
            names[facts["party"]].add(firm)
        if facts["start"]:
            titles[facts["start"]] += 1
        if source == "company_register":
            companies.update(set(numbers))
        if source == "payments":
            periods.update((n, facts["year"]) for n in set(numbers))

    used, practice, linked = set(), set(), set()
    hidden, counts = Counter(), Counter()
    for side, kind, indices in selected:
        counts[side, kind] += 1
        _require(counts[side, kind] <= _LIMITS[side][kind])
        _require(type(indices) is tuple and 1 <= len(indices) <= 3)
        parties, suppliers, roles, amounts = set(), set(), [], []
        notice = False
        for i in indices:
            _require(type(i) is int and 0 <= i < len(rows) and i not in used)
            used.add(i)
            row, facts, firm = rows[i], parsed[i], firms[i]
            _require(side == "hidden" or row["set"] == "practice")
            _require(row["id"] not in near and row["id"] not in edited)
            _require(firm and not keys[i]["linked_by_same_name"])
            party = facts["party"]
            _require(party.strip() and names[party] == {firm})
            suppliers.add(firm)
            parties.add(party)

            source, start, year = row["source"], facts["start"], facts["year"]
            role = "other"
            if source in _ANCHORS and start.strip() and titles[start] == 1:
                role = "anchor"
                notice = source in _NOTICES and facts["prose"] and (
                    mode != "numeric" or facts["quantity"])
            elif source == "company_register" and facts["formed"] and companies[firm] == 1:
                role = "company"
            elif (source == "payments" and year is not None and facts["pence"] is not None
                  and periods[firm, year] == 1 and periods[firm, None] == 0):
                role = "payment"
                amounts.append(facts["pence"])
            roles.append(role)

        _require(len(suppliers) == 1 and (mode == "reference" or len(parties) == 1))
        _require(_covers(kind, roles, amounts, notice))
        firm, = suppliers
        if side == "practice":
            _require(firm not in practice and firm not in hidden)
            practice.add(firm)
        else:
            hidden[firm] += 1
            _require(firm not in practice and hidden[firm] <= 2)
            if kind in ("two", "longer"):
                linked.add(firm)
    _require(len(linked) >= minimum)
    return sum(counts.values())


def verify(rows, keys, parsed, near, edited, mode, selected, minimum):
    """Return the number of covered slots or fail without exposing record details."""
    try:
        return _verify(rows, keys, parsed, near, edited, mode, selected, minimum)
    except Exception:
        # Even malformed inputs and iterator errors may contain private values.
        # Raise outside the handler so the original exception is not chained.
        pass
    raise ValueError("invalid preparation witness")
