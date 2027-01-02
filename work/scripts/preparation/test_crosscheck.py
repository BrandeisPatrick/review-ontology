"""Synthetic checks. Run with python3 -I -B work/scripts/preparation/test_crosscheck.py."""

import os.path
import sys
import unittest

if __package__:
    from .crosscheck import extract
else:
    sys.path.insert(0, os.path.dirname(__file__))
    from crosscheck import extract


def _row(source, text):
    return {"source": source, "text": text}


def _expected(**changes):
    return dict({
        "party": "", "start": "", "prose": False, "quantity": False,
        "year": None, "pence": None, "formed": "",
    }, **changes)


class ReaderTests(unittest.TestCase):
    def check(self, source, text, **changes):
        result = extract([_row(source, text)])
        expected = _expected(**changes)
        self.assertEqual(result, [expected])
        for key, value in expected.items():
            self.assertIs(type(result[0][key]), type(value))

    def test_shape(self):
        self.assertEqual(extract([]), [])
        for invalid in (None, {}, (), [0], [{}], [{"source": "payments"}],
                        [_row("0", "")], [_row("Payments", "")],
                        [_row(1, "")], [_row("ownership", b"1")],
                        [dict(_row("payments", ""), extra=0)]):
            with self.assertRaises(ValueError):
                extract(invalid)

    def test_order_and_labels(self):
        rows = [
            _row("contracts_register", "Supplier: 1st\r\nContract: 11th"),
            _row("payments", "Supplier: 2nd\nContract: 12th"),
            _row("payment_reports", "Company: 3rd\nSupplier: 2nd"),
            _row("company_register", "Name: 4th"),
            _row("slavery_register", "Organisation: 5th"),
            _row("ownership", "Firm: 6th\nTitle: 16th"),
            _row("contracts_finder", "Awarded to: 7th, [17th]\nTitle: 17th"),
            _row("find_a_tender", "Awarded to: 8th. Award 18th, 28th"),
            _row("payments", ""),
        ]
        copy = [dict(row) for row in rows]
        self.assertEqual(extract(rows), [
            _expected(party="1st", start="11th"), _expected(party="2nd"),
            _expected(party="3rd"), _expected(party="4th"),
            _expected(party="5th"), _expected(party="6th"),
            _expected(party="7th", start="17th"), _expected(party="8th"),
            _expected(),
        ])
        self.assertEqual(rows, copy)

    def test_labels_and_repetition(self):
        self.check("contracts_register",
                   " Supplier: 1st\nsupplier: 2nd\nSupplier : 3rd\n"
                   "4: Supplier: 4th\u2028Supplier:\t 5th:6th \t\v"
                   "Contract: 1st\nContract: 1st", party="5th 6th")
        self.check("contracts_finder",
                   "Awarded to:\nAwarded to: 1st\nAwarded to: 2nd\nTitle: 3rd",
                   start="3rd")
        self.check("find_a_tender", "Awarded to: 1st, 2nd. Award 3rd\nTitle: [4th",
                   party="1st")
        self.check("ownership", "Firm: 1st]")
        self.check("ownership", "Firm: 12_34")
        self.check("ownership", "Firm: 1st\nFirm:")

    def test_unicode(self):
        self.check("contracts_register",
                   "Supplier: THE_1ST&2nd_LtD\nContract: 3rd.ltd4th__5th",
                   party="the 1st and 2nd limited", start="3rd ltd4th 5th")
        self.check("ownership", "Firm: CINQUIE\u0300ME_dreißigste",
                   party="cinquième dreissigste")

    def test_description_threshold(self):
        seven = "1st2nd3rd4th5th6th7th"
        self.check("contracts_finder", "Description: 10 units")
        self.check("find_a_tender", "Description: " + seven)
        self.check("contracts_finder", "Description: " + seven + "8th", prose=True)
        self.check("find_a_tender", "Description: " + seven + " 9 units",
                   prose=True, quantity=True)
        self.check("find_a_tender", "Description: " + seven + "\n9 units")
        self.check("find_a_tender", "Description: " + seven + " 9 units\nDescription:")
        self.check("payments", "Description: " + seven + " 9 units")

    def test_quantity_boundaries(self):
        prefix = "Description: 1st 2nd 3rd 4th 5th 6th 7th 8th "
        for value in ("1 UNIT", "2.5\tmonths", "٣,٤-weeks", "6 - DAYS",
                      "7 hours", "8 homes", "9 dwellings", "10 beds",
                      "11 places", "12 sites", "13 lots", "14 properties",
                      "15 schools", "16 vehicles", "17 years"):
            self.check("contracts_finder", prefix + value, prose=True, quantity=True)
        for value in ("_1 unit", ".2 days", "3rd4 hours", "5.6.7 years",
                      "8\u00a0beds", "9 property", "10 sites_", "11units"):
            self.check("find_a_tender", prefix + value, prose=True)

    def test_financial_year(self):
        for suffix in ("1999-00", "1999/00", "1999_00"):
            self.check("payments", "1st financial year " + suffix + " \t\n2nd",
                       year=1999)
        for header in ("financial year 2020-20", "financial year 2020–21",
                       "Financial year 2020-21", "financial year 2020-21.",
                       "\nfinancial year 2020-21", "financial year ２０２０-21"):
            self.check("payments", header)
        self.check("payment_reports", "financial year 2020-21")

    def test_amount(self):
        def field(amount):
            return "Total paid: GBP " + amount + " on 02 lines, 1 invoice numbers"

        self.check("payments", field("-0.01"), pence=-1)
        self.check("payments", field("-000.00"), pence=0)
        self.check("payments", field("12345678901234567.89"), pence=1234567890123456789)
        self.check("payments", "financial year 2020/21\n" + field("001.23"),
                   year=2020, pence=123)
        for amount in ("+1.00", "1.0", ".01", "-1.003", "١.00", "1,000.00", " 1.00"):
            self.check("payments", field(amount))
        self.check("payments", field("1.00") + ".")
        self.check("payments", field("1.00") + "\n" + field("1.00"))
        self.check("payment_reports", field("1.00"))

    def test_formed(self):
        for value, iso in (("1/2/0001", "0001-02-01"), ("31/12/9999", "9999-12-31"),
                           ("29/02/2000", "2000-02-29"), ("2024-02-29", "2024-02-29")):
            self.check("company_register", "Formed on: " + value, formed=iso)
        for value in ("29/2/1900", "31/04/2020", "00/01/2000", "2020-00-01",
                      "2020-13-01", "0000-01-01", "2021-2-01", "2021-02-1",
                      "２０２１-02-01", "001/01/2020", "1/1/00001", "1/1/20"):
            self.check("company_register", "Formed on: " + value)
        self.check("company_register", "Formed on: 1/1/2020\nFormed on:")
        self.check("ownership", "Formed on: 2020-01-01")


if __name__ == "__main__":
    unittest.main()
