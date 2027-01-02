"""Synthetic tests for the public matcher. No dataset or fixture loading."""

import unittest

from match_scope import process


def row(title, date="2000-01-01", body=None, source="contracts_register"):
    return {"source": source, "dates": [date], "titles": [title],
            "bodies": [] if body is None else [body]}


def describe(rows, groups):
    return process({"rows": rows, "groups": groups})


def toy_word(i):
    return "z" + chr(97 + i // 26) + chr(97 + i % 26)


class MatchScopeTests(unittest.TestCase):
    def test_empty_input(self):
        self.assertTrue(describe([], [["x"]]) == [])

    def test_unicode_and_token_boundaries(self):
        groups = [["strasse"], ["a and b"], ["go"], ["e"], ["and"], ["ee"]]
        rows = [row("Straße_a&B__e\u0301 ée go9 πgo go二", body="STRASSE/go/go")]
        expected = [[2000, q, [g], 1, 0, b, t] for q in (0, 1)
                    for g, b, t in [(0, 1, 1), (1, 0, 1), (2, 1, 0), (4, 0, 1)]]
        self.assertTrue(describe(rows, groups) == [expected])

    def test_prefix_suffix_overlap_and_field_reset(self):
        groups = [["x"], ["x x", "x y"], ["x x x y z"], ["x x y"], ["y z"],
                  ["z x"], ["x z"]]
        rows = [row("x_x-x:y/z", body="x"), dict(row(""), titles=["z", "x", "y"])]
        # The second row defeats only the first single. A unique group
        # never pairs with it. Separate fields cannot form a longer phrase.
        expected = [[2000, q, [g], 2, 0, 0, 1] for q in (0, 1) for g in range(1, 5)]
        self.assertTrue(describe(rows, groups) == [expected, []])

    def test_date_boundaries_and_valid_leap_year(self):
        cases = [("1/1/1000", 1000, 1), ("29/02/2000", 2000, 1),
                 ("2000-03-31", 2000, 1), ("01/4/2000", 2000, 2),
                 ("30/6/2000", 2000, 2), ("2000-07-01", 2000, 3),
                 ("30/09/2000", 2000, 3), ("1/10/2000", 2000, 4),
                 ("9999-12-31", 9999, 4)]
        for date, year, quarter in cases:
            expected = [[year, q, [0], 1, 0, 0, 1] for q in (0, quarter)]
            self.assertTrue(describe([row("x", date)], [["x"]]) == [expected])

    def test_undated_always_competes_and_counts_once(self):
        dates = [[], [""], ["1/1/2000"] * 2, ["1/1/2000", ""], ["29/2/1900"],
                 ["2000-02-31"], ["31/4/2003"], ["2000-1-01"], ["2000-01-1"],
                 ["1/0/2000"], ["1/1/0999"], ["2000-01-01T00:00"], ["1/1/２０００"],
                 ["٠١/1/2000"], ["0000-12-31"], ["2000/01/01"], ["1/001/2000"]]
        rows = [row("x y", "1/8/2020"), row("x y", "1/1/2000")]
        rows += [dict(row(""), dates=d, bodies=["x", "x"]) for d in dates]
        rows += [row("x y", "", source="find_a_tender")]
        expected = [[[year, q, [1], 1, len(dates), 0, 1] for q in (0, quarter)]
                    for year, quarter in [(2020, 3), (2000, 1)]]
        self.assertTrue(describe(rows, [["x"], ["y"]]) == expected + [[]] * (len(dates) + 1))

    def test_invalid_targets_count_as_competitors(self):
        rows = [row("x y"), dict(row(""), titles=[]), row("_!!!", body="x"),
                dict(row("x"), titles=["x", ""]), dict(row("x"), bodies=["", ""]),
                row(""), row("other")]
        expected = [[2000, q, [1], len(rows), 0, 0, 1] for q in (0, 1)]
        self.assertTrue(describe(rows, [["x"], ["y"]]) == [expected] + [[]] * 6)

    def test_source_partition_and_duplicate_rows(self):
        copy = row("x x")
        rows = [copy, dict(copy), row("x", source="contracts_finder"),
                row("x", source="find_a_tender"), row("z", "1/1/1999")]
        expected = [[2000, q, [0], 1, 0, 0, 1] for q in (0, 1)]
        self.assertTrue(describe(rows, [["x"]]) == [[], [], expected, expected, []])

    def test_window_changes_pair_eligibility(self):
        rows = [row("x y", body="x z"), row("x"), row("y"), row("x y", "1/5/2000")]
        expected = [[2000, 0, [2], 4, 0, 1, 0], [2000, 1, [0, 1], 3, 0, 1, 2],
                    [2000, 1, [2], 3, 0, 1, 0]]
        later = [[2000, 2, [g], 1, 0, 0, 1] for g in (0, 1)]
        self.assertTrue(describe(rows, [["x"], ["y"], ["z"]]) == [expected, [], [], later])

    def test_exhaustive_three_group_rival_sets(self):
        # Both rivals have invalid titles, but their body hits still apply.
        words = ["x", "y", "z"]
        for first in range(8):
            for second in range(8):
                rivals = [{i for i in range(3) if mask & (1 << i)} for mask in (first, second)]
                rows = [row("x", body="y z")]
                rows += [row("", body=" ".join(words[i] for i in hit)) for hit in rivals]
                options = []
                for q in (0, 1):
                    for gs in ([0], [0, 1], [0, 2], [1], [1, 2], [2]):
                        if any(set(gs) <= hit for hit in rivals):
                            continue
                        if len(gs) == 2 and not all(any(g in hit for hit in rivals) for g in gs):
                            continue
                        options.append([2000, q, gs, 3, 0, len(gs) - int(0 in gs), int(0 in gs)])
                self.assertTrue(describe(rows, [[w] for w in words]) == [options, [], []])

    def test_target_group_limit(self):
        groups = [[toy_word(i)] for i in range(33)]
        text = " ".join(g[0] for g in groups)
        rows = [row(text), row(groups[0][0]), row(" ".join(text.split()[:32]), "1/1/2001")]
        answer = describe(rows, groups)
        self.assertTrue(answer[:2] == [[], []] and len(answer[2]) == 64)

    def test_schema(self):
        valid = {"rows": [], "groups": [["x"]]}
        for bad in (None, {}, dict(valid, extra=[]), dict(valid, rows=()), dict(valid, groups=()),
                    dict(valid, rows=[row("x")] * 2718)):
            with self.assertRaises(ValueError):
                process(bad)
        for invalid in ([], [[]], ["x"], [[None]], [["X"]], [["a_b"]], [["a  b"]],
                        [["a b c d e f"]], [["x"], ["x"]], [[toy_word(i)] for i in range(351)],
                        [["x"] * 3501]):
            with self.assertRaises(ValueError):
                describe([], invalid)
        for invalid in (None, {}, dict(row("x"), extra=[]), row("x", source="other"),
                        dict(row("x"), dates=""), dict(row("x"), titles=[1]), row("x", body={})):
            with self.assertRaises(ValueError):
                describe([invalid], [["x"]])

    def test_maximum_row_group_and_term_counts(self):
        groups = [[toy_word(i) + " " + toy_word(j) for j in range(10)] for i in range(350)]
        rows = [row("other")] * 2716 + [row(groups[-1][-1])]
        answer = describe(rows, groups)
        self.assertTrue(answer == [[]] * 2716 + [[[2000, q, [349], 2717, 0, 0, 1] for q in (0, 1)]])

    def test_option_limit_fails_without_truncation(self):
        words = [toy_word(i) for i in range(32)]
        groups = [[w] for w in words]
        # One undated rival per group makes every pair necessary. The two
        # windows yield 201*992 + 600 + 6 + 2 = 200000 options.
        rows = [row(w, "") for w in words]
        rows += [row(" ".join(words[:n]), "1/1/" + str(2000 + i))
                 for i, n in enumerate([32] * 201 + [25, 3, 2])]
        self.assertTrue(sum(map(len, describe(rows, groups))) == 200000)
        with self.assertRaises(OverflowError):
            describe(rows + [row(" ".join(words[:2]), "1/1/3000")], groups)


if __name__ == "__main__":
    unittest.main()
