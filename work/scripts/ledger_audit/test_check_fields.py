"""Synthetic examples for the independent field reader."""

import unittest

from check_fields import process


def row(source, text):
    return process({"rows": [{"source": source, "text": text}]})[0]


def payment(months, amount="0.00", year="2099-00"):
    return row("payments", (
        "Payments summary, Trafford Council, financial year " + year +
        "\nBy month: " + months +
        "\nTotal paid: GBP " + amount + " on 2 lines, 1 invoice numbers"
    ))


class VisibleFields(unittest.TestCase):
    def test_structure(self):
        empty = {"source": "ownership", "text": ""}
        self.assertEqual(process({"rows": []}), [])
        self.assertEqual(len(process({"rows": [empty] * 2717})), 2717)
        for bad in (None, {}, {"rows": [], "extra": ""}, {"rows": ()},
                    {"rows": [empty] * 2718}):
            with self.assertRaises(ValueError):
                process(bad)
        for bad in (None, [], {"source": "payments"}, {"text": "x"},
                    dict(empty, other=""), dict(empty, text=1),
                    dict(empty, source="Payments"), dict(empty, source=[])):
            with self.assertRaises(ValueError):
                process({"rows": [empty, bad]})

    def test_party_labels_are_source_specific(self):
        cue = ("Company: C\nSupplier: S\nName: N\nFirm: F\nOrganisation: O\n"
               "Awarded to: A, extra\nAlso written: alias\nEarlier name: T\n"
               "Total paid: GBP 1.00 on 2 lines, 1 invoice numbers\nBy month: 2099-04 1.00")
        rows = [{"source": source, "text": cue}
                for source in ("ownership", "payment_reports", "slavery_register")]
        result = process({"rows": rows})
        self.assertEqual(result, [
            {"parties": [party], "also": [], "former": [], "basis": [],
             "header": None, "year": None, "total": None, "months": [],
             "consistent": None, "first": None}
            for party in ("F", "C", "O")
        ])
        for source, party in (("contracts_register", "S"), ("company_register", "N"),
                              ("contracts_finder", "A"), ("find_a_tender", "A"),
                              ("payments", "S")):
            self.assertEqual(row(source, cue)["parties"], [party])

    def test_exact_labels_and_aliases(self):
        got = row("payments", (
            "Supplier:  A:  Set \r\nSupplier: \n Supplier: skip\nSupplier : skip\n"
            "supplier: skip\nSupplier\nSupplier:A:  Set\u2028Also written: ; K:Z ; ;K:Z ;\n"
            "Also written:\nAlso written: S   X\nBy month: category 1.00"
        ))
        self.assertEqual(got["parties"], ["A:  Set", "", "A:  Set"])
        self.assertEqual(got["also"], ["", "K:Z", "", "K:Z", "", "", "S   X"])
        self.assertIs(got["consistent"], False)
        self.assertIs(got["header"], False)

    def test_notice_delimiters(self):
        text = ("Awarded to: One . Award date, extra\nAwarded to: Two, more. Award\n"
                "Awarded to: , hidden\nAwarded to: X. award\nAwarded to:\n"
                "Published: 3/9/2030\nPublished:\nStart date: 2030-09-04")
        for source in ("find_a_tender", "contracts_finder"):
            got = row(source, text)
            self.assertEqual(got["parties"], ["One", "Two", "", "X. award", ""])
            self.assertEqual(got["basis"], ["2030-09-03", None])

    def test_previous_names(self):
        got = row("company_register", (
            "Earlier name: Example (A)  (until  9/1/0001 )\n"
            "Earlier name: A (until old) (until 1900-02-29)\n"
            "Earlier name: Z (until  )\nEarlier name: Empty (until )\n"
            "Earlier name: Too (until (x))\nEarlier name: No (until x) extra\n"
            "Earlier name: (until 2000-01-01)\nEarlier name: N(until x)\n"
            "Earlier name:\nFormed on: 1/2/2000"
        ))
        self.assertEqual(got["former"], [
            ["Example (A)", "0001-01-09"], ["A (until old)", None], ["Z", None]
        ] + [["", None]] * 6)
        self.assertEqual(got["basis"], ["2000-02-01"])

    def test_dates(self):
        invalid = ["", "00/1/2000", "29/02/2100", "2000-2-09", "2020-01-1",
                   "2010-04-31", "1/13/2020", "1/02/02", "001/1/2031", "1/2/0000",
                   "01/ 2/2023", "20010203", "２０２０-01-01", "٢/3/2022", "+1/3/2000"]
        values = ["1/2/0030", "29/02/2000", " 2020-02-29 "] + invalid
        got = row("contracts_register", "\n".join("Start date:" + d for d in values))
        self.assertEqual(got["basis"], ["0030-02-01", "2000-02-29", "2020-02-29"]
                         + [None] * len(invalid))

    def test_header(self):
        examples = {
            "company_register": "Company record",
            "contracts_finder": "Public notice, Contracts Finder",
            "find_a_tender": "Public notice, Find a Tender example",
            "contracts_register": "Contracts register entry, Trafford Council, example",
            "payments": "Payments summary, Trafford Council, financial year malformed",
        }
        for source, title in examples.items():
            self.assertIs(row(source, "  " + title + "\t\n")["header"], True)
            for wrong in ("", "\n" + title, title.lower()):
                self.assertIs(row(source, wrong)["header"], False)
        for source in ("company_register", "contracts_finder"):
            self.assertIs(row(source, examples[source] + " extra")["header"], False)

    def test_fiscal_suffix(self):
        for value in ("1000_01", "2099/00", "9998-99"):
            got = row("payments", "example financial year " + value + "  ")
            self.assertIs(got["header"], False)
            self.assertIs(type(got["year"]), int)
            self.assertEqual(got["year"], int(value[:4]))
        for value in ("0999-00", "9999-00", "2099-01", "2099–00", "2000-1",
                      "2000-01x", "２０００-01", "2000-０１", "2000 -01"):
            self.assertIsNone(payment("2099-05 0.00", year=value)["year"])
        self.assertIsNone(row("payments", "Financial year 1000-01")["year"])

    def test_signed_amounts_and_first(self):
        got = payment("2100-03 1.00 ; 2099-04 -0.01;2099-06 00.11; 2099-05 -0.00",
                      "001.10")
        self.assertIs(got["consistent"], True)
        self.assertIs(type(got["total"]), int)
        self.assertEqual(got["total"], 110)
        self.assertEqual(got["months"], [["2100-03", 100], ["2099-04", -1],
                                        ["2099-06", 11], ["2099-05", 0]])
        self.assertEqual(got["first"], "2099-06")
        for amount in ("-0.01", "0.00", "-9999999999999999.99"):
            got = payment("2099-04 " + amount, amount)
            self.assertIs(got["consistent"], True)
            self.assertIsNone(got["first"])
        self.assertEqual(got["total"], -999999999999999999)

    def test_duplicate_outside_and_mismatched(self):
        for month in ("2099-04", "2099-03", "2100-04", "1000-01", "9999-12"):
            got = payment("2099-04 0.01;" + month + " 0.01", "0.02")
            self.assertEqual(got["months"], [["2099-04", 1], [month, 1]])
            self.assertIs(got["consistent"], False)
            self.assertIsNone(got["first"])
        got = payment("2099-04 0.01")
        self.assertIs(got["consistent"], False)
        self.assertIsNone(got["first"])

    def test_bad_fields(self):
        for value in ("+1.00", "1,000.00", "1.0", ".00", "--0.01", "1.001",
                      "０.00", "1.０0", " 1.00", "- 1.00"):
            got = payment("2099-05 0.00;2099-06 " + value, value)
            self.assertEqual(got["months"], [])
            self.assertIsNone(got["total"])
        for bad in ("", "2099-04 0.00;", "0999-04 0.00", "2099-13 0.00",
                    "2099-00 0.00", "2099-4 0.00", "２０９９-04 0.00", "2099-04\t0.00"):
            got = payment(bad)
            self.assertEqual(got["months"], [])
            self.assertIs(got["consistent"], False)
        line = "Total paid: GBP 0.00 on 2 lines, 1 invoice numbers"
        for bad in (line + "\n" + line, line.replace(" 2 ", " ٢ "),
                    line.replace(" 1 ", " -1 "), line.replace("GBP", "gbp"), line + "."):
            self.assertIsNone(row("payments", bad)["total"])
        self.assertEqual(row("payments", "By month: 2099-05 0.00\nBy month:")["months"], [])
