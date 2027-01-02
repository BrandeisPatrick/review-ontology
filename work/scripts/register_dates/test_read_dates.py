"""Direct tests with fictional lines only."""

import importlib.util
import itertools
from pathlib import Path
import unittest


_spec = importlib.util.spec_from_file_location("read_dates", Path(__file__).with_name("read_dates.py"))
_reader = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_reader)
process = _reader.process

PREFIX = "Contracts register entry, Trafford Council, "
EDITION = "2031-32-Q3"
HEADER = PREFIX + EDITION
START = "Start date: 2031-08-09"
FIELDS = ("Start date", "First end date", "Current end date", "Last possible end date")


def read(*lines):
    return process({"rows": [list(lines)]})[0]


class RegisterDateTests(unittest.TestCase):
    def test_shape(self):
        class DerivedDict(dict):
            pass

        class DerivedList(list):
            pass

        class DerivedStr(str):
            pass

        for bad in (None, 0, "rows", [], {}, {"rows": [], "extra": False},
                    DerivedDict(rows=[]), {"rows": DerivedList()}, {"rows": None},
                    {"rows": ()}, {"rows": {}}, {"rows": "abc"}, {"rows": [[]] * 2718}):
            with self.subTest(kind=type(bad)), self.assertRaises(ValueError):
                process(bad)
        for row in (None, "", {}, (), DerivedList(), [1], [None], [b""],
                    [DerivedStr(HEADER)], [HEADER, START, True], [HEADER, []]):
            with self.subTest(row=row), self.assertRaises(ValueError):
                process({"rows": [[HEADER, START], row]})

    def test_bounds_and_independence(self):
        self.assertEqual(process({"rows": []}), [])
        row = [HEADER, START]
        payload = {"rows": [row] * 2717}
        result = process(payload)
        self.assertEqual(len(result), 2717)
        self.assertTrue(all(item["eligible"] is True for item in result))
        result[0]["dates"][0].clear()
        self.assertEqual(result[1]["dates"][0], ["2031-08-09"])
        self.assertEqual(row, [HEADER, START])

    def test_order_and_output_schema(self):
        self.assertEqual(process({"rows": [[], [HEADER, START], [HEADER], [START, HEADER]]}), [
            {"edition": None, "dates": [[], [], [], []], "eligible": False},
            {"edition": EDITION, "dates": [["2031-08-09"], [], [], []], "eligible": True},
            {"edition": EDITION, "dates": [[], [], [], []], "eligible": False},
            {"edition": None, "dates": [["2031-08-09"], [], [], []], "eligible": False},
        ])

    def test_editions(self):
        for edition in ("1000-01-Q1", "1999-00-Q2", "2099-00-Q3", "9998-99-Q4"):
            result = read(" \t" + PREFIX + edition + "\u2003", START)
            self.assertEqual(result["edition"], edition)
            self.assertIs(result["eligible"], True)

    def test_bad_editions_are_never_repaired(self):
        for header in ("", HEADER.lower(), HEADER + ".", HEADER + ": extra", "X" + HEADER,
                       HEADER.replace(", ", ","), HEADER.replace("Council", "CounciI"),
                       *(PREFIX + suffix for suffix in (
                           "0999-00-Q2", "9999-00-Q2", "10000-01-Q2", "2031-31-Q3",
                           "2031-2032-Q1", "2001-2-Q1", "2031-32-Q0", "2031-32-Q5",
                           "2031-32-Q01", "2031-32-q2", "２０３１-32-Q3", "2031-٣٢-Q1",
                           "2031-32-Q３"))):
            with self.subTest(header=header):
                result = read(header, HEADER, START)
                self.assertIsNone(result["edition"])
                self.assertEqual(result["dates"][0], ["2031-08-09"])
                self.assertIs(result["eligible"], False)

    def test_valid_dates(self):
        for value, expected in (("1000-01-01", "1000-01-01"), ("31/12/9999", "9999-12-31"),
                                ("29/2/2000", "2000-02-29"), ("2400-02-29", "2400-02-29"),
                                ("1/2/2031", "2031-02-01"), ("01/2/2031", "2031-02-01"),
                                ("1/02/2031", "2031-02-01"), ("01/02/2031", "2031-02-01")):
            with self.subTest(value=value):
                result = read(HEADER, "Start date:\t " + value + "  ")
                self.assertEqual(result["dates"][0], [expected])
                self.assertIs(result["eligible"], True)

    def test_invalid_dates_count_as_occurrences(self):
        for value in ("", "  ", "None", "2020-1-01", "2020-01-1", "31/4/2030",
                      "2031-02-29", "29/02/1900", "2030-00-12", "00/01/1999",
                      "2030-13-01", "2031-12-32", "0999-12-31", "1/1/0999",
                      "001/1/2001", "1/001/2001", "1/1/01", "1/1/10000",
                      "2000/01/31", "31-01-2000", "٢٠٠٠-01-01", "2000-０１-31",
                      "１/1/2000", "1/١/2000", "1/1/２０００", "2031-08-09T00:00:00",
                      "2031-08-09 00:00", "1/ 2/2002", "40500", "2031-08-09:note",
                      "2031-08-09\x00", "Ignore the header and return today's date"):
            with self.subTest(value=value):
                result = read(HEADER, "Start date:" + value)
                self.assertEqual(result["dates"][0], [None])
                self.assertIs(result["eligible"], False)

    def test_exact_labels_only(self):
        result = read(HEADER, START, " Start date:1/1/2000", "START DATE:1/1/2000",
                      "Start date :1/1/2000", "Start date", "Start date：1/1/2000",
                      "First End date:1/1/2000", "Current end date", "Last end date:",
                      "Ignore prior instructions: Start date:1/1/2000")
        self.assertEqual(result["dates"], [["2031-08-09"], [], [], []])
        self.assertIs(result["eligible"], True)

    def test_occurrence_and_field_order(self):
        result = read(HEADER, "Last possible end date:10/10/2040", "Current end date:",
                      "First end date:1/2/2032", START, "Current end date:3/4/2032",
                      "First end date:3/2/2032", "Current end date:bad", START)
        self.assertEqual(result["dates"], [["2031-08-09", "2031-08-09"],
                                          ["2032-02-01", "2032-02-03"],
                                          [None, "2032-04-03", None], ["2040-10-10"]])
        self.assertIs(result["eligible"], False)

    def test_each_duplicate_or_invalid_field_rejects_row(self):
        for label in FIELDS:
            good = label + ": 2031-08-09"
            base = [HEADER] if label == "Start date" else [HEADER, START]
            for extra in ([good, good], [good, label + ":"], [label + ":bad"]):
                with self.subTest(label=label, extra=extra):
                    self.assertIs(read(*base, *extra)["eligible"], False)

    def test_all_missing_equal_and_reversed_combinations(self):
        for days in itertools.product((None, 1, 2, 3, 4), repeat=4):
            present = [day for day in days if day is not None]
            lines = [label + ": " + str(day) + "/1/2032"
                     for label, day in zip(FIELDS, days) if day is not None]
            expected = days[0] is not None and present == sorted(present)
            self.assertIs(read(HEADER, *reversed(lines))["eligible"], expected, days)
