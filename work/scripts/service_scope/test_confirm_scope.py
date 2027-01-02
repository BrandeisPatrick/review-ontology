"""Invented token and date cases for the independent reader only."""

import unittest

try:
    from .confirm_scope import process
except ImportError:
    from confirm_scope import process


def specimen(title="zib", date="2004-01-15", body=None, source="contracts_register"):
    return {"dates": [date], "titles": [title], "bodies": [] if body is None else [body],
            "source": source}


def check(rows, groups):
    return process({"rows": rows, "groups": groups})


def labels():
    return ["zy" + chr(97 + i // 26) + chr(97 + i % 26) for i in range(33)]


class ConfirmScopeTests(unittest.TestCase):
    def test_schema(self):
        self.assertTrue(check([], [["zib"]]) == [])
        with self.assertRaises(ValueError):
            process({"rows": [], "groups": [["zib"]], "extra": False})
        for bad in ({"extra": []}, {"source": "elsewhere"}, {"dates": "2004"},
                    {"titles": [None]}, {"bodies": False}):
            with self.assertRaises(ValueError):
                check([specimen() | bad], [["zib"]])
        for bad in ([], [[]], [["zib"], ["zib"]], [["Zib"]], [["a b c d e f"]]):
            with self.assertRaises(ValueError):
                check([], bad)

    def test_valid_calendar_boundaries(self):
        for date, year, quarter in (("1000-03-31", 1000, 1), ("1/4/2004", 2004, 2),
                                    ("29/02/2000", 2000, 1), ("01/7/2004", 2004, 3),
                                    ("2004-09-30", 2004, 3), ("31/12/9999", 9999, 4)):
            actual = check([specimen(date=date)], [["zib"]])
            self.assertTrue(actual == [[[year, q, [0], 1, 0, 0, 1] for q in (0, quarter)]])
            for option in actual[0]:
                self.assertTrue(all(type(v) is int for v in option[:2] + option[2] + option[3:]))

    def test_undated_competitors(self):
        for dates in ([], [""], ["1900-02-29"], ["29/2/2001"], ["2004-3-01"],
                      ["9999-12"], ["0999-12-01"], ["01/01/0001"], ["٢/3/2004"],
                      ["2004-01-01T12:00"], ["31/4/2003"], ["2003-01-01", "2003-01-01"],
                      ["", "1/1/2004"], ["2004-01-01\n"]):
            rows = [specimen("zib nex"), specimen() | {"dates": dates}]
            self.assertTrue(check(rows, [["zib"], ["nex"]]) ==
                            [[[2004, q, [1], 1, 1, 0, 1] for q in (0, 1)], []])

    def test_overlaps_suffixes_and_repetitions(self):
        groups = [["pim", "qim"], ["pim tan"], ["tan"], ["tan ziz"], ["pim tan ziz"],
                  ["ziz"], ["and"], ["ziz and pim"], ["pim tan ziz and pim"]]
        actual = check([specimen("PIM_tan-ZIZ&PIM", body="qim QIM pim")], groups)
        self.assertTrue(actual == [[[2004, q, [i], 1, 0, int(i == 0), 1]
                                    for q in (0, 1) for i in range(9)]])

    def test_nfc_casefold_and_alphanumeric_boundaries(self):
        groups = [["e"], ["sss"], ["fip"], ["bbb"], ["diz"], ["piz"], ["aa"], ["k"]]
        row = specimen("e\u0301 ſß ňfip bbb₂ diz۹ __piz___xaa K")
        self.assertTrue(check([row], groups) ==
                        [[[2004, q, [i], 1, 0, 0, 1] for q in (0, 1) for i in (1, 5, 7)]])

    def test_never_join_fields(self):
        rows = [specimen("pim", body="nex"), specimen("pim nex"),
                specimen() | {"titles": ["pim", "nex"], "bodies": ["pim", "nex"]}]
        self.assertTrue(check(rows, [["pim nex"]]) ==
                        [[], [[2004, q, [0], 3, 0, 0, 1] for q in (0, 1)], []])

    def test_invalid_target_still_competes_on_every_field(self):
        for fields in ({"titles": ["", "zib"]}, {"titles": ["zib", "zib"]},
                       {"titles": ["!!!___"], "bodies": ["zib"]},
                       {"titles": [], "bodies": ["zib"]}, {"bodies": ["", "zib"]}):
            rows = [specimen("zib nex"), specimen("pim") | fields]
            self.assertTrue(check(rows, [["zib"], ["nex"], ["pim"]]) ==
                            [[[2004, q, [1], 2, 0, 0, 1] for q in (0, 1)], []])
        self.assertTrue(check([specimen("&", body="zib")], [["zib"]]) ==
                        [[[2004, q, [0], 1, 0, 1, 0] for q in (0, 1)]])

    def test_pair_minimality_window_counts_and_order(self):
        groups = [["zib"], ["pim"], ["nex"], ["vum"]]
        rows = [specimen("pim nex vum", body="zib pim"), specimen(), specimen("pim"),
                specimen("nex", date="2004-11-01"), specimen("zib nex", date="2004-08-01"),
                specimen("wuw", date=""), specimen("pim nex", date="2005-01-15")]
        expected = [[2004, 0, [0, 1], 5, 1, 2, 1], [2004, 0, [1, 2], 5, 1, 1, 2],
                    [2004, 0, [3], 5, 1, 0, 1], [2004, 1, [0, 1], 3, 1, 2, 1],
                    [2004, 1, [2], 3, 1, 0, 1], [2004, 1, [3], 3, 1, 0, 1]]
        actual = check(rows, groups)
        self.assertTrue(actual[0] == expected)
        self.assertTrue(actual[1:3] == [[], []])
        self.assertTrue(actual[3] == [[2004, 4, [2], 1, 1, 0, 1]])
        self.assertTrue(actual[4] == [[2004, 3, [i], 1, 1, 0, 1] for i in (0, 2)])

    def test_joint_rival_with_uncertain_date(self):
        rows = [specimen("zib", body="pim"), specimen("zib", date=""), specimen("pim", date="")]
        self.assertTrue(check(rows, [["zib"], ["pim"]])[0] ==
                        [[2004, q, [0, 1], 1, 2, 1, 1] for q in (0, 1)])
        rows.append(specimen() | {"dates": ["2000-01-01"] * 2, "bodies": ["", "pim"]})
        self.assertTrue(check(rows, [["zib"], ["pim"]]) == [[], [], [], []])

    def test_source_separation_and_row_multiplicity(self):
        rows = [specimen(), specimen(), specimen("nex"), specimen(date=""),
                specimen(source="contracts_finder"), specimen(source="find_a_tender")]
        actual = check(rows, [["zib"], ["nex"]])
        self.assertTrue(actual[:4] == [[], [], [[2004, q, [1], 3, 1, 0, 1]
                                                for q in (0, 1)], []])
        self.assertTrue(actual[4:] == [[[2004, q, [0], 1, 0, 0, 1]
                                       for q in (0, 1)]] * 2)

    def test_group_limit_is_target_only(self):
        words = labels()
        groups = [[word] for word in words]
        rows = [specimen(" ".join(words[:32])), specimen(" ".join(words), date="2004-04-01")]
        self.assertTrue(check(rows, groups) ==
                        [[[2004, 1, [i], 1, 0, 0, 1] for i in range(32)], []])

    def test_option_limit(self):
        words = labels()[:32]
        groups = [[word] for word in words]
        # One unknown-date rival per topic, none sharing any two topics.
        # Twice (201 * C(32, 2) + C(25, 2) + 4 * C(2, 2)) is exactly 200000.
        rows = [specimen(word, date="") for word in words]
        for year, width in enumerate([32] * 201 + [25] + [2] * 4, 1000):
            rows.append(specimen(" ".join(words[:width]), date=str(year) + "-01-01"))
        self.assertTrue(sum(map(len, check(rows, groups))) == 200000)
        rows.append(specimen(" ".join(words[:2]), date="2000-01-01"))
        with self.assertRaises(ValueError):
            check(rows, groups)
