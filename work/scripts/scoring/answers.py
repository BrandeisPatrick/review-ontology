"""Draft scorer for normalized, typed outcomes. Does not read prompts, keys, files or models.

Normalize currency, units and dates before calling. No guessing from prose.
Never construct alias groups from an answer. They come from the prewritten key.
"""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
import re
import unicodedata


class NeedsReview(ValueError):
    """Incomplete or ambiguous. Never silently grade as wrong or discard."""


def require(ok, why):
    if not ok:
        raise NeedsReview(why)


@dataclass(frozen=True, repr=False)
class Value:
    kind: str
    data: object = None


@dataclass(frozen=True, repr=False)
class Grade:
    correct: bool
    abstained: bool
    item_recall: Fraction | None = None


def words(value, company):
    require(type(value) is str and 0 < len(value) <= 2048, 'expected short text')
    chars = unicodedata.normalize('NFC', value.lower())
    if company:
        # Catch suffixes touching punctuation before Acme,Ltd turns into acmeltd.
        chars = re.sub(r'\b(?:the|ltd|limited)\b', ' ', chars)
    # Remove punctuation, preserve word order, whitespace boundaries and symbols.
    tokens = ''.join(c for c in chars if not unicodedata.category(c).startswith('P')).split()
    if company:
        tokens = [word for word in tokens if word not in {'the', 'ltd', 'limited'}]
    require(tokens, 'empty normalized text')
    return tuple(tokens)


def number(value):
    # Accept canonical decimals only. Fractions keep tolerance edges exact.
    if type(value) is int:
        return Fraction(value)
    if type(value) is Decimal:
        require(value.is_finite() and abs(value.as_tuple().exponent) <= 128
                and len(value.as_tuple().digits) <= 128, 'invalid decimal')
        return Fraction(value)
    require(type(value) is str and len(value) <= 128
            and re.fullmatch(r'[+-]?[0-9]+(?:\.[0-9]+)?', value), 'unclear numeric input')
    return Fraction(value)


class Rubric:
    """Each group is (kind, spellings) for one accepted term or recorded entity."""

    def __init__(self, groups=()):
        self.aliases = {}
        for kind, spellings in groups:
            require(kind in ('company', 'text') and type(spellings) is tuple and spellings,
                    'invalid alias declaration')
            tokens = {words(text, kind == 'company') for text in spellings}
            for token in tokens:
                require((kind,token) not in self.aliases, 'ambiguous normalized alias')
                self.aliases[kind, token] = min(tokens)

    def normalize(self, answer):
        require(isinstance(answer, Value), 'no readable answer')
        k, v = answer.kind, answer.data
        if k == 'missing':
            require(v is None, 'mixed abstention and value')
        elif k in ('money','percentage','days','count','year'):
            v = number(v)
            if k in ('count','year'):
                require(v.denominator == 1, 'non-integral count or year')
        elif k in ('date','month'):
            if type(v) is date:
                v = v.isoformat()
            require(type(v) is str, 'ambiguous calendar value')
            if k == 'month' and len(v) == 7:
                v += '-01'
            require(re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}',v), 'expected ISO date')
            try:
                date.fromisoformat(v)
            except ValueError:
                raise NeedsReview('invalid calendar value') from None
            if k == 'month':
                v = v[:7]
        elif k in ('company','text'):
            token = words(v, k=='company')
            v = self.aliases.get((k,token),token)
        elif k in ('list','pair'):
            require(isinstance(v,tuple) and (k != 'pair' or len(v)==2), 'bad answer structure')
            v = tuple(self.normalize(x) for x in v)
            require(all(x.kind!='missing' for x in v), 'mixed abstention')
            if k == 'list':
                require(len(set(v)) == len(v), 'duplicate list entries require review')
        else:
            raise NeedsReview('unknown value type')
        return Value(k, v)

    def score(self, expected, response):
        true, actual = self.normalize(expected), self.normalize(response)
        right, share = _match(true, actual)
        return Grade(right, actual.kind=='missing', share)

    def same(self, a, b):
        left, right = self.normalize(a), self.normalize(b)
        # Mutual tolerance must hold for each matched component, even in
        # nested lists. Two separate assignments could pair different values.
        return _match(left, right, mutual=True)[0]


def _match(reference, actual, *, mutual=False):
    k = reference.kind
    a, b = reference.data, actual.data
    if k != actual.kind:
        return False, Fraction(0) if k=='list' and a else None
    if k in ('money','percentage'):
        scale = min(abs(a), abs(b)) if mutual else abs(a)
        return abs(b-a)*100 <= scale, None
    if k == 'days':
        return abs(b-a) <= 1, None
    if k == 'pair':
        return all(_match(x,y,mutual=mutual)[0] for x,y in zip(a,b,strict=True)), None
    if k == 'list':
        found = _maximum_matching(a,b,mutual=mutual)
        return found == len(a) == len(b), Fraction(found,len(a)) if a else None
    return a == b, None


def _maximum_matching(expected, actual, *, mutual=False):
    """One-to-one matches even when several entries share a tolerance band.

    Iterative augmenting paths avoid false negatives from greedy ordering and
    recursion depth failures for long lists.
    """
    adjacent = [[j for j, response in enumerate(actual) if _match(target, response, mutual=mutual)[0]]
                for target in expected]
    owner = {}
    for start in range(len(expected)):
        queue = [start]
        parent = {start: None}
        for i in queue:
            for j in adjacent[i]:
                if j not in owner:
                    owner[j] = i
                    while parent[i] is not None:
                        prev, edge = parent[i]
                        owner[edge] = prev
                        i = prev
                    break
                child = owner[j]
                if child not in parent:
                    parent[child] = (i,j)
                    queue.append(child)
            else:
                continue
            break
    return len(owner)


@dataclass(frozen=True, repr=False)
class Adjudicated:
    """Correctness votes on an unreadable response, verified outside the scorer.

    The private controller is responsible for proving actual blinding and
    independence. A boolean majority cannot recover the original returned value.
    """
    voters: tuple[str, ...]
    votes: tuple[bool, ...]
    blinded: bool
    recovered: Value | None = None

    def decision(self):
        require(self.blinded is True and type(self.voters) is tuple and type(self.votes) is tuple
                and len(self.voters) == len(self.votes)
                and all(type(x) is str and x and x.strip()==x for x in self.voters)
                and len(set(self.voters)) == len(self.voters), 'unverified judge panel')
        return blind_decision(self.votes)


@dataclass(frozen=True, repr=False)
class Reply:
    build: str
    attempt: int
    value: Value | Adjudicated


@dataclass(frozen=True)
class Measures:
    correct: Fraction
    right_value: Fraction | None
    wrong_value: Fraction | None
    right_abstention: Fraction | None
    wrong_abstention: Fraction | None
    item_recall: Fraction | None
    adjudicated: Fraction
    same: Fraction | None
    dependable: Fraction | None
    same_wrong: Fraction | None
    missing_values: int
    build_order: tuple[str, ...]
    correct_by_build: tuple[int, ...]

    @property
    def incorrect(self):
        return 1-self.correct

    @property
    def abstained(self):
        if self.right_abstention is None:
            return None
        return self.right_abstention + self.wrong_abstention


def summarize(rubric, key, replies, *, builds):
    """One question only. Use builds=() for controls, ('A',) for a one-build graph.

    A majority alone establishes correctness. Other metrics requiring the actual
    value stay unresolved if the panel did not recover it. Never drop a slot.
    """
    require(builds in ((), ('A',), ('A','B'), ('A','B','C')), 'unknown build plan')
    rubric.normalize(key)
    control = not builds
    expected = {(b,t) for b in builds or ('control',) for t in (1,2,3)}
    data, decisions, grades = {}, {}, {}
    panels = 0
    for r in replies:
        require(isinstance(r,Reply) and type(r.attempt) is int, 'invalid reply')
        slot = (r.build,r.attempt)
        require(slot in expected and slot not in data, 'unexpected or duplicate slot')
        value = r.value
        if isinstance(value, Adjudicated):
            panels += 1
            decisions[slot] = value.decision()
            value = value.recovered
            if value is None:
                data[slot] = None
                continue
        g = rubric.score(key,value)
        require(decisions.get(slot,g.correct) == g.correct, 'vote and recovered value disagree')
        data[slot] = value
        grades[slot] = g
        decisions[slot] = g.correct
    require(expected == data.keys(), 'incomplete replies')

    n = len(data)
    missing = n-len(grades)
    accuracy = Fraction(sum(decisions.values()), n)
    partition = (None,)*4
    if not missing:
        partition = tuple(
            Fraction(sum((g.correct,g.abstained)==cell for g in grades.values()),n)
            for cell in ((True,False),(False,False),(True,True),(False,True))
        )
    recall = None
    if not missing and all(g.item_recall is not None for g in grades.values()):
        recall = sum(g.item_recall for g in grades.values()) / n
    rates = (accuracy,*partition,recall,Fraction(panels,n))
    hits = tuple(sum(decisions[b,t] for t in (1,2,3)) for b in builds or ('control',))
    details = (missing, builds, hits)
    if not control and len(builds)<3:
        return Measures(*rates,None,None,None,*details)
    if control:
        sets = [tuple(('control',t) for t in (1,2,3))]
    else:
        sets = [tuple((b,1+(n+offset)%3) for offset,b in enumerate(builds))
                for n in range(3)]
    dependable = Fraction(sum(all(decisions[k] for k in slots) for slots in sets),len(sets))
    if missing:
        return Measures(*rates,None,dependable,None,*details)
    same, same_wrong = 0,0
    for slots in sets:
        pairs = [rubric.same(data[i],data[j]) for i,j in combinations(slots,2)]
        same += all(pairs)
        same_wrong += all(pairs) and not any(decisions[k] for k in slots)
    return Measures(*rates,Fraction(same,len(sets)),dependable,Fraction(same_wrong,len(sets)),*details)


def blind_decision(votes):
    """Resolve an unreadable response only after independent, blinded decisions."""
    require(type(votes) is tuple and len(votes) in (2,3)
            and all(type(v) is bool for v in votes), 'invalid or insufficient votes')
    if votes[0] == votes[1]:
        require(len(votes) == 2, 'unexpected third vote')
        return votes[0]
    require(len(votes) == 3, 'third blind decision needed')
    return votes[2]
