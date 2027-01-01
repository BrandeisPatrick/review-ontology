"""Hand checks of graph mechanics on invented ordinals. No study inputs."""
from dataclasses import replace
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from answers import NeedsReview
from hops import Graph, Item, Move, Node, comparison_distances, coverage


ROWS = {str(i): 'one' if i < 99 else 'two' for i in range(100)}
A, B, C = (Node(str(i), 'thing', (str(i),)) for i in range(3))
AB = Move('0', '1', 'alias', ())
BC = Move('1', '2', 'relation', ())
QUERY = Item('q', 'quoted', True, ('2',), ('0',), ('0',))


def graph(nodes=(A, B, C), moves=(AB, BC), native=False, records=ROWS):
    return Graph(records, nodes, moves, complete=True, native_shared_text=native)


class Paths(unittest.TestCase):
    def test_direction_multiple_starts_and_farthest(self):
        dist = graph().distances(('0',))
        self.assertEqual(dist.farthest(('0',)), 0)
        self.assertEqual(dist.farthest(('1',)), 1)
        self.assertEqual(dist.farthest(('1', '2')), 2)
        self.assertEqual(graph().distances(('0', '1')).farthest(('0', '2')), 1)
        self.assertIsNone(graph().distances(('1',)).farthest(('0',)))
        self.assertIsNone(dist.farthest(('2', '3')))
        self.assertIsNone(graph().distances(()).farthest(('0',)))

    def test_all_three_node_digraphs_against_simple_path_enumeration(self):
        names = ('0', '1', '2')
        arcs = tuple(permutations(names, 2))
        paths = [p for size in (1, 2, 3) for p in permutations(names, size)]
        for enabled in product((True, False), repeat=len(arcs)):
            edges = {e for e, use in zip(arcs, enabled, strict=True) if use}
            g = graph(moves=tuple(Move(i, j, 'relation', ()) for i, j in edges))
            valid = [p for p in paths if all(e in edges for e in zip(p, p[1:]))]
            for flags in product((True, False), repeat=3):
                roots = tuple(n for n, use in zip(names, flags, strict=True) if use)
                dist = g.distances(roots)
                for end in names:
                    routes = (len(p) - 1 for p in valid if p[0] in roots and p[-1] == end)
                    self.assertEqual(dist.farthest((end,)), min(routes, default=None))

    def test_read_free_and_terminal(self):
        v = Node('v', 'value', ('5',))
        e = Move('1', 'v', 'read', ('6',))
        d = graph((A, B, v), (AB, e)).distances(('0',))
        self.assertEqual(d.farthest(('5', '6')), 1)
        with self.assertRaises(NeedsReview):
            graph((A, B, v), (e, Move('v', '0', 'relation', ())))
        with self.assertRaises(NeedsReview):
            graph((A, B, v), (e, Move('0', 'v', 'read', ()), Move('0', '1', 'shared', (), 'v')), True)

    def test_merged_amount_cannot_silently_supply_an_unrelated_row(self):
        v = Node('v', 'value', ('0', '9'))
        read = Move('0', 'v', 'read', ('0',))
        d = graph((A, v), (read,)).distances(('0',))
        self.assertEqual(d.farthest(('0',)), 0)
        self.assertEqual(d.terminal_entry['9'], 0)
        with self.assertRaises(NeedsReview):
            d.farthest(('9',))
        traced = replace(read, sources=('9',))
        self.assertEqual(graph((A, v), (traced,)).distances(('0',)).farthest(('9',)), 0)

    def test_deduplicated_text_differs_from_a_traced_multirow_read(self):
        t = Node('t', 'text', ('0', '8'))
        read = Move('0', 't', 'read', ('0',))
        for native in (True, False):
            d = graph((A, t), (read,), native).distances(('0',))
            self.assertEqual(d.farthest(('0',)), 0)
            with self.assertRaises(NeedsReview):
                d.farthest(('8',))
            both = replace(read, sources=('0', '8'))
            self.assertEqual(graph((A, t), (both,), native).distances(('0',)).farthest(('8',)), 0)

    def test_only_explicit_native_shared_moves(self):
        nodes = A, B, C, Node('t', 'text', ('7',))
        reads = tuple(Move(n.name, 't', 'read', ()) for n in (A, B, C))
        m = Move('0', '1', 'shared', (), 't')
        for native in (True, False):
            d = graph(nodes, reads, native).distances(('0',))
            self.assertEqual(d.farthest(('7',)), 0)
            self.assertIsNone(d.farthest(('1',)))
        d = graph(nodes, (m,) + reads, True).distances(('0',))
        self.assertEqual(d.farthest(('1',)), 1)
        self.assertIsNone(d.farthest(('2',)))
        with self.assertRaises(NeedsReview):
            graph(nodes, reads + (m,))
        with self.assertRaises(NeedsReview):
            graph(nodes, (reads[0], m), True)

    def test_link_only_even_when_an_endpoint_is_already_settled(self):
        d = graph(moves=(AB, replace(BC, sources=('8',)))).distances(('0', '2'))
        self.assertEqual(d.terminal_entry['8'], 1)
        self.assertEqual(d.closed_arrival['8'], 2)
        with self.assertRaises(NeedsReview):
            d.farthest(('8',))
        # Timing is irrelevant when another required row is at least as far.
        d = graph(moves=(replace(AB, sources=('8',)), BC)).distances(('0',))
        self.assertEqual(d.farthest(('8', '2')), 2)

    def test_hub_uses_distinct_records_and_full_inventory(self):
        at = replace(B, sources=('1', '9', '9'))
        above = replace(B, sources=('1', '9', '10'))
        self.assertEqual(graph((A, at, C)).distances(('0',)).farthest(('2',)), 2)
        for middle, rows in ((above, ROWS), (at, {k: v for k, v in ROWS.items() if k != '99'})):
            g = graph((A, middle, C), records=rows)
            d = g.distances(('0',))
            self.assertIsNone(d.farthest(('2',)))
            with self.assertRaises(NeedsReview):
                d.farthest(('1',))
            with self.assertRaises(NeedsReview):
                g.distances(('1',))

    def test_missing_and_malformed_exports(self):
        for native, complete in ((False, False), (None, True)):
            with self.assertRaises(NeedsReview):
                Graph(ROWS, (), (), native_shared_text=native, complete=complete)
        for nodes, moves in [((A, A), ()), ((A,), (AB,)), ((A, replace(B, sources=('x',))), ()),
                             ((A, B), (replace(AB, sources=('x',)),)),
                             ((A, B), (replace(AB, kind='read'),))]:
            with self.assertRaises(NeedsReview):
                graph(nodes, moves)
        d = graph().distances(('0',))
        for targets in ((), ('2', '2'), ('101',), None):
            with self.assertRaises(NeedsReview):
                d.farthest(targets)


class Counts(unittest.TestCase):
    def test_quoted_described_missing_and_longer(self):
        ref = graph(moves=(AB, BC, Move('0', '2', 'relation', ())))
        items = (QUERY, replace(QUERY, name='r', required=('1',)),
                 replace(QUERY, name='s', wording='described', mapped_starts=()),
                 replace(QUERY, name='t', answerable=False, required=()))
        c = coverage(ref, graph(), items, roster=items[::-1], system='graph')
        self.assertEqual(c['all'].answerable, 3)
        self.assertEqual(c['all'].rate, Fraction(1, 3))
        self.assertEqual(c['quoted'].rate, Fraction(1, 2))
        self.assertEqual(c['described'].rate, 0)
        self.assertEqual(c['all'].never, 1)

    def test_no_infinite_match_or_dropped_slot(self):
        empty = graph((), ())
        q = replace(QUERY, mapped_starts=())
        def counts(ref, g, item):
            return coverage(ref, g, (item,), roster=(item,), system='graph')['all']
        self.assertEqual(counts(graph(), empty, q).rate, 0)
        self.assertEqual(counts(graph(), graph(), QUERY).rate, 1)
        self.assertEqual(counts(graph(), graph((A, B), (AB,)), QUERY).never, 1)
        self.assertEqual(counts(graph(), graph(moves=()), QUERY).never, 1)
        for item in (q, QUERY):
            result = counts(graph(moves=()), graph(), item)
            self.assertIsNone(result.rate)
            self.assertEqual((result.unresolved, result.answerable), (1, 1))
        with self.assertRaises(NeedsReview):
            counts(graph(), graph(), replace(q, required=()))
        with self.assertRaises(NeedsReview):
            counts(graph(), graph(records={**ROWS, '99': 'one'}), q)
        for items in ((), (q, q), (replace(q, name='x'),)):
            with self.assertRaises(NeedsReview):
                coverage(graph(), graph(), items, roster=(q,), system='graph')

    def test_fixed_identity_cannot_hide_a_changed_start_or_target(self):
        for change in (dict(answerable=False, required=()), dict(mapped_starts=('2',)),
                       dict(reference_starts=('2',)), dict(required=('0',)), dict(wording='described')):
            with self.assertRaises(NeedsReview):
                coverage(graph(), graph(), (replace(QUERY, **change),),
                         roster=(QUERY,), system='graph')

    def test_no_hop_score_for_controls(self):
        for label in ('keyword', 'combined', 'sql', 'no_records', 'right_records'):
            self.assertIsNone(coverage(None, None, (), roster=(), system=label))
        with self.assertRaises(NeedsReview):
            coverage(None, None, (), roster=(), system='graph')

    def test_no_redraw_or_wrong_kind(self):
        peers = ('1',) + tuple(str(i) for i in range(3, 22))
        self.assertEqual(comparison_distances(graph(), QUERY, peers), (1,) + (None,)*19)
        for bad in (peers[1:], peers + ('34',), ('3',) + peers[1:], ('2',) + peers[1:],
                    ('99',) + peers[1:], ('100',) + peers[1:]):
            with self.assertRaises(NeedsReview):
                comparison_distances(graph(), QUERY, bad)
        with self.assertRaises(NeedsReview):
            comparison_distances(graph(), replace(QUERY, required=('1', '2')), peers)


if __name__ == '__main__':
    unittest.main()
