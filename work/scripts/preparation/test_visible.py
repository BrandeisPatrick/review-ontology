"""Synthetic developer checks. Run with python3 -I -B on this file."""

import os.path
import sys
import unittest

if __package__:
    from .visible import extract
else:
    sys.path.insert(0, os.path.dirname(__file__))
    from visible import extract


def row(source, text):
    return {"source": source, "text": text}


def fields(**changes):
    defaults = dict(
        party="", start="", prose=False, quantity=False, year=None, pence=None, formed=""
    )
    return {**defaults, **changes}


class VisibleTests(unittest.TestCase):
    def check(self, source, text, **changes):
        result = extract([row(source, text)])
        self.assertEqual(result, [fields(**changes)])
        for key, value in fields(**changes).items():
            self.assertIs(type(result[0][key]), type(value))

    def test_shapes(self):
        self.assertEqual(extract([]), [])
        self.check("payments", "")
        for bad in (
            None, {}, (), [None], [{}], [row("unknown", "")],
            [row("payments", b"")], [row(b"payments", "")],
            [row([], "")], [row("payments", 1)], [{"source": "payments"}],
            [row("payments", ""), dict(row("ownership", ""), extra="")],
        ):
            with self.assertRaises(ValueError):
                extract(bad)

    def test_source_specific_labels_and_order(self):
        text = (
            "Supplier: First\nCompany: Second\nName: Third\nOrganisation: Fourth\n"
            "Firm: Fifth\nAwarded to: Sixth\nTitle: Seventh\nContract: Eighth\n"
            "Formed on: 1/1/0001\nTotal paid: GBP 0.00 on 1 lines, 1 invoice numbers"
        )
        sources = [
            "contracts_register", "ownership", "payments", "company_register",
            "contracts_finder", "slavery_register", "payment_reports", "find_a_tender",
        ]
        before = [row(source, text) for source in sources]
        result = extract(before)
        self.assertEqual(before, [row(source, text) for source in sources])
        self.assertEqual(result, [
            fields(party="first", start="eighth"), fields(party="fifth"),
            fields(party="first", pence=0), fields(party="third", formed="0001-01-01"),
            fields(party="sixth", start="seventh"), fields(party="fourth"),
            fields(party="second"), fields(party="sixth", start="seventh"),
        ])

    def test_exact_labels_whitespace_and_repetition(self):
        self.check(
            "contracts_register",
            " Supplier: First\nSupplier : Second\nNote: Supplier: Third\r"
            "supplier: Fourth\r\nSupplier:\t Fifth: Sixth \u2028Contract: Seventh \t",
            party="fifth sixth", start="seventh",
        )
        self.check("contracts_register", "Supplier:\nSupplier: First\nContract: A\nContract: A")
        self.check("ownership", "Firm: First\nFirm:")
        self.check("company_register", "Name:\t  \nFormed on: 1/1/0001\nFormed on:")

    def test_unicode_and_word_boundaries(self):
        self.check(
            "contracts_register",
            "Supplier: The__FIrSt&2nd,LTD. - LtD3\nContract: E\u0301_ß_４",
            party="the first and 2nd limited ltd3", start="é ss ４",
        )
        self.check("contracts_register", "Contract: ４_122\nSupplier: 42")
        self.check("contracts_register", "Contract: First[\nSupplier: Second] Third")
        self.check("payments", "Supplier: First, Second. Award Third", party="first second award third")

    def test_award_prefix(self):
        for value in ("First. Award Second, Third", "First, [Second]. Award Third"):
            self.check("find_a_tender", "Awarded to: " + value, party="first")
        self.check("contracts_finder", "Awarded to: First. award Second", party="first award second")
        self.check("find_a_tender", "Awarded to: First\nAwarded to: First")
        self.check("contracts_finder", "Awarded to: [First], Second\nTitle: [Third]")

    def test_prose(self):
        seven = "A2B3C_Δ-E/六 G"
        eight = seven + " H"
        self.check("contracts_finder", "Description: " + seven)
        self.check("contracts_finder", "Description: " + eight, prose=True)
        self.check("find_a_tender", "Description: " + eight + "\nDescription: " + eight)
        self.check("find_a_tender", "Description: " + seven + "\nH")
        self.check("payments", "Description: " + eight + " 2 years")
        self.check("contracts_finder", "Description: 2 years")

    def test_literal_quantity_coverage(self):
        prefix = "Description: A B C D E F G H "
        for value in ("3 WEEKS", "10,7-dwellings", "٣.٥\tHOME", "2--days.", "1 properties"):
            self.check("contracts_finder", prefix + value, prose=True, quantity=True)
        for value in ("A3 weeks", ".4 days", "1 property", "1 unit2", "1\u00a0school", "1_year"):
            self.check("find_a_tender", prefix + value, prose=True)

    def test_financial_year(self):
        for separator in "-/_":
            self.check("payments", f"First financial year 1999{separator}00  \t\n", year=1999)
        for text in (
            "financial year 2001/03", "Financial year 2001/02",
            "financial year ２００１/02", "financial year 2001/02.",
            "\nfinancial year 2001/02", "financial year 2001_２００２",
        ):
            self.check("payments", text)

    def test_signed_pence_independent_of_year(self):
        def total(amount):
            return f"Total paid: GBP {amount} on 01 lines, 2 invoice numbers\n"

        for amount, pence in (
            ("-0.01", -1), ("-01.23", -123), ("0.00", 0),
            ("9007199254740993.99", 900719925474099399),
        ):
            self.check("payments", total(amount), pence=pence)
        for amount in ("1.2", "+1.00", "2.000", "3,40", "２.３４", " 4.56"):
            self.check("payments", total(amount))
        self.check("payments", "financial year 2001-02\n" + total("1.00") * 2, year=2001)
        self.check("payments", total("1.00").rstrip() + ".")

    def test_exact_calendar_date(self):
        for value, expected in (
            ("29/2/2000", "2000-02-29"), ("01/12/0001", "0001-12-01"),
            ("9999-12-31", "9999-12-31"),
        ):
            self.check("company_register", "Formed on: " + value, formed=expected)
        for value in (
            "1900-02-29", "31/4/2000", "0000-01-01", "2000-1-1",
            "20000101", "０１/１/2001", "1/1/1", "1/1/2000.",
        ):
            self.check("company_register", "Formed on: " + value)


if __name__ == "__main__":
    unittest.main()
