"""Ordinal synthetic checks only. All fixtures here are invented."""

import unittest

from validator import process


def row(source, text, firm=1, practice=True, flags=0):
    return dict(source=source, text=text, firm=firm, practice=practice, flags=flags)


def company(name="The First & Second Ltd.", day="29/2/2024", **kw):
    return row("company_register", "Name: " + name + "\nFormed on: " + day, **kw)


def payment(period="2021_22", amount="10.25", name="First_and_Second Limited", **kw):
    return row(
        "payments",
        "First financial year " + period + "\nSupplier: " + name + "\nTotal paid: GBP "
        + amount + " on 1 lines, 1 invoice numbers",
        **kw,
    )


def anchor(source="contracts_finder", title="Third Fourth", day="1/4/2020",
           desc="Fifth Sixth Seventh Eighth Ninth Tenth", name="First and Second LTD",
           **kw):
    if source == "contracts_register":
        text = "Contract: " + title + "\nStart date: " + day + "\nSupplier: " + name
    else:
        text = "Title: " + title + "\nPublished: " + day + "\nAwarded to: " + name
    return row(source, text + "\nDescription: " + desc, **kw)


def claim(op, refs, loc=None, year=None, span=""):
    return dict(op=op, refs=refs, loc=["firm", ""] if loc is None else loc,
                year=year, span=span)


def result(status, answer=None):
    return {"status": status, "answer": answer}


def check(rows, *claims):
    return process({"rows": rows, "claims": list(claims)})


def status(rows, entry):
    return check(rows, entry)[0]["main"]["status"]


_TITLE = ["title", "Third Fourth"]
_DATED = ["dated", "Third Fourth"]
_FRAGMENT = ["fragment", "Fifth Sixth Seventh Eighth"]


class Validation(unittest.TestCase):
    def test_every_operation(self):
        rows = [
            anchor(name="First & Second Limited. Award 1, Fifth"),
            company(), payment(), payment("2023/24", "-0.60"),
            payment("2020-21", name="Fifth", firm=2),
        ]
        claims = [
            claim("formed", [1]), claim("paid", [2]),
            claim("passage", [0], _TITLE, span=[6, 11]),
            claim("supplier_date", [0, 1], _DATED),
            claim("supplier_spend", [0, 3], _FRAGMENT),
            claim("supplier_pair", [0, 1, 2], _TITLE),
            claim("supplier_total", [0, 2, 3], _FRAGMENT),
            claim("fiscal_total", [2, 3]), claim("absent_year", [1], year=2020),
        ]
        answers = ["2024-02-29", 1025, "Sixth", "2024-02-29", -60,
                   ["2024-02-29", 1025], 965, 965]
        expected = [result("ok", answer) for answer in answers] + [result("absence_pending")]
        self.assertEqual(check(rows, *claims),
                         [dict(main=item, practice=item) for item in expected])

    def test_independent_sizes(self):
        rows = [company(), payment(practice=False),
                payment(name="Third", firm=2, practice=True)]
        actual = check(rows, claim("paid", [1]), claim("absent_year", [0], year=2021))
        self.assertEqual(actual[0], dict(main=result("ok", 1025), practice=None))
        self.assertEqual(actual[1], dict(main=result("period"),
                                         practice=result("absence_pending")))

    def test_absent_unrepresented_or_unknown(self):
        entry = claim("absent_year", [0], year=2021)
        rows = [row("company_register", "Name: First"),
                payment(name="Second", firm=2, practice=False)]
        self.assertEqual(check(rows, entry)[0],
                         dict(main=result("absence_pending"), practice=result("period")))
        rows.append(payment("2022-29", name="First", flags=2))
        self.assertEqual(status(rows, entry), "period")
        self.assertEqual(status(rows, claim("formed", [0])), "format")

    def test_all_other_party_sources(self):
        entry = claim("formed", [0])
        for kind, label in [("payment_reports", "Company"), ("slavery_register", "Organisation"),
                            ("ownership", "Firm")]:
            for firm in (None, 2):
                other = row(kind, label + ": First-and-Second Limited", firm=firm,
                            practice=False, flags=1)
                self.assertEqual(check([company(), other], entry)[0],
                                 dict(main=result("collision"),
                                      practice=result("ok", "2024-02-29")))

    def test_competing_rows_with_repeated_fields(self):
        other = row("ownership", "Firm: Sixth\nFirm: First & Second Ltd", firm=2)
        self.assertEqual(status([company(), other], claim("formed", [0])), "collision")
        rows = [company(), company("Fifth", flags=2)]
        self.assertEqual(status(rows, claim("formed", [0])), "collision")
        rows = [payment(), payment(name="Fifth", flags=1)]
        self.assertEqual(status(rows, claim("paid", [0])), "period")

    def test_party_normalization(self):
        entry = claim("supplier_date", [0, 1], _TITLE)
        rows = [anchor(name="The Pre\u0301mier & SECOND ltd., 3"), company("Prémier_and_second LIMITED")]
        self.assertEqual(status(rows, entry), "ok")
        for other in ("Premier & Second Ltd", "The the Prémier & Second Ltd",
                      "Prémier & Second Limited Third"):
            self.assertEqual(status([rows[0], company(other)], entry), "collision")
        self.assertEqual(status([rows[0], company("Prémier & Second Limited", firm=2)],
                                entry), "collision")

    def test_invalid_party(self):
        for name in ("", "  ", "123", "3 & 4", "The", "The 123", "[First]", "First; Second"):
            self.assertEqual(status([company(name)], claim("formed", [0])), "format")
        for value in ("", ", First", ". Award First", "First\nAwarded to: First"):
            self.assertEqual(status([anchor(name=value), company("First")],
                                    claim("supplier_date", [0, 1], _TITLE)), "format")

    def test_blocked_records(self):
        for blocked in (1, 2, 4, 7):
            self.assertEqual(status([payment(flags=blocked)], claim("paid", [0])), "scope")
        self.assertEqual(status([company(firm=None)], claim("formed", [0])), "scope")

    def test_required_fields(self):
        first = company(day="2024-02-29")
        first["text"] += "\nFormed on: 2024-02-29"
        self.assertEqual(status([first], claim("formed", [0])), "format")
        second = payment()
        second["text"] += "\nTotal paid:"
        self.assertEqual(status([second], claim("paid", [0])), "format")
        third = anchor()
        third["text"] += "\nTitle: Third Fourth"
        self.assertEqual(status([third, company()], claim("supplier_date", [0, 1], _TITLE)),
                         "locator")
        fourth = anchor()
        fourth["text"] += "\nDescription: First"
        self.assertEqual(status([fourth], claim("passage", [0], _TITLE, span=[0, 5])), "term")
        self.assertEqual(status([fourth, company()],
                                claim("supplier_date", [0, 1], _FRAGMENT)), "locator")

    def test_real_calendar(self):
        for day in ("2023-02-29", "2024-2-29", "2024-04-31", "31/4/2020",
                    "29/2/1900", "02/02/00", "2021-01-０１", "0/1/2020"):
            self.assertEqual(status([company(day=day)], claim("formed", [0])), "format")
        for day in ("2000-02-29", "29/2/2000", "29/02/2000"):
            self.assertEqual(status([company(day=day)], claim("formed", [0])), "ok")

    def test_year_header_and_unknowns(self):
        entry = claim("paid", [0])
        no_label = payment()
        no_label["text"] = no_label["text"].replace("financial year ", "")
        self.assertEqual(status([no_label], entry), "period")
        for period in ("1999-00", "2022/23", "2022_23"):
            self.assertEqual(status([payment(period)], entry), "ok")
        for period in ("2020-22", "２０２０-21", "2020-2021", "2020 21", "2020-21.",
                       "2020/20", "12020-21", "0000-01"):
            self.assertEqual(status([payment(period)], entry), "period")
            rows = [payment(), payment(period, flags=1, practice=False)]
            self.assertEqual(check(rows, entry)[0],
                             dict(main=result("period"), practice=result("ok", 1025)))

    def test_pence_grammar(self):
        for amount in ("0.0", "2.000", "+3.33", "3,000.00", "２.00", "2x00", "--1.00"):
            self.assertEqual(status([payment(amount=amount)], claim("paid", [0])), "format")
        for amount, expected in (("0.00", 0), ("-0.01", -1), ("0001.03", 103),
                                 ("9007199254740993.99", 900719925474099399)):
            actual = check([payment(amount=amount)], claim("paid", [0]))[0]["main"]
            self.assertEqual(actual, result("ok", expected))
            self.assertIs(type(actual["answer"]), int)

    def test_strict_arithmetic(self):
        entry = claim("fiscal_total", [0, 1])
        for left, right, expected in (
                ("0.01", "0.99", "arithmetic"), ("-0.01", "-0.99", "arithmetic"),
                ("0.01", "0.98", "ok"), ("0.00", "1.00", "arithmetic"),
                ("2.00", "-2.00", "arithmetic"), ("-2.01", "2.00", "ok"),
                ("1.00", "-101.00", "arithmetic"), ("-1.00", "100.99", "ok")):
            rows = [payment(amount=left), payment("2022-23", right)]
            self.assertEqual(status(rows, entry), expected)
            self.assertEqual(status(rows[::-1], entry), "period")

    def test_role_and_order(self):
        rows = [company(), payment(), anchor("contracts_register")]
        for entry in (claim("supplier_pair", [2, 1, 0], _TITLE),
                      claim("paid", [0]), claim("formed", [0, 1]),
                      claim("fiscal_total", [1, 1]),
                      claim("passage", [2], _TITLE, span=[0, 5]), claim("third", [0])):
            self.assertEqual(status(rows, entry), "role")
        self.assertEqual(status(rows, claim("supplier_pair", [2, 0, 1], _TITLE)), "ok")

    def test_title_scope(self):
        rows = [anchor(), company(), anchor("contracts_register"),
                anchor("find_a_tender", title="THIRD_Fourth!", day="2021-04-01",
                       practice=False, flags=1)]
        actual = check(rows, claim("supplier_date", [0, 1], _TITLE),
                       claim("supplier_date", [0, 1], _DATED),
                       claim("supplier_date", [2, 1], _TITLE))
        self.assertEqual(actual[0], dict(main=result("locator"),
                                         practice=result("ok", "2024-02-29")))
        self.assertEqual(actual[1]["main"]["status"], "ok")
        self.assertEqual(actual[2]["main"]["status"], "ok")
        rows[-1] = anchor("find_a_tender", title="third FOURTH", day="2020-04-01",
                          practice=False, flags=2)
        self.assertEqual(status(rows, claim("supplier_date", [0, 1], _DATED)), "locator")

    def test_unqualified_title(self):
        rows = [anchor(day=""), company()]
        for mode, expected in ((_TITLE, "ok"), (_DATED, "locator"), (_FRAGMENT, "locator"),
                               (["title", "third fourth"], "locator"), (None, "locator")):
            self.assertEqual(status(rows, claim("supplier_date", [0, 1], mode)), expected)
        self.assertEqual(status(rows, claim("formed", [1], _TITLE)), "locator")

    def test_fragment_collisions(self):
        rows = [anchor(), company(),
                anchor("find_a_tender", title="First", day="2020-04-01",
                       desc="FIFTH_SIXTH, Seventh Eighth", flags=2, practice=False)]
        entry = claim("supplier_date", [0, 1], _FRAGMENT)
        self.assertEqual(check(rows, entry)[0], dict(main=result("locator"),
                                                     practice=result("ok", "2024-02-29")))
        rows[-1]["text"] += "\nDescription: Fifth"
        self.assertEqual(status(rows, entry), "locator")

    def test_fragment_boundaries(self):
        rows = [anchor(), company()]
        for literal in ("Fifth Sixth Seventh", "ifth Sixth Seventh Eighth",
                        "Fifth Sixth Seventh Eight", "fifth Sixth Seventh Eighth",
                        "Fifth Sixth Seventh Eighth "):
            self.assertEqual(status(rows, claim("supplier_date", [0, 1],
                                                ["fragment", literal])), "locator")
        rows[0] = anchor(title="SIXTH_SEVENTH")
        self.assertEqual(status(rows, claim("supplier_date", [0, 1], _FRAGMENT)), "locator")
        long = " ".join(["First"] * 15)
        self.assertEqual(status([anchor(desc=long), company()],
                                claim("supplier_date", [0, 1], ["fragment", long])), "locator")

    def test_passage_boundaries(self):
        rows = [anchor(desc="  ① Prémier Second Third Fourth   ")]
        for offsets in ([2, 9], [0, 1]):
            self.assertEqual(status(rows, claim("passage", [0], _TITLE, span=offsets)), "ok")
        for offsets in ([3, 9], [2, 8], [2, 10], [2, 2], [-1, 0], [False, 1],
                        [2, 900], [2.0, 9], [], "Prémier"):
            self.assertEqual(status(rows, claim("passage", [0], _TITLE, span=offsets)), "term")
        self.assertEqual(status(rows, claim("passage", [0], _TITLE, span=[17, 29])), "term")

    def test_passage_uniqueness_and_overlap(self):
        for text in ("First second FIRST", "First-first", "First_First"):
            self.assertEqual(status([anchor(desc=text)],
                                    claim("passage", [0], _TITLE, span=[0, 5])), "term")
        self.assertEqual(status([anchor(desc="First " * 3)],
                                claim("passage", [0], _TITLE, span=[0, 11])), "term")
        rows = [anchor()]
        for offsets, expected in (([0, 5], "term"), ([20, 32], "term"), ([27, 32], "ok")):
            self.assertEqual(status(rows, claim("passage", [0], _FRAGMENT, span=offsets)),
                             expected)

    def test_date_in_qualified_locator(self):
        rows = [anchor(desc="2020 First Second")]
        self.assertEqual(status(rows, claim("passage", [0], _DATED, span=[0, 4])), "term")
        self.assertEqual(status(rows, claim("passage", [0], _TITLE, span=[0, 4])), "ok")

    def test_several_visible_parties(self):
        for sep in (" / ", ";", "|"):
            other = row("ownership", "Firm: First" + sep + "Second", firm=None, flags=4)
            self.assertEqual(status([company("First"), other], claim("formed", [0])),
                             "collision")

    def test_longer_fragment_match(self):
        loc = ["fragment", "Fifth Sixth Seventh Eighth Ninth"]
        rows = [anchor(), company(), anchor("find_a_tender", title="Tenth",
                                           desc="Fifth Sixth Seventh Eighth Tenth")]
        self.assertEqual(status(rows, claim("supplier_date", [0, 1], loc)), "ok")
        rows[2] = anchor("find_a_tender", title="Tenth",
                         desc="Fifth Sixth Seventh Eighth Ninth Tenth")
        self.assertEqual(status(rows, claim("supplier_date", [0, 1], loc)), "locator")

    def test_marker_and_contact_omissions(self):
        for text in ("[First]", "https://first.invalid", '@'.join(('first','example.invalid')),
                     "first.invalid", "00000 000000"):
            self.assertEqual(status([anchor(title=text), company()],
                                    claim("supplier_date", [0, 1], ["title", text])), "locator")
            start = text.lower().find("first")
            if start >= 0:
                self.assertEqual(status([anchor(desc=text)],
                                        claim("passage", [0], _TITLE,
                                              span=[start, start + 5])), "term")

    def test_malformed_claims(self):
        entry = claim("formed", [0])
        malformed = [None, [], {}, dict(entry, answer=None), dict(entry, requests=[]),
                     dict(entry, refs=[False]), dict(entry, refs=[-1]),
                     dict(entry, refs=[1]), dict(entry, refs=[0.0]), dict(entry, refs=[])]
        for item in malformed:
            self.assertEqual(check([company()], item),
                             [dict(main=result("format"), practice=result("format"))])
        self.assertEqual(status([company()], dict(entry, year=False)), "period")
        self.assertEqual(status([company()], dict(entry, span=None)), "term")

    def test_malformed_payloads(self):
        for invalid in (None, [], {}, {"claims": [], "rows": [], "third": []},
                        {"claims": {}, "rows": []}, {"rows": [None], "claims": []}):
            with self.assertRaises(ValueError):
                process(invalid)
        for key, bad in (("firm", False), ("firm", 0), ("flags", True), ("practice", 1),
                         ("text", 0), ("source", None), ("third", 1)):
            with self.assertRaises(ValueError):
                check([dict(company(), **{key: bad})], claim("formed", [0]))

    def test_batch_order_no_state(self):
        rows = [company(), payment(), anchor()]
        entries = [claim("paid", [1]), claim("formed", [0]),
                   claim("supplier_spend", [2, 1], _FRAGMENT)]
        expected = check(rows, *entries)
        self.assertEqual(check(rows, *entries[::-1]), expected[::-1])
        self.assertEqual(check(rows, *entries), expected)
        self.assertEqual(check(rows), [])
        self.assertEqual(check([]), [])
