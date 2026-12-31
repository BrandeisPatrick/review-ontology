"""Synthetic-only tests. Run with python3 -I -B test_independent_privacy.py."""
import copy
import importlib.util
import pathlib
import unittest

spec = importlib.util.spec_from_file_location(
    "independent_privacy", pathlib.Path(__file__).with_name("independent_privacy.py"))
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)
MAIN, UPDATE, KEYS, FIRMS, NEAR = checker.MAIN, checker.UPDATE, checker.KEYS, checker.FIRMS, checker.NEAR


def fake():
    return {MAIN: [], UPDATE: [], KEYS: [], FIRMS: [], NEAR: [], "masks": []}


def add(d, body, source="payments", split="practice", n=1, company="", official=""):
    file, prefix = (UPDATE, "upd") if split == "update" else (MAIN, "rec")
    rid = f"{prefix}-{len(d[file])+1:04d}"
    row = dict(id=rid, source=source, set=split, text=body, period="test", tokens=17, cleaned=[])
    d[file].append(row)
    d[KEYS].append(dict(id=rid, draft_id="fake-" + rid, source_url="", suppliers_named=n,
                        company_numbers=[company] if company else [], linked_by_same_name=[],
                        doubtful=[], all_linked=bool(company) and n == 1))
    if company:
        firm = next((x for x in d[FIRMS] if x["company_number"] == company), None)
        if not firm:
            firm = dict(company_number=company, official_name=official, former_names=[],
                        in_update_set=False, sources=0, records={}, names={})
            d[FIRMS].append(firm)
        firm["records"].setdefault(source, []).append(rid)
        firm["sources"] = len(firm["records"])
        firm["in_update_set"] |= file == UPDATE
    return row


def change(a, b, text, replacement, index=0, file=MAIN):
    src = a[file][index]
    start = src["text"].index(text)
    dst = b[file][index]
    dst["text"] = dst["text"].replace(text, replacement, 1)
    dst["cleaned"].append("synthetic")
    dst["tokens"] = 13
    return dict(id=src["id"], start=start, end=start + len(text), before=text,
                after=replacement, reason="synthetic")


class Verifier(unittest.TestCase):
    def check(self, a, b=None, edits=None):
        result = checker.verify(a, a if b is None else b, [] if edits is None else edits)
        self.assertEqual(result["verification_error"], 0)
        self.assertTrue(all(type(v) is int for v in result.values()))
        return result

    def test_replay_unicode_and_initials(self):
        a = fake()
        add(a, "Header\nSupplier: İpek Dag\nAlso written: A. Öztürk; K Søren\n"
               "Line texts seen: ask for Dr Léo Díaz at foo＠example.invalid")
        b = copy.deepcopy(a)
        edits = [change(a, b, x, "[personal contact]") for x in
                 ("Dr Léo Díaz", "foo＠example.invalid")]
        r = self.check(a, b, edits[::-1])
        self.assertGreaterEqual(r["original_initials"], 2)
        self.assertGreaterEqual(r["candidate_possible_person_alternate"], 2)
        self.assertEqual(r["original_email"], 1)
        self.assertEqual(r["candidate_email"], 0)
        self.assertEqual(r["candidate_honorific"], 0)
        self.assertEqual(r["replay_mismatches"], 0)
        self.assertEqual(r["edited_unlinked"], 1)

    def test_multi_winner_full_line_not_just_first_comma(self):
        a = fake()
        add(a, "Header\nAwarded to: Example, Ltd, 14 Finch Road, AB1 2CD (lots 1, 2)\n"
               "Awarded to: İzmir, Gül, please contact M. River on +44 (0) 1234 123456 (lots 3)",
            source="find_a_tender", n=2, company="08345678", official="Example, Ltd")
        r = self.check(a)
        self.assertEqual(r["candidate_awards"], 2)
        self.assertEqual(r["candidate_confirmed_label"], 1)
        self.assertEqual(r["candidate_possible_person_label"], 1)
        self.assertEqual(r["candidate_multi_award_rows"], 1)
        self.assertEqual(r["candidate_possible_phone"], 1)
        self.assertEqual(r["candidate_award_address"], 1)
        self.assertEqual(r["candidate_rows_partial"], 1)

    def test_context_inside_unflagged_text(self):
        a = fake()
        add(a, "Header\nDescription: Please contact J. Stone at 07700-900123\n"
               "Do not overlook foo [at] example [dot] invalid.\n"
               "Payment note: Date of birth 01/02/1970, NI number AB 12 34 56 C.\n"
               "Another line with a home at 14 Brook Crescent.")
        r = self.check(a)
        for label in ("email", "initials", "contact_context", "possible_phone",
                      "personal_identifier", "free_address"):
            self.assertGreater(r["candidate_" + label], 0)

    def test_notice_only_with_both_corroborating_fields(self):
        a = fake()
        add(a, "Public notice, Find a Tender 012345-2025\nMore details: 012345-2025",
            source="find_a_tender", n=0)
        k = a[KEYS][0]
        k["draft_id"] = "fts-012345-2025"
        k["source_url"] = "https://www.find-tender.service.gov.uk/Notice/012345-2025"
        r = self.check(a)
        self.assertEqual(r["original_historical_matches"], 2)
        self.assertEqual(r["original_exact_notice_matches"], 1)
        self.assertEqual(r["original_historical_other_matches"], 1)
        self.assertEqual(r["original_possible_phone"], 1)
        k["source_url"] += "/mismatch"
        self.assertEqual(self.check(a).get("original_exact_notice_matches", 0), 0)

    def test_date_overlaps_and_money_are_separate(self):
        a = fake()
        add(a, "Header\nDescription: dates 01-02-2024 03:30\n"
               "Total paid: GBP 01234567890\nPrice: GBP 1,200.00\nValue: 0.10")
        r = self.check(a)
        self.assertGreater(r["original_historical_date_overlaps"], 0)
        self.assertGreater(r["original_historical_amount_overlaps"], 0)
        self.assertEqual(r.get("original_possible_phone", 0), 0)
        b = copy.deepcopy(a)
        edits = [change(a, b, "1,200.00", "[phone]"), change(a, b, "01-02-2024", "[phone]")]
        r = self.check(a, b, edits)
        for name in ("dates_changed", "money_changed", "date_edits", "amount_edits"):
            self.assertEqual(r[name], 1)

    def test_numeric_precision_and_award_tail(self):
        a = fake()
        add(a, "Notice\nReference: A-77B\nAwarded to: Firm, Road. Award date 2025-01-01,"
               " value GBP 1200.00, from 2025-02-01 to 2027-01-01")
        b = copy.deepcopy(a)
        e = change(a, b, "1200.00", "1200.0")
        r = self.check(a, b, [e])
        self.assertEqual(r["non_neutral_replacements"], 1)
        self.assertEqual(r["business_field_changes"], 1)
        self.assertEqual(r["money_changed"], 1)
        b = copy.deepcopy(a)
        e = change(a, b, "A-77B", "[phone]")
        self.assertEqual(self.check(a, b, [e])["business_field_changes"], 1)

    def test_supplier_alias_collision_and_new_duplicates(self):
        a = fake()
        add(a, "Header\nSupplier: Jane Doe", company="09345678", official="Jane Doe")
        add(a, "Header\nSupplier: Lee Kim", split="update", company="09345679", official="Lee Kim")
        b = copy.deepcopy(a)
        edits = [change(a, b, "Jane Doe", "[supplier aBc12345]"),
                 change(a, b, "Lee Kim", "[supplier aBc12345]", file=UPDATE)]
        r = self.check(a, b, edits)
        for key in ("reused_supplier_codes", "codes_cross_update", "new_supplier_collisions",
                    "new_cross_update_aliases", "codes_multiple_origins", "codes_multiple_numbers",
                    "new_duplicate_pairs"):
            self.assertEqual(r[key], 1)
        self.assertEqual(r["verified_supplier_changes"], 2)

    def test_invalid_edits_and_unexplained_changes(self):
        a = fake()
        add(a, "Header\nSupplier: Bravo\nCode: [number]")
        b = copy.deepcopy(a)
        e = change(a, b, "rav", "[personal contact]")
        f = change(a, b, "[number]", "[phone]")
        b[MAIN][0]["text"] += " hidden edit"
        r = self.check(a, b, [e, f, e, dict(e, id="unassigned"), dict(e, start=False)])
        for counter in ("partial_token_edits", "existing_mask_edits", "invalid_spans",
                        "invalid_edits", "unknown_edits", "replay_mismatches"):
            self.assertEqual(r[counter], 1)

    def test_keys_split_and_order(self):
        a = fake()
        add(a, "Header\nName: Acme", company="09345678", official="Acme")
        add(a, "Header\nName: Other", split="main only")
        add(a, "Header\nName: Acme", split="update", company="09345678", official="Acme")
        b = copy.deepcopy(a)
        b[MAIN].reverse()
        b[MAIN][0]["set"] = "update"
        b[NEAR].append({"kind": "synthetic", "ids": ["upd-0001"]})
        b[FIRMS][0]["records"] = {}
        b[KEYS][0]["all_linked"] = False
        r = self.check(a, b)
        for key in ("trusted_cross_update", "key_property_errors", "inverse_link_errors",
                    "order_errors", "split_errors", "near_copy_errors", "key_order_errors"):
            self.assertGreater(r["candidate_" + key], 0)
        self.assertEqual(r["order_changes"], 2)
        self.assertEqual(r["key_file_changes"], 3)

    def test_prior_masks_and_untouched_metadata(self):
        a = fake()
        a["masks"] = [{"find": "Hidden Test", "put": "{suppressed}", "why": "mock"}]
        add(a, "Header\nName: {suppressed}\nDescription: Hidden Test")
        add(a, "Header\nSupplier: Example")
        b = copy.deepcopy(a)
        b[MAIN][1]["tokens"] += 1
        r = self.check(a, b, [change(a, b, "{suppressed}", "[phone]")])
        self.assertEqual(r["candidate_previous_mask_target"], 1)
        self.assertEqual(r["existing_mask_edits"], 1)
        self.assertEqual(r["untouched_metadata_changes"], 1)

    def test_no_dynamic_output_and_no_input_mutation(self):
        a = fake()
        add(a, "Header\nName: SecretCanary", source="SecretCanary")
        before = copy.deepcopy(a)
        result = self.check(a)
        self.assertEqual(a, before)
        self.assertNotIn("SecretCanary", str(result))
        self.assertEqual(checker.verify({}, {"SecretCanary": 123}, []), {"verification_error": 1})

    def test_repeated_edited_phrase_in_another_record(self):
        a = fake()
        add(a, "Header\nSupplier: Eléa O’Neal")
        add(a, "Header\nDescription: paid by ELÉA O'NEAL.\nContact: Cam Test")
        b = copy.deepcopy(a)
        e = change(a, b, "Eléa O’Neal", "[supplier ABCD7888]")
        r = self.check(a, b, [e])
        self.assertEqual(r["residual_distinct_terms"], 1)
        self.assertEqual(r["residual_term_rows"], 1)
        self.assertEqual(r["candidate_personal_contact_fields"], 1)

    def test_partial_alias_and_numeric_fact_review(self):
        a = fake()
        add(a, "Header\nSupplier: Tera Example\nDescription: bought 147 units")
        b = copy.deepcopy(a)
        edits = [change(a, b, "Tera", "[supplier FGHA4466]"),
                 change(a, b, "147", "[personal contact]")]
        r = self.check(a, b, edits)
        self.assertEqual(r["partial_label_edits"], 1)
        self.assertEqual(r["name_boundary_review"], 1)
        self.assertEqual(r["numeric_fact_review"], 1)

    def test_reusing_another_firms_number_is_not_neutral(self):
        a = fake()
        add(a, "Header\nSupplier: Tera Example")
        add(a, "Header\nName: Another", company="08345678", official="Another")
        b = copy.deepcopy(a)
        e = change(a, b, "Tera Example", "[supplier 08345678]")
        self.assertEqual(self.check(a, b, [e])["official_number_codes"], 1)

    def test_unlabelled_continuation_edits(self):
        a = fake()
        add(a, "Header\nDescription: follow up\nCall 07700 900123\nTera Example")
        b = copy.deepcopy(a)
        edits = [change(a, b, "07700 900123", "[phone]"),
                 change(a, b, "Example", "[personal contact]")]
        r = self.check(a, b, edits)
        self.assertEqual(r["heading_or_label_edits"], 0)
        self.assertEqual(r["replay_mismatches"], 0)
        self.assertEqual(r["name_boundary_review"], 1)
        self.assertEqual(r["edited_rows"], 1)

    def test_heading_and_field_label_edits_still_flagged(self):
        a = fake()
        add(a, "Header\nSupplier: Test Services")
        b = copy.deepcopy(a)
        edits = [change(a, b, "Header", "[personal contact]"),
                 change(a, b, "Supplier", "[personal contact]")]
        r = self.check(a, b, edits)
        self.assertEqual(r["heading_or_label_edits"], 2)

    def test_all_2907_generated_in_memory(self):
        a = fake()
        for i in range(2907):
            split = "practice" if i < 1242 else ("main only" if i < 2717 else "update")
            add(a, f"Header\nSupplier: Sample Services {i}", split=split)
        r = self.check(a)
        for k in ("count_errors", "order_errors", "split_errors", "schema_errors", "duplicate_ids"):
            self.assertEqual(r["candidate_" + k], 0)
        self.assertEqual(r["original_rows_with_labels"], 2907)


if __name__ == "__main__":
    unittest.main()
