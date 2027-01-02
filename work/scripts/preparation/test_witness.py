"""Invented structural examples only. No record text or study items."""
import unittest

if __package__:
    from .positions import QUOTAS
    from .witness import verify
else:
    from positions import QUOTAS
    from witness import verify


class Example:
    def __init__(self):
        self.rows, self.keys, self.parsed = [], [], []
        self.near, self.edited = set(), set()

    def add(self, firm="a", source="ownership", split="practice", **changes):
        i = len(self.rows)
        rid = f"row{i}"
        self.rows.append(dict(id=rid, source=source, set=split))
        self.keys.append(dict(id=rid, company_numbers=[firm], suppliers_named=1,
                              all_linked=True, linked_by_same_name=[], doubtful=[]))
        fields = dict(party=f"example {firm}", start="", prose=False, quantity=False,
                      year=None, pence=None, formed="")
        if source in ("contracts_finder", "find_a_tender", "contracts_register"):
            fields["start"] = f"title {i}"
        if source in ("contracts_finder", "find_a_tender"):
            fields.update(prose=True, quantity=True)
        if source == "company_register":
            fields["formed"] = "2000-02-29"
        if source == "payments":
            fields.update(year=2000, pence=100)
        self.parsed.append({**fields, **changes})
        return i

    def slot(self, side, kind, firm):
        indices = []
        if kind in ("prose", "two", "longer"):
            indices.append(self.add(firm, "contracts_finder"))
        if kind in ("field", "two", "longer", "collection"):
            indices.append(self.add(firm, "payments"))
        if kind in ("longer", "collection"):
            indices.append(self.add(firm, "payments", year=2001))
        if kind == "missing":
            indices.append(self.add(firm))
        return side, kind, tuple(reversed(indices))

    def count(self, *items, mode="visible", minimum=0):
        return verify(self.rows, self.keys, self.parsed, self.near, self.edited,
                      mode, iter(items), minimum)


class TestWitness(unittest.TestCase):
    def invalid(self, example, *items, **kwargs):
        with self.assertRaisesRegex(ValueError, "^invalid preparation witness$") as raised:
            example.count(*items, **kwargs)
        self.assertIsNone(raised.exception.__context__)

    def test_all_slots_and_each_upper_bound(self):
        ex = Example()
        full = [ex.slot(side, kind, f"f{len(ex.rows)}")
                for (side, kind), limit in QUOTAS.items() for _ in range(limit)]
        self.assertEqual(ex.count(*full, mode="numeric", minimum=50), 260)
        for side, kind in QUOTAS:
            extra = ex.slot(side, kind, f"f{len(ex.rows)}")
            self.invalid(ex, *full, extra)

    def test_firm_floor_counts_distinct_hidden_links_only(self):
        ex = Example()
        links = [ex.slot("hidden", "two", f"f{i}") for i in range(49)]
        extra = [ex.slot("practice", "two", "p"), ex.slot("hidden", "field", "h"),
                 ("hidden", "two", (ex.add("f0", "company_register"),
                                    ex.add("f0", "contracts_register")))]
        self.invalid(ex, *links, *extra, minimum=50)
        self.assertEqual(ex.count(*links, *extra), 52)
        last = ex.slot("hidden", "longer", "last")
        self.assertEqual(ex.count(last, *links, *extra, minimum=50), 53)

    def test_row_side_and_firm_limits(self):
        ex = Example()
        a = ex.add()
        b = ex.add()
        c = ex.add(split="main only")
        self.assertEqual(ex.count(("hidden", "missing", (a,)),
                                  ("hidden", "missing", (b,))), 2)
        self.invalid(ex, ("practice", "missing", (c,)))
        for left, right in (("practice", "practice"), ("practice", "hidden"),
                            ("hidden", "practice")):
            self.invalid(ex, (left, "missing", (a,)), (right, "missing", (b,)))
        self.invalid(ex, *(("hidden", "missing", (i,)) for i in (a, b, c)))
        self.invalid(ex, ("hidden", "missing", (a,)), ("hidden", "missing", (a,)))
        pay = ex.add(source="payments")
        self.invalid(ex, ("hidden", "collection", (pay, pay)))

    def test_name_and_firm_scope(self):
        ex = Example()
        i = ex.add(source="contracts_register")
        j = ex.add(source="payments", party="alternate")
        pair = ("hidden", "two", (j, i))
        self.assertEqual(ex.count(pair, mode="reference"), 1)
        for mode in ("visible", "numeric"):
            self.invalid(ex, pair, mode=mode)
            self.assertEqual(ex.count(("hidden", "missing", (i,)),
                                      ("hidden", "field", (j,)), mode=mode), 2)
        ex.keys[j]["company_numbers"] = ["other"]
        self.invalid(ex, pair, mode="reference")

    def test_global_ambiguity_even_on_excluded_rows(self):
        for conflict in (dict(company_numbers=[]), dict(company_numbers=["b"]),
                         dict(company_numbers=["a", "b"]), dict(suppliers_named=2),
                         dict(doubtful=["a"]), dict(all_linked=False),
                         dict(company_numbers=["b"], linked_by_same_name=["b"])):
            ex = Example()
            first = ex.slot("practice", "field", "a")
            i = ex.add(split="main only")
            ex.keys[i].update(conflict)
            ex.edited.add(ex.rows[i]["id"])
            self.invalid(ex, first, mode="reference")
        ex = Example()
        first = ex.slot("practice", "field", "a")
        i = ex.add()
        ex.keys[i]["linked_by_same_name"] = ["a"]
        self.assertEqual(ex.count(first), 1)
        self.invalid(ex, ("hidden", "missing", (i,)))

    def test_candidate_exclusions(self):
        for attr in ("near", "edited"):
            ex = Example()
            item = ex.slot("hidden", "longer", "a")
            getattr(ex, attr).add(ex.rows[1]["id"])
            self.invalid(ex, item)
        ex = Example()
        self.invalid(ex, ("hidden", "missing", (ex.add(party=""),)))

    def test_notice_and_anchor_requirements(self):
        ex = Example()
        i = ex.add(source="find_a_tender", quantity=False)
        entry = ("practice", "prose", (i,))
        self.assertEqual(ex.count(entry), 1)
        self.invalid(ex, entry, mode="numeric")
        ex.parsed[i]["prose"] = False
        self.invalid(ex, entry, mode="reference")
        j = ex.add(source="payments")
        link = ("practice", "two", (i, j))
        self.assertEqual(ex.count(link, mode="numeric"), 1)
        ex.add("b", "contracts_register", "main only", start=ex.parsed[i]["start"])
        self.invalid(ex, link)
        ex.parsed[i]["start"] = ""
        self.invalid(ex, link)

    def test_period_and_register_collisions_include_multiple_firms(self):
        for source, fields in (("payments", dict(year=None)), ("payments", dict(pence=None)),
                               ("company_register", dict(formed=""))):
            ex = Example()
            i = ex.add(source=source)
            j = ex.add("b", source, "main only", party="", **fields)
            ex.keys[j].update(company_numbers=["b", "a"], suppliers_named=2)
            ex.near.add(ex.rows[j]["id"])
            self.invalid(ex, ("practice", "field", (i,)))
            if source == "payments":
                ex.parsed[j]["year"] = 2001
                self.assertEqual(ex.count(("practice", "field", (i,))), 1)

    def test_dated_targets(self):
        for source, fields in (("payments", dict(year=None)), ("payments", dict(pence=None)),
                               ("payments", dict(year=True)), ("payments", dict(pence=False)),
                               ("company_register", dict(formed="")),
                               ("company_register", dict(formed="1900-02-29")),
                               ("company_register", dict(formed="20000229"))):
            ex = Example()
            i = ex.add(source=source, **fields)
            self.invalid(ex, ("hidden", "field", (i,)))
        ex = Example()
        i = ex.add(source="company_register")
        j = ex.add(source="payments", pence=0)
        k = ex.add(source="contracts_register")
        self.assertEqual(ex.count(("practice", "longer", (j, k, i))), 1)
        self.invalid(ex, ("practice", "collection", (i, j)))
        self.invalid(ex, ("practice", "two", (i, j)))
        self.invalid(ex, ("practice", "prose", (k,)))

    def test_exact_signed_sum(self):
        n = 10 ** 20
        for x, y, good in ((1, 99, False), (0, 7, False), (-19, 19, False),
                           (-2, 102, True), (99 * n, n + 1, True),
                           (-99 * n, -n, False), (n - 1, 99 * n, False)):
            ex = Example()
            a = ex.add(source="payments", pence=x)
            b = ex.add(source="payments", pence=y, year=2001)
            c = ex.add(source="contracts_register")
            for item in (("hidden", "collection", (b, a)), ("practice", "longer", (a, c, b))):
                if good:
                    self.assertEqual(ex.count(item), 1)
                else:
                    self.invalid(ex, item)

    def test_malformed_inputs_fail_without_details(self):
        ex = Example()
        ex.add()
        self.assertEqual(ex.count(), 0)
        self.invalid(ex, mode="other")
        self.invalid(ex, minimum=False)
        self.invalid(ex, minimum=1)
        for indices in ((-1,), (False,), (1,), (0.0,), (), (0, 1), [0]):
            self.invalid(ex, ("hidden", "missing", indices))
        self.invalid(ex, ("hidden", "unknown", (0,)))
        self.invalid(ex, ("unknown", "missing", (0,)))
        ex.parsed[0]["extra"] = "invalid"
        self.invalid(ex)
        del ex.parsed[0]["extra"]
        ex.add()
        ex.keys[1]["id"] = ex.rows[1]["id"] = ex.rows[0]["id"]
        self.invalid(ex)
        ex.keys[1]["id"] = ex.rows[1]["id"] = "row1"
        ex.keys[0]["id"] = "wrong"
        self.invalid(ex)
        ex.keys.clear()
        self.invalid(ex)


if __name__ == "__main__":
    unittest.main()
