"""Invented token fixtures for the one-view header verifier."""

import unittest
from copy import deepcopy

from resolve_headers import process


def notice(**updates):
    fields = {
        "Title": ["Zeta"], "Published": ["2000-02-29"],
        "Subject": ["Alpha"], "Procedure": ["Beta"],
    }
    fields.update(updates)
    return {"source": "contracts_finder", "fields": fields}


def contract(**updates):
    fields = {
        "Contract": ["Kappa"], "Start date": ["29/2/2000"],
        "Category": ["Alpha"], "Department": ["Beta"], "Agreement type": ["Gamma"],
    }
    fields.update(updates)
    return {"source": "contracts_register", "fields": fields}


def match(ref=0, mode="scope", extra=False, count=1):
    return {"ref": ref, "mode": mode, "extra": extra, "day_count": count}


def resolve(*rows):
    return process({"rows": list(rows)})


class HeaderResolution(unittest.TestCase):
    def test_schema_is_closed(self):
        self.assertEqual(resolve(), [])
        for bad in (
            None, {}, {"rows": ()}, {"rows": [], "claims": []},
            {"rows": [], "choices": []}, {"rows": [None]},
            {"rows": [dict(notice(), hint=True)]}, {"rows": [dict(notice(), source="phi")]},
            {"rows": [dict(notice(), source="contracts_register")]},
            {"rows": [notice(token=[])]}, {"rows": [notice(Subject="Omega")]},
            {"rows": [notice(Procedure=[False])]}, {"rows": [notice()] * 2718},
        ):
            with self.assertRaises(ValueError):
                process(bad)

    def test_all_variants_platforms_and_no_mutation(self):
        rows = [notice(), dict(notice(), source="find_a_tender"), contract()]
        initial = deepcopy(rows)
        self.assertEqual(resolve(*rows), [
            match(ref, mode, extra)
            for ref in range(3)
            for mode in (("scope", "context") if ref == 2 else ("scope",))
            for extra in (False, True)
        ])
        self.assertEqual(rows, initial)

    def test_calendar_is_strict_and_counts_distinct_rows(self):
        invalid = [
            "1900-02-29", "29/2/2001", "1/13/2000", "0000-02-29", "9/9/99",
            "2000-2-29", "2/29/2000", "29-02-2000", "2000-02-29T00",
            "٢٩/٢/٢٠٠٠", "29/02/２０００", "2000-02-29\n", "",
        ]
        repeated = notice(Published=["29/2/2000", "29/02/2000", "2000-02-29"], Subject=[])
        incomplete = notice(Published=["29/02/2000"], Title=[], Subject=[])
        self.assertEqual(resolve(
            notice(), repeated, incomplete, notice(Published=[]),
            *(notice(Published=[value]) for value in invalid)
        ), [match(count=3), match(extra=True, count=3)])
        for day in ("1/2/0001", "01/2/0001", "1/02/0001", "0001-02-01"):
            self.assertEqual(resolve(notice(Published=[day])), [match(), match(extra=True)])

    def test_competing_days_and_qualifiers_form_every_combination(self):
        rival = notice(
            Published=["2000-03-01", "29/02/2000", "29/02/2000"],
            Title=[], Subject=["alpha", "Sigma"], Procedure=["Omega", "beta", "Theta"]
        )
        self.assertEqual(resolve(notice(), rival), [])
        rival["fields"]["Procedure"] = ["Omega", "Theta"]
        self.assertEqual(resolve(notice(), rival), [match(extra=True, count=2)])
        self.assertEqual(resolve(notice()), [match(), match(extra=True)])

    def test_unsafe_or_missing_title_still_competes(self):
        for rival in (notice(Title=[]), notice(Title=["Unknown"]),
                      notice(Title=["Zeta", "Zeta"]), notice(Title=["Alpha"]),
                      notice(Subject=["<Alpha>"]), notice(Subject=["Alpha", "Alpha"])):
            self.assertEqual(resolve(notice(), rival), [])
        # No phase can infer a pair from qualifiers on two different records.
        self.assertEqual(resolve(
            notice(), notice(Title=[], Procedure=[]), notice(Title=[], Subject=[])
        ), [match(extra=True, count=3)])

    def test_exact_field_and_mode(self):
        a = contract()
        b = contract(Category=["Alpha"], Department=["Delta"])
        c = contract(Category=["Beta"], Department=["Beta"], **{"Agreement type": ["Sigma"]})
        self.assertEqual(resolve(a, b, c), [
            match(0, "scope", True, 3), match(0, "context", True, 3),
            match(1, "scope", True, 3), match(1, "context", False, 3),
            match(1, "context", True, 3), match(2, "scope", False, 3),
            match(2, "context", True, 3),
        ])
        self.assertEqual(resolve(contract(Category=[])), [
            match(mode="context"), match(mode="context", extra=True)
        ])
        self.assertEqual(resolve(contract(Department=["Beta", "Beta"])), [match()])

    def test_unicode_casefold_and_token_boundaries(self):
        a = notice(Subject=["Straße: ωμέγα & E\u0301ta_12"])
        b = notice(Subject=["STRASSE_ΩΜΈΓΑ and ÉTA/12"])
        self.assertEqual(resolve(a, b), [])
        self.assertEqual(resolve(a, notice(Subject=["Straße"])), [
            match(ref, extra=extra, count=2) for ref in (0, 1) for extra in (False, True)
        ])
        self.assertEqual(resolve(notice(Title=["Béta & Tau"], Subject=["X BE\u0301TA_AND:tau Y"])), [])
        self.assertEqual(resolve(notice(Title=["Alpha Tau"], Subject=["Alpha Chi Tau"])),
                         [match(), match(extra=True)])
        self.assertEqual(resolve(notice(Title=["Alp"])), [match(), match(extra=True)])

    def test_secondary_is_required_only_for_pairs(self):
        for secondary in ([], ["Beta", "Beta"], ["ALPHA_"], ["Phi Zeta Psi"], ["TBC"]):
            self.assertEqual(resolve(notice(Procedure=secondary)), [match()])
        for primary in ([], ["Alpha", "Alpha"], ["Zeta"], ["Gamma_ZETA"]):
            self.assertEqual(resolve(notice(Subject=primary)), [])

    def test_safety_applies_to_all_required_text(self):
        unsafe = (
            "", "Ab_Cd_12", "X" * 161, "N/A", "NA", "None", "NULL", "nil", "Unknown",
            "Unspecified", "Other", "TBA", "TBC", "NOT_APPLICABLE", "Not Available",
            "not specified", "not provided", "various", "GENERAL", "Alpha [Phi]",
            "Alpha }", "Alpha {", "<Phi>", "Phi@Chi", "Alpha\rBeta", "Phi\u2028Beta",
            "Phi\nChi", "Phi://Chi", "WWW.Phi", "Phi.test", "Phi.co.uk",
            "Phi (at) Chi", "Phi at Chi dot test", "E-mail: Phi", "email: Phi", "Contact Phi",
            "Phone: Phi", "Tel: Phi", "Fax: Phi", "Mobile: Phi", "Redacted",
            "Phi MASKED", "Withheld", "Phi ***", "Phi XXX", "Phi 0123 456 789",
            "Phi +44 (0) 1234-56789", "Phi (0123) 456.7890", "Phi 0123‑456_789",
        )
        for value in unsafe:
            with self.subTest(token=value):
                self.assertEqual(resolve(notice(Title=[value])), [])
                self.assertEqual(resolve(notice(Subject=[value])), [])
                self.assertEqual(resolve(notice(Procedure=[value])), [match()])
        for valid in ("Alpha 01234567-8", "Ωμέγα", "Y" * 160, "Othertype", "Zxxxxxz"):
            self.assertEqual(resolve(notice(Subject=[valid])), [match(), match(extra=True)])

    def test_full_view_with_disjoint_qualifiers(self):
        rows = [
            contract(Category=["Alpha " + str(i)], Department=["Beta " + str(i)])
            for i in range(2717)
        ]
        self.assertEqual(resolve(*rows), [
            match(ref, mode, extra, 2717)
            for ref in range(2717) for mode in ("scope", "context") for extra in (False, True)
        ])

    def test_many_repeats_do_not_require_a_cross_product(self):
        rival = notice(Title=[], Subject=["Phi"] * 2000 + ["Alpha"],
                       Published=["1/1/2000"] * 2000 + ["29/2/2000"],
                       Procedure=["Chi"] * 2000 + ["Beta"])
        self.assertEqual(resolve(notice(), rival), [])
