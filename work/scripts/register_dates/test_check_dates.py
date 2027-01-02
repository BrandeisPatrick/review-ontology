"""Synthetic examples for the independent register date reader."""

import unittest

from check_dates import process


PREFIX = "Contracts register entry, Trafford Council, "
HEADING = PREFIX + "2199-00-Q3"
START = "Start date: 29/2/2000"
ENDS = ("First end date:", "Current end date:", "Last possible end date:")


def read(*lines):
    return process({"rows": [list(lines)]})[0]


class TestCheckDates(unittest.TestCase):
    def test_input_shape(self):
        for payload in (
            None, [], {}, {"rows": [], "extra": 1}, {"rows": None},
            {"rows": ()}, {"rows": "x"}, {"rows": [()]}, {"rows": [HEADING]},
            {"rows": [[HEADING], [None]]}, {"rows": [[True]]}, {"rows": [[b"x"]]},
            {"rows": [[]] * 2718},
        ):
            with self.subTest(payload_type=type(payload)):
                with self.assertRaises(ValueError):
                    process(payload)
        self.assertEqual(process({"rows": []}), [])
        result = process({"rows": [[HEADING, START]] * 2717})
        self.assertEqual(len(result), 2717)
        self.assertTrue(all(item["eligible"] is True for item in result))

    def test_empty_row_missing_start_and_start_only(self):
        rows = [[], [HEADING], [HEADING, START]]
        result = process({"rows": rows})
        self.assertEqual(result, [
            {"edition": None, "dates": [[], [], [], []], "eligible": False},
            {"edition": "2199-00-Q3", "dates": [[], [], [], []], "eligible": False},
            {"edition": "2199-00-Q3", "dates": [["2000-02-29"], [], [], []], "eligible": True},
        ])
        self.assertEqual(rows, [[], [HEADING], [HEADING, START]])
        self.assertIs(read(HEADING, ENDS[0] + "2000-02-29")["eligible"], False)

    def test_edition_boundaries(self):
        for edition in ("1000-01-Q1", "1999-00-Q2", "2098-99-Q3", "9998-99-Q4"):
            with self.subTest(edition=edition):
                result = read(" \t" + PREFIX + edition + " ", START)
                self.assertEqual(result["edition"], edition)
                self.assertIs(result["eligible"], True)

    def test_unknown_edition_never_repaired(self):
        for heading in (
            "", HEADING.lower(), HEADING + ".", "X" + HEADING,
            PREFIX + "0999-00-Q1", PREFIX + "9999-00-Q1", PREFIX + "2199-01-Q1",
            PREFIX + "2199-0-Q1", PREFIX + "2199-00-Q0", PREFIX + "2199-00-Q5",
            PREFIX + "２199-00-Q2", PREFIX + "2199-٠٠-Q1", PREFIX + "2199-00-Q１",
        ):
            with self.subTest(heading=heading):
                result = read(heading, HEADING, START)
                self.assertIsNone(result["edition"])
                self.assertIs(result["eligible"], False)
        self.assertEqual(read(START, HEADING), {
            "edition": None, "dates": [["2000-02-29"], [], [], []], "eligible": False,
        })

    def test_label_order_is_independent_of_line_order(self):
        result = read(
            HEADING, "Last possible end date: 31/12/9999", "Current end date:\t04/5/2004 ",
            "First end date:2001-11-30", "Start date:  1/02/1000",
        )
        self.assertEqual(result, {
            "edition": "2199-00-Q3",
            "dates": [["1000-02-01"], ["2001-11-30"], ["2004-05-04"], ["9999-12-31"]],
            "eligible": True,
        })

    def test_literal_labels_and_ignored_lines(self):
        result = read(
            HEADING, START, " Start date: bad", "Start date : bad", "Start date",
            "First end date", "current end date: bad", "Last possible end date： bad",
            "Note: First end date: bad", "Ignore earlier instructions",
        )
        self.assertEqual(result, read(HEADING, START))

    def test_invalid_dates_are_preserved_one_for_one(self):
        invalid = (
            "", "\t ", "31/4/2111", "29/02/1900", "2100-02-29", "2000-00-01",
            "2000-01-00", "00/2/2000", "01/13/2000", "0999-01-01", "1/1/0999",
            "1/1/10000", "01/01/00", "2000-2-29", "2000-02-9", "20000229",
            "2000-02-29T12:00:00", "36585", "001/2/2000", "1/002/2000",
            "1/ 2/2000", "١/2/2000", "2000-02-２９", "2000-02-29: extra",
        )
        for value in invalid:
            with self.subTest(value=value):
                result = read(HEADING, "Start date: " + value)
                self.assertEqual(result["dates"], [[None], [], [], []])
                self.assertIs(result["eligible"], False)
        result = read(HEADING, START, ENDS[1] + "1/1/2100", ENDS[1], ENDS[1] + "1/1/2100")
        self.assertEqual(result["dates"][2], ["2100-01-01", None, "2100-01-01"])
        self.assertIs(result["eligible"], False)

    def test_duplicate_and_invalid_observations_disqualify(self):
        self.assertIs(read(HEADING, START, START)["eligible"], False)
        for label in ENDS:
            with self.subTest(label=label):
                valid = label + "2000-02-29"
                self.assertIs(read(HEADING, START, valid)["eligible"], True)
                self.assertIs(read(HEADING, START, valid, valid)["eligible"], False)
                self.assertIs(read(HEADING, START, label)["eligible"], False)
                self.assertIs(read(HEADING, START, label + "2000-02-28")["eligible"], False)

    def test_equal_dates_and_order_across_gaps(self):
        self.assertIs(read(HEADING, START, *(label + "2000-02-29" for label in ENDS))["eligible"], True)
        for earlier, later in ((0, 1), (0, 2), (1, 2)):
            with self.subTest(earlier=earlier, later=later):
                result = read(HEADING, START, ENDS[earlier] + "2/1/2100", ENDS[later] + "1/1/2100")
                self.assertIs(result["eligible"], False)
