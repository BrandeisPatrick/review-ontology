"""Synthetic checks. Inject only the isolated process callable into run and stress."""

INTRO = "flux dune arc mist echo shard rune orbit"
TITLE = "Vexule & Vortex"
PARTY = "The Jexel & Kryth Ltd"
TERM = "Flint Vellum"
GROUPS = [["flint", "vellum", "flint vellum", "blur shard"], ["vellum"]]


def fixture(more="", intro=INTRO, title=TITLE, date="2024-02-29",
            party=PARTY, source="contracts_finder", firm=1, flags=0, small=True):
    text = ("Title: " + title + "\nPublished: " + date + "\nDescription: " + intro +
            "\n" + more + "\nAwarded to: " + party + ", rune. Award flux")
    return record(source, text, firm, flags, small)


def record(source, text, firm, flags, small):
    return {"source": source, "text": text, "firm": firm, "flags": flags, "practice": small}


def job(op="continuation", cue=0, loc=TITLE, ref=0):
    return {"op": op, "cue": cue, "loc": loc, "refs": [ref]}


def trial(process, row, answer, claim=None, extra=(), groups=GROUPS):
    payload = {"rows": [row] + list(extra), "groups": groups, "claims": [claim or job()]}
    results = process(payload)
    assert type(results) is list and len(results) == 1
    pair = results[0]
    assert type(pair) is dict and pair.keys() == {"main", "practice"}
    for size in ("main", "practice"):
        value = pair[size]
        if size == "practice" and not row["practice"]:
            assert value is None
        elif answer is None:
            assert type(value) is dict and value.keys() == {"status", "answer"}
            assert value["status"] in {"role", "format", "locator", "term", "collision", "scope"}
            assert value["answer"] is None
        else:
            assert value == {"status": "ok", "answer": answer}


def check_fields(process):
    for source in ("contracts_finder", "find_a_tender"):
        for date in ("29/2/2024", "29/02/2024", "2024-02-29", "1/1/0001"):
            trial(process, fixture(TERM, date=date, source=source), TERM)
    for date in ("2023-02-29", "0/2/2020", "2024-2-29", "29/2/24", "0000-01-01",
                 "29/002/2024", "31/04/2024", "２９/２/２０２４", ""):
        trial(process, fixture(TERM, date=date), None)
    for title in ("", "[mask]", "unknown", "?", "www.", "Contact", "Vexule @",
                  "ID: 0000", "Vexule Ref 0000", "Vexule\x00"):
        trial(process, fixture(TERM, title=title), None, job(loc=title))
    for party in ("", "123", "The", "[mask]", "n/a", "Unknown", ", Kryth", ". Award"):
        trial(process, fixture(TERM, party=party), None)
    for flags in (1, 2, 3, 4, 5, 6, 7):
        trial(process, fixture(TERM, flags=flags, firm=None if flags & 4 else 1), None)
    for repeat in ("Title: Vexule", "Description: Rune", "Published: 2024-02-28",
                   "Awarded to: Kryth", "Published:"):
        trial(process, fixture(TERM + "\n" + repeat), None)
    for label in ("Title", "Published", "Description", "Awarded to"):
        row = fixture(TERM)
        row["text"] = row["text"].replace(label + ":", " " + label + ":")
        trial(process, row, None)
    row = fixture(TERM)
    header, award = row["text"].split("Awarded to:")
    row["text"] = "Awarded to:" + award + "\n" + header
    trial(process, row, None)
    trial(process, fixture(TERM, intro=""), None)
    for placeholder in ("[mask]", "unknown", "not applicable", "N/A", "-"):
        trial(process, fixture(INTRO + " " + TERM, intro=placeholder), None)
    trial(process, fixture(TERM, intro="flux dune arc mist echo"), None)
    trial(process, fixture(TERM, intro="flux dune arc mist echo spark"), TERM)
    trial(process, fixture(TERM, small=False), TERM)
    trial(process, fixture(TERM, source="contracts_register"), None)
    trial(process, fixture(TERM), None, job(loc="vexule and vortex"))
    trial(process, fixture(TERM), None, job(loc="Vexule"))
    trial(process, fixture(TERM), None, job(cue=True))
    trial(process, fixture(TERM), None, job(cue=-1))
    trial(process, fixture(TERM), None, job(cue=2))


def check_cross_scope(process):
    row = fixture(TERM)
    for source, label in (("company_register", "Name"), ("payments", "Supplier"),
                          ("contracts_register", "Supplier"), ("payment_reports", "Company"),
                          ("slavery_register", "Organisation"), ("ownership", "Firm"),
                          ("find_a_tender", "Awarded to"), ("contracts_finder", "Awarded to")):
        text = label + ": JEXEL_and-KRYTH Limited"
        if label == "Awarded to":
            text = "Awarded to: Sippel\n" + text + ". Award extra, tail"
        competitor = record(source, text, 2, 1, True)
        trial(process, row, None, extra=[competitor])
        trial(process, row, None, extra=[dict(competitor, firm=None, flags=4)])
        trial(process, row, TERM, extra=[dict(competitor, firm=1)])
        trial(process, row, TERM, extra=[dict(competitor, text=label + ": Other")])
        competitor["practice"] = False
        result = process({"rows": [row, competitor], "claims": [job()], "groups": GROUPS})
        assert result == [{"main": {"status": "collision", "answer": None},
                           "practice": {"status": "ok", "answer": TERM}}]
    extra = fixture(title="vexule AND_vortex", date="29/2/2024", flags=1,
                    source="find_a_tender", party="Nom", firm=2)
    trial(process, row, None, extra=[extra])
    extra["text"] = "Title: Nom\nPublished: 1/1/2000\n" + extra["text"]
    trial(process, row, None, extra=[extra])
    extra["practice"] = False
    res = process({"rows": [extra, row], "claims": [job(ref=1)], "groups": GROUPS})
    assert res == [{"main": {"status": "collision", "answer": None},
                    "practice": {"status": "ok", "answer": TERM}}]
    trial(process, row, TERM, extra=[fixture(date="1/1/2000")])
    trial(process, row, TERM, extra=[fixture(title="The " + TITLE)])
    trial(process, fixture(TERM, title="Móth"), None, job(loc="Móth"),
          [fixture(title="MO\u0301TH", flags=1)])
    trial(process, fixture(TERM, party="The Jexel & Kryth Ltd. Award foo"), None,
          extra=[record("ownership", "Firm: Jexel and Kryth Limited", 2, 1, True)])
    trial(process, row, TERM, extra=[record("ownership", "Firm: Jexel and Kryth", 2, 0, True)])


def check_prose(process):
    for lead in ("", "\n\n  ", "More details: ", "Notice note: ", "More details: quill\n",
                 "Lot X-y.4_: ignored. ", "Lot Z: ignored\n", "Lot 13: ignored.\n",
                 "Criteria: off\nNotice note: ", "Contract signed\nLot Z: ignored. "):
        trial(process, fixture(lead + TERM), TERM)
    for lead in ("Estimated value: ", "Lot Z.2 award criteria: ", "Contract signed ",
                 "Contact: ", "Other label: ", "Lot X Y: ", "Lot X: "):
        trial(process, fixture(lead + TERM), None)
        if lead != "Lot X: ":
            trial(process, fixture(lead + "off\n" + TERM), None)
            trial(process, fixture(lead + "off\nNotice note: " + TERM), TERM)
    trial(process, fixture("Lot x: " + TERM + ". unrelated"), None)
    for prefix in ("Lot X: [mask]. ", "Lot Y: contact. ", "Lot Z: @. "):
        trial(process, fixture(prefix + TERM), None)
        trial(process, fixture(prefix + "Frox Hub"), None, job("named", "Hub"))
        trial(process, fixture(prefix + "Brolt Vek (BV)"), None, job("expansion", "BV"))
        trial(process, fixture(prefix + INTRO + "\n" + TERM, intro="dune"), None)
        trial(process, fixture(prefix + "blur shard\n" + TERM), None)
        trial(process, fixture(prefix + "hub\nFrox Hub"), None, job("named", "Hub"))
        trial(process, fixture(prefix + "rune\n" + TERM), TERM)
    trial(process, fixture("Flint\nVellum"), None)
    trial(process, fixture("Flint-Vellum"), None)
    trial(process, fixture("Flint  Vellum"), None)
    trial(process, fixture("Flint\tVellum"), None)
    trial(process, fixture("éFlint VellumX"), None)
    trial(process, fixture("Bri\u0301m  FLiNT VeLlum, zür"), "FLiNT VeLlum")
    trial(process, fixture("Flint-Vellum\n" + TERM), None)
    trial(process, fixture("flare", intro=INTRO + " " + TERM), None)
    trial(process, fixture(TERM, intro=INTRO + " BLUR-SHARD"), None)
    trial(process, fixture(TERM + "\nblur shard"), None)
    trial(process, fixture(TERM + "\n" + TERM), None)
    trial(process, fixture(TERM + "\nOther: FLINT_vellum"), None)
    trial(process, fixture(TERM + "\nOther: blur shard"), TERM)
    trial(process, fixture(TERM + "\nOther: flare\nFlint Vellum"), None)
    trial(process, fixture(TERM + "\nLot X: flint-vellum. sigil"), None)
    trial(process, fixture(TERM + "\nEstimated value: Flint. vellum"), None)
    trial(process, fixture(TERM, title="flint_vellum"), None, job(loc="flint_vellum"))
    trial(process, fixture(TERM), "Vellum", job(cue=1))
    trial(process, fixture(TERM), TERM, groups=[["flint vellum", "flint vellum"]])
    trial(process, fixture("a b c"), None, groups=[["a b", "b c"]])
    trial(process, fixture("a a a"), None, groups=[["a a"]])
    trial(process, fixture("a b c d"), "a b c d", groups=[["b c", "d", "a", "a b c d"]])
    trial(process, fixture("fizz & flare"), None, groups=[["fizz and flare"]])
    trial(process, fixture("s" * 120), "s" * 120, groups=[["s" * 120]])
    trial(process, fixture("s" * 121), None, groups=[["s" * 121]])
    for unsafe in (" [X]", " @", " https://", " contact ", " tel ", " 00000000000",
                   " www.", " call us"):
        trial(process, fixture(TERM + unsafe), None)
    row = fixture()
    row["text"] += "\nNotice note: " + TERM
    trial(process, row, None)


def check_expansion(process):
    for phrase, cue in (("Brolt Vek", "BV"), ("Brolt and Vek", "BV"),
                        ("Brolt & Vek", "BV"), ("BRO and VEK", "BV"),
                        ("Brolt of Vek in the Zyl", "BVZ"), ("TU on Vek", "TV"),
                        ("Brolt and Vek to Zyl for Frox Xom", "BVZFX"),
                        ("Brolt Vek Zyl Frox Xom Ule Yit", "BVZFXUY")):
        for before in ("", "The ", "the ", "rune ", "(("):
            trial(process, fixture(before + phrase + " (" + cue + ")"), phrase,
                  job("expansion", cue))
    cue = job("expansion", "BV")
    trial(process, fixture(intro=INTRO + " Brolt Vek (BV)"), "Brolt Vek", cue)
    for phrase in ("Brolt  Vek", "Brolt\tVek", "Brolt Vek ", "Brolt Vek and",
                   "Brolt vex Vek", "Brolt vEK", "Brolt V", "Brolt v", "Frox Brolt Vek",
                   "U-Brolt Vek", "U/Brolt Vek", "U’Brolt Vek", "2Brolt Vek",
                   "x_Brolt Vek", "Z Brolt Vek", "BrOlt Vek", "Brolt Vek."):
        trial(process, fixture(phrase + " (BV)"), None, cue)
    for invalid in ("Brolt Vek(BV)", "Brolt Vek (bv)", "Brolt Vek (B V)",
                    "Brolt\nVek (BV)", "Brolt Vek (BV)\nOther: (BV)",
                    "Brolt Vek (BV) [X]", "Brolt Vek (BV)\nOther: Brolt_vek"):
        trial(process, fixture(invalid), None, cue)
    trial(process, fixture("The Vek (TV)"), None, job("expansion", "TV"))
    trial(process, fixture("Brolt and Vek to Zyl for Frox of Xom (BVZFX)"),
          None, job("expansion", "BVZFX"))
    trial(process, fixture("Brolt & Vek (BV)\nOther: brolt and Vek"), None, cue)
    trial(process, fixture("Brolt Vek (BV)"), None, job("expansion", "bv"))
    trial(process, fixture("Brolt Vek (BV)"), None, job("expansion", "B"))
    for honor in ("Mr", "Mrs", "Ms", "Miss", "Dr", "Prof", "Sir", "Lady"):
        initials = honor[0] + "V"
        trial(process, fixture(honor + " Vek (" + initials + ")"),
              None, job("expansion", initials))


def check_named(process):
    target = job("named", "Hub")
    for lead in ("The ", "the ", "", "we saw ", "glow, "):
        trial(process, fixture(lead + "Frox Hub."), "Frox Hub", target)
    trial(process, fixture("The Frox ULK Tiv Xom Vek Yit Hub"), "Frox ULK Tiv Xom Vek Yit Hub", target)
    trial(process, fixture(intro=INTRO + " Frox Hub"), "Frox Hub", target)
    trial(process, fixture("Frox Hub\nOther: hub"), "Frox Hub", target)
    for invalid in ("Hub", "Frox Hub And", "Frox hub", "Frox HUB", "Frox Hub 3",
                    "Frox Hub-Yit", "Frox Hub -Yit", "Frox Hub of", "Frox Hub &",
                    "Frox Hub for", "Frox Hub Tiv", "Frox Hub\nmore hub", "Frox Hub [X]",
                    "Frox Hub\nOther: FROX_hub", "Z-Frox Hub", "d/Frox Hub",
                    "x_Frox Hub", "9Frox Hub", "of Frox Hub", "and Frox Hub", "& Frox Hub",
                    "Frox  Hub", "Frox Xom Vek Yit Ule Ter Zol Hub", "Y Frox Hub"):
        trial(process, fixture(invalid), None, target)
    starts = ("Mr Mrs Ms Miss Dr Prof Sir Lady A An Our We This That These Those Its Their "
              "To Of For On In As With At And From By Is Under Provision Procurement Supply "
              "Contract Delivery New Proposed")
    for first in starts.split():
        trial(process, fixture(first + " Frox Hub"), None, target)
    for suffix in ("Academy Act Agency Agreement Alliance Authority Board Building Centre College "
                   "Council Court Department Framework Fund Hospital Hub Library Network Park "
                   "Programme Project Regulations Road Scheme School Service Services Station "
                   "Strategy Street System Trust University Works").split():
        phrase = "Frox " + suffix
        trial(process, fixture(phrase), phrase, job("named", suffix))
    for cue in ("hub", "HUB", "Site", "Hubs", "", 0, True):
        trial(process, fixture("Frox Hub"), None, job("named", cue))


def check_input(process):
    row = fixture(TERM)
    payload = {"rows": [row], "claims": [job()], "groups": GROUPS}
    assert process({"rows": [], "claims": [], "groups": []}) == []
    for bad in (None, {}, dict(payload, labels=[]), dict(payload, claims=[dict(job(), answer="")]),
                dict(payload, claims=[dict(job(), refs=[])]), dict(payload, claims=[job(ref=True)]),
                dict(payload, claims=[job(ref=-1)]), dict(payload, claims=[job(ref=1)]),
                dict(payload, groups=[["UPPER"]]), dict(payload, groups=[["two  spaces"]]),
                dict(payload, rows=[dict(row, firm=0)]), dict(payload, rows=[dict(row, firm=True)]),
                dict(payload, rows=[dict(row, flags=4)]), dict(payload, rows=[dict(row, firm=None)]),
                dict(payload, rows=[dict(row, practice=1)]), dict(payload, rows=[dict(row, flags=True)]),
                dict(payload, rows=[dict(row, source="other")]), dict(payload, rows=[row] * 2718),
                dict(payload, claims=[job()] * 10001)):
        try:
            process(bad)
        except ValueError:
            continue
        raise AssertionError
    combined = fixture("Frox Hub. Brolt Vek (BV). " + TERM)
    claims = [job("named", "Hub"), job("continuation", 1), job("expansion", "BV"),
              job(loc="Wrong"), job(), job("named", "Act")]
    result = process({"rows": [combined], "groups": GROUPS, "claims": claims})
    assert [x["main"]["answer"] for x in result] == [
        "Frox Hub", "Vellum", "Brolt Vek", None, TERM, None]
    assert all(p["main"] == p["practice"] for p in result)
    assert payload == {"rows": [fixture(TERM)], "claims": [job()], "groups": GROUPS}


def run(process):
    for suite in (check_input, check_fields, check_cross_scope, check_prose, check_expansion, check_named):
        suite(process)


def stress(process):
    rows, groups, claims, expected = [], [], [], []
    for i in range(2500):
        letters = "".join(chr(97 + (i // step) % 26) for step in (676, 26, 1))
        alpha, beta = "vurn" + letters, "tiv" + letters
        groups.extend([[alpha, alpha + " glim", "glim"], [beta, beta + " flint", "flint"]])
        title = "Zorple " + letters
        more = alpha + " glim. " + beta + " flint. Frox Hub. Brolt Vek (BV)."
        rows.append(fixture(more, title=title))
        claims.extend([job("continuation", i * 2, title, i), job("named", "Hub", title, i),
                       job("expansion", "BV", title, i), job("continuation", i * 2 + 1, title, i)])
        expected.extend([alpha + " glim", "Frox Hub", "Brolt Vek", beta + " flint"])
    for i in range(217):
        rows.append(record("ownership", "Firm: Nom", 1, 1, True))
    result = process({"rows": rows, "groups": groups, "claims": claims})
    assert len(result) == 10000
    for pair, value in zip(result, expected):
        ok = {"status": "ok", "answer": value}
        assert pair == {"main": ok, "practice": ok}
