"""Offline check of typed facts in the final material sent on each attempt.

A separate validator must verify the post-truncation payload, extract its visible
facts and reconcile the receipt. No access here to retrievals, answers or files.
"""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction

from answers import Rubric, Value, require


@dataclass(frozen=True, repr=False)
class Fact:
    value: Value
    currency: str | None = None       # canonical currency code for money only


@dataclass(frozen=True, repr=False)
class Need:
    item: str
    answerable: bool
    required: tuple[Fact, ...]         # required even if a total is supplied
    addends: tuple[Fact, ...] = ()
    total: Fact | None = None


@dataclass(frozen=True, repr=False)
class Attempt:
    item: str
    system: str
    build: str
    number: int
    receipt: str
    payload: str                      # reference to final rendered bytes
    nbytes: int


@dataclass(frozen=True, repr=False)
class Piece:
    source: str                       # text, fact, summary or row
    value: Fact
    start: int                        # byte offsets in that final payload
    end: int                          # exclusive


@dataclass(frozen=True, repr=False)
class Delivery:
    attempt: Attempt
    pieces: tuple[Piece, ...] | None  # unknown differs from captured empty ()


@dataclass(frozen=True)
class Presence:
    attempts: int
    complete: int
    unresolved: int

    @property
    def rate(self):
        return None if self.unresolved else Fraction(self.complete, self.attempts)


def _name(x):
    return type(x) is str and x and x.strip() == x


def _normalize(rubric, fact):
    require(type(fact) is Fact and type(fact.value) is Value
            and fact.value.kind not in ('missing', 'list', 'pair'), 'need typed atomic facts')
    code = fact.currency
    if fact.value.kind == 'money':
        require(_name(code) and len(code) == 3 and code.isascii()
                and code.isalpha() and code.isupper(), 'missing or ambiguous currency')
    else:
        require(code is None, 'currency attached to non-money value')
    return Fact(rubric.normalize(fact.value), code)


def _routes(rubric, need):
    """Validate the predeclared components before considering visible values."""
    require(type(need) is Need and _name(need.item) and type(need.answerable) is bool
            and type(need.required) is tuple and type(need.addends) is tuple,
            'incomplete evidence key')
    fixed = tuple(_normalize(rubric, v) for v in need.required)
    parts = tuple(_normalize(rubric, v) for v in need.addends)
    require(need.answerable == bool(fixed or parts) and bool(parts) == (need.total is not None),
            'missing requirements or incompatible answerability')
    if not parts:
        return (Counter(fixed),)
    total = _normalize(rubric, need.total)
    require(len(parts) >= 2 and total.value.kind in ('money', 'count')
            and all(x.value.kind == total.value.kind and x.currency == total.currency
                    for x in parts), 'unsupported or inconsistent sum')
    require(sum(x.value.data for x in parts) == total.value.data, 'wrong declared total')
    return Counter(fixed + parts), Counter(fixed + (total,))


def _present(routes, visible):
    # Do not award a near match by applying the answer-accuracy tolerance.
    if any(route <= visible for route in routes):
        return True
    if any(route.keys() <= visible.keys() for route in routes):
        return None  # result depends on reusing one mention more than once
    return False


def _attempt(a):
    require(type(a) is Attempt and type(a.number) is int
            and type(a.nbytes) is int and a.nbytes >= 0
            and all(_name(x) for x in (a.item, a.system, a.build, a.receipt, a.payload)),
            'missing attempt identity')
    return a.build, a.number


def alias_snapshot(rubric):
    """Archive privately with the independent key before examining any delivery."""
    require(type(rubric) is Rubric, 'need a fixed rubric')
    return tuple(sorted(rubric.aliases.items()))


def assess(rubric, need, deliveries, *, system, builds, manifest, sealed_need, sealed_aliases):
    """One item and one system. Missing captures block its rate. No pooling."""
    require(type(rubric) is Rubric and _name(system), 'need fixed system and rubric')
    require(alias_snapshot(rubric) == sealed_aliases, 'changed alias table')
    routes = _routes(rubric, need)
    require(type(sealed_need) is Need and need == sealed_need
            and routes == _routes(rubric, sealed_need), 'changed evidence key')
    if not need.answerable:
        return None
    require(builds in ((), ('A',), ('A', 'B'), ('A', 'B', 'C'))
            and type(manifest) is tuple and type(deliveries) is tuple, 'invalid attempt plan')
    slots = {(b, t) for b in builds or ('control',) for t in (1, 2, 3)}
    expected, receipts, lengths = {}, set(), {}
    for a in manifest:
        slot = _attempt(a)
        require(slot in slots and slot not in expected and a.system == system
                and a.item == need.item and a.receipt not in receipts, 'conflicting manifest')
        require(lengths.setdefault(a.payload, a.nbytes) == a.nbytes, 'conflicting payload sizes')
        expected[slot] = a
        receipts.add(a.receipt)
    require(slots == expected.keys(), 'incomplete manifest')
    observations, payloads = {}, {}
    for d in deliveries:
        require(type(d) is Delivery, 'invalid delivery')
        a = d.attempt
        slot = _attempt(a)
        require(slot not in observations and expected.get(slot) == a, 'duplicate or unbound delivery')
        if d.pieces is None:
            observations[slot] = None
            continue
        require(type(d.pieces) is tuple, 'invalid capture')
        spans = {}
        for p in d.pieces:
            require(type(p) is Piece and p.source in ('text', 'fact', 'summary', 'row'),
                    'unverified material type')
            require(type(p.start) is int and type(p.end) is int and 0 <= p.start < p.end <= a.nbytes
                    and (p.start, p.end) not in spans, 'invalid or repeated value span')
            spans[p.start, p.end] = p.source, _normalize(rubric, p.value)
        previous_end = 0
        for start, end in sorted(spans):
            require(start >= previous_end, 'overlapping value spans require review')
            previous_end = end
        require(payloads.setdefault(a.payload, spans) == spans,
                'same delivered material has conflicting spans or values')
        visible = Counter(value for _, value in spans.values())
        observations[slot] = _present(routes, visible)

    results = tuple(observations.get(slot) for slot in slots)
    return Presence(len(results), results.count(True), results.count(None))
