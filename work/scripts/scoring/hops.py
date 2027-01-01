"""Development checks of explicit graph exports. No input files or graph builders.

The caller maps each fixed start independently and certifies native navigation
and provenance. Conventions that could change a distance require review.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from heapq import heappop, heappush
from types import MappingProxyType

from answers import NeedsReview, require


def _id(x):
    return type(x) is str and x and x.strip() == x


def _ids(xs, *, unique=True):
    require(type(xs) is tuple and all(_id(x) for x in xs), 'missing or invalid identifiers')
    if unique:
        require(len(set(xs)) == len(xs), 'duplicate identifier')
    return frozenset(xs)


@dataclass(frozen=True, repr=False)
class Node:
    name: str
    kind: str                       # thing, value or text
    sources: tuple[str, ...]


@dataclass(frozen=True, repr=False)
class Move:
    src: str
    dst: str
    kind: str                       # relation, alias, read or shared
    sources: tuple[str, ...]
    via: str | None = None           # shared text used for this directed move


class Graph:
    """A complete projection for one build or reference. Arrows are explicit."""

    def __init__(self, records, nodes, moves, *, complete, native_shared_text):
        require(complete is True and type(native_shared_text) is bool,
                'unverified export or unknown navigation')
        require(type(records) is dict and records
                and all(_id(k) and _id(v) for k, v in records.items()), 'need record kinds')
        require(type(nodes) is tuple and type(moves) is tuple, 'missing graph tables')
        self.records = MappingProxyType(dict(records))  # Includes rows absent from this graph.
        self._nodes, self._hubs = {}, set()
        self._out = defaultdict(list)
        for n in nodes:
            require(type(n) is Node and _id(n.name) and n.name not in self._nodes
                    and n.kind in ('thing', 'value', 'text'), 'invalid or duplicate node')
            src = _ids(n.sources, unique=False)
            require(src <= self.records.keys(), 'unknown node provenance')
            self._nodes[n.name] = n
            if n.kind == 'thing' and 50 * len(src) > len(records):
                self._hubs.add(n.name)

        reads = set()
        for m in moves:
            require(type(m) is Move and _id(m.src) and _id(m.dst)
                    and m.src in self._nodes and m.dst in self._nodes,
                    'invalid move endpoint')
            require(_ids(m.sources, unique=False) <= self.records.keys(), 'unknown link provenance')
            require(self._nodes[m.src].kind == 'thing', 'value or text used as a bridge')
            require(m.kind == 'shared' or m.via is None, 'unexpected text identifier')
            dest = self._nodes[m.dst].kind
            if m.kind == 'read':
                require(dest in ('text', 'value'), 'a free move must end at text or a value')
                reads.add((m.src, m.dst))
            else:
                require(m.kind in ('alias', 'relation', 'shared') and dest == 'thing',
                        'invalid thing-to-thing move')
            self._out[m.src].append(m)
        for m in moves:
            if m.kind == 'shared':
                require(native_shared_text and _id(m.via)
                        and (m.src, m.via) in reads and (m.dst, m.via) in reads
                        and self._nodes[m.via].kind == 'text',
                        'unsupported shared-text move')

    def _walk(self, starts, *, permissive):
        """Minimum cost per source record over the union of mapped starts."""
        cost, seen, queue = {}, {}, []

        def observe(sources, d):
            for r in sources:
                cost[r] = min(d, cost.get(r, d))

        for n in starts:
            seen[n] = 0
            heappush(queue, (0, n))
        while queue:
            d, node = heappop(queue)
            if seen[node] != d:
                continue
            n = self._nodes[node]
            # A merged value or text can pool sources from unrelated rows.
            # Independently attributed read links still count in both bounds.
            if permissive or n.kind == 'thing' or len(set(n.sources)) <= 1:
                observe(n.sources, d)
            if node in self._hubs:
                continue
            for m in self._out.get(node, ()):
                if m.dst in self._hubs and not permissive:
                    continue
                step = d + int(m.kind != 'read')
                # Link-only provenance survives even when the destination
                # already has a shorter path from some other start.
                observe(m.sources, d if permissive else step)
                if m.dst not in seen or step < seen[m.dst]:
                    seen[m.dst] = step
                    heappush(queue, (step, m.dst))
        return cost

    def distances(self, starts):
        """Bracket endpoint and link conventions without selecting one for study use."""
        start = _ids(starts)
        require(all(n in self._nodes and self._nodes[n].kind == 'thing' for n in start),
                'invalid start mapping')
        require(not start & self._hubs, 'hub at a start requires review')
        return Distances(frozenset(self.records),
                         self._walk(start, permissive=False),
                         self._walk(start, permissive=True))


@dataclass(frozen=True, repr=False)
class Distances:
    records: frozenset[str]
    closed_arrival: dict[str, int]
    terminal_entry: dict[str, int]

    def farthest(self, required):
        """None means never. Unresolved conventions are distinct from never."""
        goals = _ids(required)
        require(goals and goals <= self.records, 'missing or foreign proof targets')

        def far(cost):
            return max(cost[r] for r in goals) if goals <= cost.keys() else None

        a, b = far(self.closed_arrival), far(self.terminal_entry)
        if a != b:
            raise NeedsReview('link timing, pooled sources or terminal hub affects distance')
        return a


@dataclass(frozen=True, repr=False)
class Item:
    name: str
    wording: str                         # quoted or described
    answerable: bool
    required: tuple[str, ...]            # () only for confirmed unanswerables
    reference_starts: tuple[str, ...]
    mapped_starts: tuple[str, ...]


@dataclass(frozen=True)
class Coverage:
    answerable: int
    found: int
    never: int
    unresolved: int

    @property
    def rate(self):
        if not self.answerable or self.unresolved:
            return None
        return Fraction(self.found, self.answerable)


def coverage(reference, graph, items, *, roster, system):
    """One complete build. Retain every answerable question and both wording strata."""
    require(system in ('graph', 'keyword', 'combined', 'sql', 'no_records', 'right_records'),
            'unknown system')
    if system != 'graph':
        require(graph is None, 'unexpected graph for a control')
        return None
    require(type(reference) is Graph and type(graph) is Graph and reference.records == graph.records,
            'incompatible or missing maps')
    # This independent roster must include certified export-specific starts.
    def by_item(rows):
        require(type(rows) is tuple and rows and all(type(x) is Item for x in rows),
                'missing item roster')
        _ids(tuple(x.name for x in rows))
        for x in rows:
            require(x.answerable is bool(_ids(x.required)), 'answerability conflicts with targets')
            require(x.wording in ('quoted', 'described'), 'unknown wording')
        return {x.name: x for x in rows}

    require(by_item(roster) == by_item(items), 'incomplete or changed item roster')
    groups = {'all': [], 'quoted': [], 'described': []}
    for x in items:
        if not x.answerable:
            continue
        try:
            needed = reference.distances(x.reference_starts).farthest(x.required)
            got = graph.distances(x.mapped_starts).farthest(x.required)
            if needed is None:
                result = 'unresolved'
            elif got is None:
                result = 'never'
            else:
                result = 'found' if got <= needed else 'longer'
        except NeedsReview:
            result = 'unresolved'
        groups['all'].append(result)
        groups[x.wording].append(result)
    return {k: Coverage(len(v), v.count('found'), v.count('never'), v.count('unresolved'))
            for k, v in groups.items()}


def comparison_distances(graph, item, peers):
    """Inspect 20 externally supplied same-kind controls. Never select or redraw."""
    require(type(graph) is Graph and type(item) is Item and item.answerable is True
            and len(_ids(item.required)) == 1,
            'comparison for multiple or absent targets needs review')
    target, = item.required
    require(target in graph.records and len(_ids(peers)) == 20 and target not in peers
            and all(graph.records.get(p) == graph.records[target] for p in peers),
            'incomplete or incompatible comparison panel')
    distances = graph.distances(item.mapped_starts)
    return tuple(distances.farthest((p,)) for p in peers)
