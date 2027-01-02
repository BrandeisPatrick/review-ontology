"""Artificial examples only. No live inputs or controller imports."""

import unittest

if __package__:
    from .extract_fields import process
else:
    from extract_fields import process


PAY = "Payments summary, Trafford Council, financial year "
TOTAL = "Total paid: GBP {} on 00 lines, 001 invoice numbers"
MONTH = "By month: "


def one(source, text):
    return process({"rows": [{"source": source, "text": text}]})[0]


def payment(amount, months, year="2099-00", extra=""):
    return one("payments", "\n".join(
        (PAY + year, TOTAL.format(amount), MONTH + months, extra)))


class Fields(unittest.TestCase):
    def test_structure(self):
        item = {"source": "company_register", "text": ""}
        self.assertEqual(process({"rows": []}), [])
        self.assertEqual(len(process({"rows": [item] * 2717})), 2717)
        for payload in (
            None, [], {}, {"rows": [], "extra": 0}, {"rows": ()}, {"rows": {}},
            {"rows": [item] * 2718}, {"rows": [None]}, {"rows": [item, {}]},
            {"rows": [dict(item, extra="T")]}, {"rows": [dict(item, text=0)]},
            {"rows": [dict(item, source=[])]}, {"rows": [dict(item, source="PAYMENTS")]},
            {"rows": [{"source": "ownership"}]}, {"rows": [{"text": "X"}]},
        ):
            with self.subTest(payload_type=type(payload)):
                with self.assertRaises(ValueError) as error:
                    process(payload)
                self.assertEqual(str(error.exception), "")

    def test_defaults_types_and_order(self):
        expected = dict(parties=[], also=[], former=[], basis=[], header=None,
                        year=None, total=None, months=[], consistent=None, first=None)
        rows = [{"source": source, "text": ""} for source in
                ("payments", "ownership", "company_register", "payment_reports")]
        output = process({"rows": rows})
        self.assertEqual(output, [dict(expected, header=False, consistent=False),
                                  expected, dict(expected, header=False), expected])
        self.assertIs(output[0]["consistent"], False)
        self.assertIs(output[2]["header"], False)
        self.assertIsNot(output[1]["parties"], output[3]["parties"])

    def test_exact_labels(self):
        text = ("Supplier: S\rName: N\nName : BAD\r\n Name: BAD\vname: BAD\u2028"
                "Name:  T :  U  \nName:\nName\nName: N\nOrganisation: O\nFirm: F\n"
                "Company: C\nEarlier name: A (until 1/1/2000)\nAlso written: B\n"
                "Formed on: 1/1/2000\nPublished: 2/1/2000\nStart date: 3/1/2000")
        self.assertEqual(one("company_register", text)["parties"], ["N", "T :  U", "", "N"])
        for source, token in (("contracts_register", "S"), ("payments", "S"),
                              ("slavery_register", "O"), ("ownership", "F"),
                              ("payment_reports", "C")):
            with self.subTest(source=source):
                row = one(source, text)
                self.assertEqual(row["parties"], [token])
                self.assertEqual(row["former"], [])
                self.assertEqual(row["also"], ["B"] if source == "payments" else [])
                self.assertEqual(row["basis"],
                                 ["2000-01-03"] if source == "contracts_register" else [])

    def test_notices(self):
        text = ("Awarded to:  X. Award Z, Y\nAwarded to: Y , X. Award Z\n"
                "Awarded to: Z. award A\nAwarded to: . Award Q\nAwarded to:\n"
                "Awarded to: K:  L. Awarded\nPublished: 3/4/2000\nPublished:\n"
                "Start date: 2/2/2000\nSupplier: S")
        for source in ("contracts_finder", "find_a_tender"):
            row = one(source, text)
            self.assertEqual(row["parties"], ["X", "Y", "Z. award A", "", "", "K:  L"])
            self.assertEqual(row["basis"], ["2000-04-03", None])

    def test_headers(self):
        for source, line, exact in (
            ("contracts_register", "Contracts register entry, Trafford Council, T", False),
            ("contracts_finder", "Public notice, Contracts Finder", True),
            ("find_a_tender", "Public notice, Find a Tender T", False),
            ("payments", PAY + "T", False),
            ("company_register", "Company record", True),
        ):
            with self.subTest(source=source):
                self.assertIs(one(source, " \t" + line + " \nZ")["header"], True)
                self.assertIs(one(source, line + " Z")["header"], not exact)
                for bad in ("", "\n" + line, line.lower(), line[:-1], "Z" + line):
                    self.assertIs(one(source, bad)["header"], False)
        self.assertIsNone(one("ownership", "Company record")["header"])

    def test_day_grammar(self):
        cases = [
            ("29/2/2000", "2000-02-29"), ("0001-01-01", "0001-01-01"),
            ("31/12/9999", "9999-12-31"), (" 01/2/0400 ", "0400-02-01"),
            ("1/02/2000", "2000-02-01"), ("2000-02-29", "2000-02-29"),
        ] + [(bad, None) for bad in ("29/2/1900", "2001-02-29", "29/2/2100",
            "2000-2-29", "31/04/2000", "1/0/2001", "1/1/0000", "1/1/11",
            "0000-01-01", "2000/01/01", "01-01-2000", "2000-01-01T12:30Z",
            "", "１/１/２０００", "2000-０１-01", "2000-02-29:00")]
        row = one("company_register", "\n".join("Formed on: " + raw for raw, _ in cases))
        self.assertEqual(row["basis"], [target for _, target in cases])

    def test_earlier_names(self):
        values = [" A  (B)  (until  9/5/2000 )", "C (until 2001-02-29)",
                  "X (until Z) (until 2002-03-04)", "Y (until  )",
                  "Z (until )", "Q (until (1/1/2000))", "T(until 1/1/2000)",
                  "T (until 1/1/2000) Z", "(until 1/1/2000)", "", "Q (UNTIL 2001-01-01)"]
        row = one("company_register", "\n".join("Earlier name: " + v for v in values))
        self.assertEqual(row["former"], [
            ["A  (B)", "2000-05-09"], ["C", None], ["X (until Z)", "2002-03-04"],
            ["Y", None]] + [["", None]] * 7)

    def test_aliases_and_unrelated_fields(self):
        text = ("Also written: A ; ; B:  X;\nAlso written:\nAlso written: ;C\n"
                " Also written: Z\nSupplier: A; B\nBy month: 2099-06 0.01\n"
                "Category: Z\nEarlier name: Y (until 2/2/2000)")
        row = one("payments", text)
        self.assertEqual(row["also"], ["A", "", "B:  X", "", "", "", "C"])
        self.assertEqual(row["parties"], ["A; B"])
        self.assertEqual(row["former"], [])
        self.assertEqual(one("contracts_register", text)["also"], [])


class FinancialFields(unittest.TestCase):
    def test_year_is_independent(self):
        for year in ("1000-01", "1999/00", "2099_00", "9998-99"):
            row = one("payments", "X financial year " + year + "  ")
            self.assertIs(row["header"], False)
            self.assertIs(type(row["year"]), int)
            self.assertEqual(row["year"], int(year[:4]))
        for bad in ("0999-00", "9999-00", "2099-99", "2099-01", "2099 -00", "2099.00",
                    "2099–00", "2099-00 X", "２０９９-00", "2099-００"):
            row = one("payments", PAY + bad)
            self.assertIs(row["header"], True)
            self.assertIsNone(row["year"])
        self.assertIsNone(one("payments", "Financial year 2099-00")["year"])
        self.assertIsNone(one("payments", "X\n" + PAY + "2099-00")["year"])

    def test_exact_integer_arithmetic_and_order(self):
        row = payment("00003.00", "2100-03 1.01; 2099-04 -0.01; 2099-05 2.00;2099-07 -0.00")
        self.assertEqual(row["months"], [["2100-03", 101], ["2099-04", -1],
                                         ["2099-05", 200], ["2099-07", 0]])
        self.assertIs(row["consistent"], True)
        self.assertEqual(row["first"], "2099-05")
        self.assertIs(type(row["total"]), int)
        self.assertEqual(row["total"], 300)
        large = payment("9007199254740993.01", "2099-05 9007199254740993.01")
        self.assertEqual(large["total"], 900719925474099301)
        self.assertIs(large["consistent"], True)
        padded = payment("-" + "0" * 5000 + ".01", "2099-05 -0.01")
        self.assertEqual(padded["total"], -1)
        self.assertIs(padded["consistent"], True)
        for amount in ("-0.01", "-002.30", "0.00"):
            row = payment(amount, "2099-04 " + amount)
            self.assertIs(row["consistent"], True)
            self.assertIsNone(row["first"])

    def test_repeated_and_malformed_fields(self):
        for bad in ("+1.00", "1,000.00", ".01", "0.1", "1.000", "1", "- 0.00",
                    "1e0", "０.01", "0.１0", "1.00 X", "−1.00"):
            row = payment(bad, "2099-04 " + bad)
            self.assertIsNone(row["total"])
            self.assertEqual(row["months"], [])
            self.assertIs(row["consistent"], False)
        for bad in ("GBP 1.00 on 1 line, 1 invoice numbers",
                    "GBP 1.00 on 1 lines, 1 invoice number",
                    "GBP 1.00 on -1 lines, 1 invoice numbers",
                    "GBP 1.00 on ２ lines, 1 invoice numbers",
                    "GBP 1.00 on 1 lines, ０ invoice numbers",
                    "GBP  1.00 on 1 lines, 1 invoice numbers"):
            self.assertIsNone(one("payments", "Total paid: " + bad)["total"])
        for bad in ("", "2099-00 1.00", "2099-13 1.00", "0999-01 1.00", "2099-4 1.00",
                    "2099-04  1.00", "2099-04\t1.00", "2099-０４ 1.00", "2099-05 GBP 1.00"):
            self.assertEqual(payment("1.00", "2099-04 1.00;" + bad)["months"], [])
        valid = "2099-04 1.00"
        for more in ("Total paid:", TOTAL.format("1.00"), "By month:", MONTH + valid):
            row = payment("1.00", valid, extra=more)
            self.assertEqual(row["months"], [] if more.startswith(MONTH.strip())
                             else [["2099-04", 100]])
            self.assertEqual(row["total"], None if more.startswith("Total paid:") else 100)
            self.assertIs(row["consistent"], False)
            self.assertIsNone(row["first"])

    def test_inconsistency_preserves_months(self):
        for months in ("2099-03 1.00", "2100-04 1.00", "9999-12 1.00",
                       "2099-04 0.50;2099-04 0.50", "2099-04 1.01", "2099-04 -1.00"):
            row = payment("1.00", months)
            self.assertEqual(len(row["months"]), len(months.split(";")))
            self.assertIs(row["consistent"], False)
            self.assertIsNone(row["first"])
        self.assertIs(payment("1.00", "2099-04 1.00", year="2099-01")["consistent"], False)
        self.assertIs(payment("1.00", "9999-03 1.00", year="9998/99")["consistent"], True)
