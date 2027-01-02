"""Synthetic ordinal fixtures for the independent supplementary verifier."""

from copy import deepcopy
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parent))
from verify_more import process

WORDS = "First Second Third Fourth Fifth Sixth Seventh Eighth"
TERM = {"op": "term", "refs": [0], "loc": "Twelfth", "group": 0}
AGE = {"op": "age", "refs": [0, 1], "loc": "Thirteenth", "group": None}
LEXICON = [["ninth", "tenth", "ninth tenth", "ninth tenth eleventh", "tenth eleventh"]]
MONTHS = "2001-03 2.70; 2000-12 0.01; 2000-04 -0.02; 2000-05 0.00"
POSITIVE = ["2000-12", 8]


def row(source, text, firm=1, practice=True, flags=0):
    return {"source": source, "text": text, "firm": firm, "practice": practice, "flags": flags}


def notice(phrase="NinTH TenTH Eleventh", title="Twelfth", day="2000-02-29",
           party="Thirteenth", source="contracts_finder"):
    return row(source, f"Title: {title}\nPublished: {day}\nDescription: {WORDS} {phrase}"
                       f"\nAwarded to: {party}")


def company(name="Thirteenth", formed="30/4/2000"):
    return row("company_register", f"Name: {name}\nFormed on: {formed}")


def payment(name="The Thirteenth", period="2000/01", months=MONTHS, amount="2.69"):
    return row("payments", f"First financial year {period}\nSupplier: {name}\n"
                           f"Total paid: GBP {amount} on 4 lines, 4 invoice numbers\n"
                           f"By month: {months}")


def run(rows, claims, groups=LEXICON):
    return process({"rows": rows, "claims": claims, "groups": groups})


def check(rows, claim=TERM, groups=LEXICON):
    return run(rows, [claim], groups)[0]


def good(value):
    return {"status": "ok", "answer": value}


def bad(status):
    return {"status": status, "answer": None}


class SupplementalTests(unittest.TestCase):
    def reject(self, rows, claim=TERM, groups=LEXICON):
        result = check(rows, claim, groups)
        self.assertEqual(set(result), {"main", "practice"})
        for outcome in result.values():
            if outcome is None:
                continue
            self.assertIn(outcome["status"], {"scope", "collision", "role", "format",
                                             "locator", "term", "arithmetic", "period"})
            self.assertEqual(outcome, bad(outcome["status"]))

    def test_nested_case_and_independent_groups(self):
        groups = LEXICON + [["tenth", "tenth"], ["tenth eleventh"], ["eleventh ninth"]]
        claims = [dict(TERM, group=i) for i in range(len(groups))]
        rows = [notice()]
        before = deepcopy((rows, claims, groups))
        output = run(rows, claims, groups)
        self.assertEqual((rows, claims, groups), before)
        expected = [good("NinTH TenTH Eleventh"), good("TenTH"), good("TenTH Eleventh"),
                    bad("term")]
        self.assertEqual(output, [{"main": value, "practice": value} for value in expected])
        self.assertEqual(run(rows, claims, groups), output)

    def test_overlapping_and_repeated_terms(self):
        for phrase in ("Ninth Tenth Eleventh", "Ninth Tenth Ninth Tenth",
                       "Tenth Eleventh Ninth Tenth"):
            self.reject([notice(phrase)], groups=[["ninth tenth", "tenth eleventh"]])
        for phrase in ("Ninth Ninth", "Ninth tenth eleventh Ninth",
                       "Ninth tenth eleventh Ninth_tenth", "Ninth Tenth Ninth"):
            self.reject([notice(phrase)])
        self.assertEqual(check([notice("Ninth Ninth Ninth")],
                               groups=[["ninth", "ninth ninth", "ninth ninth ninth"]])
                         ["main"], good("Ninth Ninth Ninth"))

    def test_exact_normalized_and_literal(self):
        for phrase in ("Ninth  Tenth", "Ninth-Tenth", "Ninth\tTenth",
                       "Ninth_Tenth", "Ninth\u00a0Tenth", "Ninth: Tenth",
                       "NinTH tenTH_", "Ninth & Tenth"):
            groups = [["ninth", "ninth tenth", "ninth and tenth"]]
            self.reject([notice(phrase)], groups=groups)
        for phrase in ("_Ninth", "Ninth1", "Ninths", "Ninth\u0301", "Ninth Ninth_",
                       "ÉNinth", "Ninthß", "Nİnth"):
            with self.subTest(phrase=phrase):
                self.reject([notice(phrase)], groups=[["ninth"]])
        self.assertEqual(check([notice("Fïrst ß. (Ninth).")])["main"], good("Ninth"))
        self.assertEqual(check([notice("Ninth And Tenth")], groups=[["ninth and tenth"]])
                         ["main"], good("Ninth And Tenth"))
        self.reject([notice("Ninth And Tenth Ninth & Tenth")], groups=[["ninth and tenth"]])

    def test_exhaustive_small_interval_oracle(self):
        patterns = [["ninth", "ninth tenth", "tenth tenth"],
                    ["ninth tenth", "tenth ninth", "tenth", "tenth ninth tenth"],
                    ["ninth", "ninth ninth", "ninth ninth ninth"],
                    ["tenth", "ninth", "tenth ninth"]]
        rows, claims, expected = [], [], []
        for size in range(1, 6):
            for seq in product(("ninth", "tenth"), repeat=size):
                title = f"{len(rows) + 100}th"
                rows.append(notice(" ".join(seq), title=title))
                for idx, phrases in enumerate(patterns):
                    claims.append(dict(TERM, group=idx, refs=[len(rows) - 1], loc=title))
                    intervals = [(i, j) for i in range(size) for j in range(i + 1, size + 1)
                                 if " ".join(seq[i:j]) in phrases]
                    survivors = [(i, j) for i, j in intervals if not any(
                        (i, j) != (a, b) and a <= i and j <= b for a, b in intervals)]
                    if len(survivors) == 1:
                        left, right = survivors[0]
                        expected.append(good(" ".join(seq[left:right])))
                    else:
                        expected.append(bad("term"))
        self.assertEqual([item["main"] for item in run(rows, claims, patterns)], expected)

    def test_description_only_and_outside(self):
        for extra in ("\nFirst: ninth-tenth eleventh", "\nNinth Tenth Eleventh",
                      "\nDescription: First", "\nAwarded to: Thirteenth",
                      "\nTitle: Twelfth", "\nPublished: 2000-02-29"):
            current = notice()
            current["text"] += extra
            self.reject([current])
        self.reject([notice(title="Ninth Tenth Eleventh")],
                    dict(TERM, loc="Ninth Tenth Eleventh"))
        self.reject([notice(party="Ninth Tenth Eleventh")])
        current = notice("Ninth")
        current["text"] = current["text"].replace(WORDS, "First Second Third Fourth Fifth Sixth")
        self.reject([current])
        current["text"] += "\nSeventh Eighth"
        self.reject([current])
        current["text"] = current["text"].replace("Sixth", "Sixth Seventh")
        self.assertEqual(check([current])["main"], good("Ninth"))
        current["text"] = "First: Description: Ninth\n" + current["text"]
        self.reject([current])

    def test_labels_placeholders_and_dates(self):
        for field in ("Awarded to", "Title", "Published", "Description"):
            for replace in (" " + field + ":", field + " :", field.lower() + ":"):
                current = notice()
                current["text"] = current["text"].replace(field + ":", replace)
                self.reject([current])
        for value in ("", "---", "[Redacted]", "N/A", "Unknown"):
            self.reject([notice(title=value)], dict(TERM, loc=value))
            self.reject([notice(party=value)])
        for value in ("2001-02-29", "29/2/1900", "31/4/2000", "2000-2-29", "2000-02",
                      "2/3/00", "0000-01-01", "2/2/２０００"):
            self.reject([notice(day=value)])
            self.reject([company(formed=value), payment()], AGE)
        for value in ("2000-02-29", "29/02/2000", "1/1/0001"):
            self.assertEqual(check([notice("Ninth", day=value)])["main"], good("Ninth"))

    def test_notice_collision_respects_size(self):
        original = notice("Ninth", title="Twélfth & Third")
        duplicate = notice("First", title="TWE\u0301LFTH_AND-THIRD", day="29/2/2000",
                           source="find_a_tender")
        duplicate["text"] += "\nPublished: 2001-01-01\nTitle: First"
        duplicate.update(firm=None, flags=7, practice=False)
        duplicate["text"] = duplicate["text"].replace("Thirteenth", "Fourteenth")
        claim = dict(TERM, loc="Twélfth & Third")
        self.assertEqual(check([original, duplicate], claim),
                         {"main": bad("collision"), "practice": good("Ninth")})
        duplicate["practice"] = True
        self.reject([original, duplicate], claim)
        duplicate["text"] = duplicate["text"].replace("29/2/2000", "28/2/2000")
        self.assertEqual(check([original, duplicate], claim)["main"], good("Ninth"))
        self.reject([original], dict(TERM, loc="Twélfth and Third"))

    def test_party_scope_and_collision_coverage(self):
        labels = (("company_register", "Name"), ("contracts_finder", "Awarded to"),
                  ("find_a_tender", "Awarded to"), ("contracts_register", "Supplier"),
                  ("payments", "Supplier"), ("ownership", "Firm"),
                  ("payment_reports", "Company"), ("slavery_register", "Organisation"))
        for source, label in labels:
            extra = ", Fourteenth" if label == "Awarded to" else ""
            for firm in (2, None):
                other = row(source, f"{label}: First\n{label}: The Thirteenth{extra}",
                            firm=firm, practice=False, flags=5)
                for rows, claim, value in (([notice("Ninth")], TERM, "Ninth"),
                                           ([company(), payment()], AGE, POSITIVE)):
                    self.assertEqual(check(rows + [other], claim),
                                     {"main": bad("collision"), "practice": good(value)})
        for suffix in (", Fourteenth", ". Award Fourteenth"):
            source = notice("Ninth", party="Thirteenth" + suffix)
            self.reject([source, row("ownership", "Firm: Thirteenth", firm=None)])
            self.assertEqual(check([source, row("ownership", "Firm: Fourteenth", firm=None)])
                             ["main"], good("Ninth"))
        for party in ("[Thirteenth]", "123", ", First", ". Award First", "The", "&", "The 1 & 2"):
            self.reject([notice(party=party)])
        for flag in (1, 2, 4, 7):
            self.reject([dict(notice(), flags=flag)])
            self.reject([company(), dict(payment(), flags=flag)], AGE)
        for firm in (None, -1, 0, True):
            self.reject([dict(notice(), firm=firm)])

    def test_cross_source_identity(self):
        name = "The Thirteenth & Fourteenth Ltd."
        claim = dict(AGE, loc=name)
        for alias in ("Thirteenth AND Fourteenth LIMITED", "Thirteenth_and Fourteenth-Ltd"):
            self.assertEqual(check([company(name), payment(alias)], claim)["main"], good(POSITIVE))
        for alias in ("Thirteenth", "Thirteenth the Fourteenth Ltd",
                      "Thirteenth and Fourteenth Ltd [First]"):
            self.reject([company(name), payment(alias)], claim)
        self.reject([company(), dict(payment(), firm=2)], AGE)
        self.reject([company(), payment()], dict(AGE, loc="The Thirteenth"))
        for label, value in (("Name", "Thirteenth"), ("Formed on", "30/4/2000")):
            current = company()
            current["text"] += f"\n{label}: {value}"
            self.reject([current, payment()], AGE)

    def test_multiname_contributions(self):
        for joiner in (";", " | ", "/", " / ", "；", "｜", "／", " ∕ ", "⁄", "¦"):
            name = "Thirteenth" + joiner + "Fourteenth"
            self.reject([notice("Ninth", party=name)])
            self.reject([company(name), payment(name)], dict(AGE, loc=name))
            self.reject([company("Thirteenth Fourteenth"), payment(name)],
                        dict(AGE, loc="Thirteenth Fourteenth"))
        for name in ("Thirteenth;", "/ Thirteenth", "Thirteenth | Thirteenth"):
            self.reject([notice("Ninth", party=name)])

    def test_flagged_second_winners(self):
        for sep in ("; ", " | ", " / "):
            for firm, flags in ((None, 4), (2, 1), (1, 2), (2, 0)):
                other = notice("First", title="Fourteenth", source="find_a_tender",
                               party="Fifteenth" + sep + "The Thirteenth, Sixteenth")
                other.update(firm=firm, flags=flags, practice=False)
                for rows, claim, value in (([notice("Ninth")], TERM, "Ninth"),
                                           ([company(), payment()], AGE, POSITIVE)):
                    result = check(rows + [other], claim)
                    self.assertEqual(result, {"main": bad("collision"), "practice": good(value)})
                other["practice"] = True
                self.reject([notice("Ninth", party="Fifteenth"), other])
                self.reject([notice("Ninth"), other])
                self.assertEqual(check([notice("Ninth", party="Sixteenth"), other])["main"],
                                 good("Ninth"))
        other = row("ownership", "Firm: First | Second; The Thirteenth", firm=None, flags=4)
        self.reject([company(), payment(), other], AGE)
        other = row("payment_reports", "Company: Third / The Thirteenth", firm=2, flags=1)
        self.reject([notice(), other])

    def test_multiple_award_fields(self):
        other = notice("Ninth", title="First", party="Second")
        other["text"] += "\nAwarded to: The Thirteenth. Award Third"
        self.reject([other], dict(TERM, loc="First"))
        for firm, flags in ((2, 1), (None, 4), (1, 0)):
            other.update(firm=firm, flags=flags)
            self.reject([notice("Ninth", party="Second"), other])
            self.reject([notice("Ninth"), other])
            self.reject([company(), payment(), other], AGE)
        inline = notice(title="First", party="Second, Third; Awarded to: The Thirteenth")
        self.reject([inline], dict(TERM, loc="First"))
        self.reject([notice(), dict(inline, firm=None, flags=4)])

    def test_contact_and_mask_spans(self):
        cases = (
            "https://first.invalid/Ninth", "@".join(('Ninth','first.invalid')), "@".join(('first','Ninth.invalid')),
            "www.Ninth.invalid", "Ninth.invalid/first", "//first/Ninth", "ftp://Ninth",
            "first＠Ninth．invalid", "[Ninth]", "[First [Second] Ninth]",
            "［Ninth］", "[First Ninth", "Ninth Second]", "<First Ninth>", "{Ninth}",
            "***Ninth***", "Ninth\u200b", "First\u202eNinth",
        )
        for phrase in cases:
            with self.subTest(phrase=phrase):
                self.reject([notice(phrase)])
        for phrase in ("[First] Ninth", "https://first.invalid/second Ninth",
                       "@".join(('Ninth Second','first.invalid')), "Ninth +000 000 0000", "(Ninth)"):
            self.assertEqual(check([notice(phrase)])["main"], good("Ninth"))
        for text, term in (("Tel: +000 000 0000", "tel"), ("Phone: (000) 000-0000", "phone"),
                           ("Mobile 000-000-0000", "mobile"), ("+000 000 0000", "0000"),
                           ("(000) 111-2222", "111"), ("0000000", "0000000"),
                           ("Ninth [Tenth]", "ninth tenth"), ("[Ninth Tenth]", "ninth tenth"),
                           ("@".join(('Ninth Tenth','first.invalid')), "ninth tenth")):
            self.reject([notice(text)], groups=[[term]])

    def test_unsafe_locators(self):
        for locator in ("First https://second.invalid", "@".join(('First','second.invalid')), "First.invalid",
                        "First [Second]", "First <Second>", "First {Second}", "First\u200b",
                        "First 0000000", "First +000 000 0000", "First Tel: 000", "First ***",
                        "First\tSecond", "First [Second", "First redacted", "First ［Second］"):
            with self.subTest(locator=locator):
                self.reject([notice("Ninth", title=locator)], dict(TERM, loc=locator))
                self.reject([company(locator), payment(locator)], dict(AGE, loc=locator))

    def test_age_signed_pence_boundaries_and_zero_gap(self):
        for period in ("2000-01", "2000_01", "2000/01"):
            self.assertEqual(check([company(), payment(period=period)], AGE),
                             {"main": good(POSITIVE), "practice": good(POSITIVE)})
        for months, amount, expected in (
                ("2000-04 0.01", "0.01", ["2000-04", 0]),
                ("2000-05 0.01;2000-04 -0.01", "0.00", ["2000-05", 1]),
                (" 2001-03 0.01 ; 2000-05 -1.01 ", "-1.00", ["2001-03", 11]),
                ("2000-12 0.10; 2000-06 0.20", "0.30", ["2000-06", 2]),
                ("2000-12 -0.00; 2001-01 0.01", "0.01", ["2001-01", 9]),
                ("2000-10 9007199254740993.01", "9007199254740993.01", ["2000-10", 6])):
            self.assertEqual(check([company(), payment(months=months, amount=amount)], AGE)
                             ["main"], good(expected))
        self.assertEqual(check([company(formed="1998-12-31"),
                                payment(period="1999-00", months="2000-02 1.00", amount="1.00")],
                               AGE)["main"], good(["2000-02", 14]))

    def test_age_invalid_period_totals_and_months(self):
        for period in ("2000/02", "2000", "2000-2001", "２０００/01", "2000:01", "2000-01."):
            self.reject([company(), payment(period=period)], AGE)
        for header in ("First Financial year", "First financial  year", "First prefinancial year",
                       "First financial year ", "First\nSecond"):
            current = payment()
            current["text"] = current["text"].replace("First financial year", header)
            self.reject([company(), current], AGE)
        for entry in ("2000-03 1.00", "2001-04 1.00", "2000-13 1.00", "2001-00 1.00",
                      "2000-04 0.50;2000-04 0.50", "2000-04 +1.00", "2000-04 1.0",
                      "2000-04 1.000", "2000-04 GBP 1.00", "2000-04  1.00", "2000-4 1.00",
                      "2000-04 1.00;", ";2000-04 1.00", "2000-04 １.００", "2000-04 0,001.00",
                      "2000-04 1.01", "2000-04 1.00; ; 2000-05 0.00", ""):
            self.reject([company(), payment(months=entry, amount="1.00")], AGE)
        for amount in ("2.7", "2.690", "+2.69", "２.６９", "2.70", "2,69"):
            self.reject([company(), payment(amount=amount)], AGE)
        for label in ("By month", "Total paid", "Supplier"):
            current = payment()
            current["text"] += f"\n{label}: "
            self.reject([company(), current], AGE)
        for amount in ("-0.01", "0.00", "-0.00"):
            self.reject([company(), payment(months="2000-06 " + amount, amount=amount)], AGE)
        for date in ("1/5/2000", "2001-01-01"):
            self.reject([company(formed=date), payment()], AGE)

    def test_age_inventory_and_sizes(self):
        for other in (company(), payment(), payment(period="2000/02"),
                      payment(period="1998-01"), payment(period="")):
            other.update(practice=False, flags=3)
            output = check([company(), payment(), other], AGE)
            self.assertEqual(output["practice"], good(POSITIVE))
            self.assertNotEqual(output["main"]["status"], "ok")
        rows = [company(), dict(payment(), practice=False), payment(period="2001/02")]
        self.assertEqual(check(rows, AGE), {"main": good(POSITIVE), "practice": None})
        self.assertEqual(check([dict(notice(), practice=False)])["practice"], None)

    def test_claim_shape_and_order(self):
        for claim in (None, {}, dict(TERM, answer="Ninth"), dict(TERM, refs=[]),
                      dict(TERM, refs=[False]), dict(TERM, refs=[-1]), dict(TERM, refs=[1]),
                      dict(TERM, op="age"), dict(TERM, group=True), dict(TERM, group=-1),
                      dict(TERM, group=None), dict(TERM, group=1), dict(TERM, refs="0")):
            self.reject([notice()], claim)
        for claim in (dict(AGE, refs=[1, 0]), dict(AGE, refs=[0, 0]), dict(AGE, group=0),
                      dict(AGE, op="term"), dict(AGE, refs=[0, 1, 2])):
            self.reject([company(), payment()], claim)
        self.reject([company(), payment()], TERM)
        self.assertEqual(run([], []), [])

    def test_scale(self):
        def ordinal(n):
            suffix = "th" if n % 100 in (11, 12, 13) else {
                1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
            return str(n) + suffix

        groups = [[" ".join([ordinal(i + 1)] * (1 + i % 6))] for i in range(2000)]
        rows, claims, expected = [], [], []
        for i in range(2717):
            title = ordinal(10000 + i)
            indices = [(4 * i + offset) % 2000 for offset in range(4)]
            phrase = " ".join(groups[k][0] for k in indices)
            rows.append(notice(phrase, title=title))
            if i < 2500:
                for k in indices:
                    claims.append(dict(TERM, refs=[i], loc=title, group=k))
                    value = good(groups[k][0])
                    expected.append({"main": value, "practice": value})
        self.assertEqual(run(rows, claims, groups), expected)


if __name__ == "__main__":
    unittest.main()
