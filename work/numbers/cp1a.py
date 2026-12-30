"""CP1A forecast in USD. Python standard library only, no network or model calls.

Inputs are aggregate lengths from the dated inventory. The source worksheet
remains unchanged. Current list prices and assumptions are in the CP1A report.
Running this file prints unrounded figures, before and after the reserve.
"""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
with redirect_stdout(StringIO()):
    import checkpoint_odds as old

# One count per distinct screening unit, including unresolved candidates.
ALL = {'intro_bytes': [1260, 1631],
 'max_observed': 4007,
 'measured': 21339766,
 'median_title': 24,
 'missing': 1507,
 'missing_title': 2,
 'n': 53436,
 'p50': 384,
 'p90': 505,
 'unknown_title': 33184,
 'with_text': 51929}
# Sensitivity only. The full inventory remains the basis for the decision.
SUBSET = {'intro_bytes': [1260, 1631],
 'max_observed': 2912,
 'measured': 17407200,
 'median_title': 24,
 'missing': 374,
 'missing_title': 0,
 'n': 42482,
 'p50': 386,
 'p90': 505,
 'unknown_title': 10392,
 'with_text': 42108}
ORIGINAL_SOURCES = {'intro_bytes': [1260, 1631],
 'max_observed': 2912,
 'measured': 19630064,
 'median_title': 24,
 'missing': 1487,
 'missing_title': 0,
 'n': 49614,
 'p50': 381,
 'p90': 502,
 'unknown_title': 32697,
 'with_text': 48127}
RESERVE = 1.15
PRACTICE_LIMIT = 50
DEEPSEEK = (0.15, 0.60)
HAIKU = (0.10, 0.50)
RATIO = 1.3
RETRIES = 1.10


def price(data, missing_body, *, overhead=250, output=100, peak=False, batch=False):
    """Estimate tokens separately. Rate multipliers apply only to the stated provider."""
    n = data["n"]
    assert data["max_observed"] + overhead < 100_000 / RATIO
    assert data["with_text"] + data["missing"] == n
    base_in = data["measured"] + data["unknown_title"] + data["missing"] * missing_body + n * overhead
    base_out = n * output
    hi, ho = base_in * RATIO, base_out * RATIO
    haiku = (hi * HAIKU[0] + ho * HAIKU[1]) * (0.5 if batch else 1) / 1_000_000
    flash = (base_in * DEEPSEEK[0] + base_out * DEEPSEEK[1]) * (2 if peak else 1) / 1_000_000
    return dict(haiku_input=hi, haiku_output=ho, flash_input=base_in, flash_output=base_out,
                haiku=haiku * RETRIES, flash=flash * RETRIES, retries=(haiku + flash) * (RETRIES - 1),
                paid_reading=0, screen=(haiku + flash) * RETRIES, peak=peak, batch=batch)


def pair(x):
    return [x, x * RESERVE]


def table(calls):
    """Keep the old build, practice, main, and cross-check lines at unrounded precision."""
    results = {}
    for k, name in enumerate(["low", "middle", "high"]):
        assert abs(old.scr[k] - 0.59) < 1e-10
        rest = old.prac[k] - old.scr[k]
        p = rest + calls["screen"]
        main = old.g("2 ")[k]
        check = old.g("3 ")[k] + (old.g("3 Second")[k] if calls["peak"] else 0)
        # Cost illustration only. The original CP7 worksheet assumes three tries per condition.
        cp7_example = 2 * 200 * 3 * old.c("haiku", old.ASK["Wikontic"][k])
        assert cp7_example == max(2 * 200 * 3 * old.c("haiku", old.ASK[x][k]) for x in old.FW + ["Ours"])
        assert abs(p - (old.prac[k] + calls["screen"] - old.scr[k])) < 1e-10
        results[name] = {
            "cp1_to_3": pair(calls["screen"] + old.miss[k] + old.opp[k]),
            "cp2_to_5_without_screen": pair(rest),
            "room_before_reserve": PRACTICE_LIMIT - rest,
            "cp1_to_5": pair(p),
            "practice_saving": old.half[k],
            "after_practice_cut": pair(p - old.half[k]),
            "cp6": pair(main), "cp8": pair(check), "cp6_plus_8": pair(main + check),
            "cp1_to_8_excluding_7": pair(p + main + check),
            "cp7_illustration_wikontic_200": pair(cp7_example),
            "cp1_to_8_with_illustration": pair(p + main + check + cp7_example),
            "main_one_fewer_graph_build_saving": old.b("GraphRAG", "medium", "haiku", k)
                + 600 * old.c("haiku", old.ASK["GraphRAG"][k]),
            "main_no_email_saving": old.g("3 Made-up")[k],
        }
    return results


def calculate():
    base = price(ALL, ALL["p50"])
    scenarios = {
        "standard": base,
        "without_recovered_links_sensitivity_only": price(ORIGINAL_SOURCES, ORIGINAL_SOURCES["p50"]),
        "p90_missing_bodies": price(ALL, ALL["p90"]),
        "long_intro": price(ALL, 2000),
        "more_output": price(ALL, ALL["p50"], output=200),
        "peak": price(ALL, ALL["p50"], peak=True),
        "haiku_screen_batch_only": price(ALL, ALL["p50"], batch=True),
        "without_provisional_sensitivity_only": price(SUBSET, SUBSET["p50"]),
    }
    other = old.prac[1] - old.scr[1]
    return {
        "assumptions": ALL, "subset": SUBSET, "original_sources": ORIGINAL_SOURCES,
        "hours_if_all_read_at_30_and_60_min": [ALL["n"] / 2, ALL["n"]],
        "old_screen_unit": old.scr[1] / 2500,
        "old_screen_assumptions_recounted": pair(other + ALL["n"] * old.scr[1] / 2500),
        "screen_room_middle_before_reserve": PRACTICE_LIMIT - other,
        "screen_room_middle_with_reserve": PRACTICE_LIMIT / RESERVE - other,
        "screen_room_after_practice_cut_with_reserve": PRACTICE_LIMIT / RESERVE - other + old.half[1],
        "scenarios": {k: dict(calls=v, projections=table(v)) for k, v in scenarios.items()},
    }


if __name__ == "__main__":
    print(json.dumps(calculate(), indent=2))
