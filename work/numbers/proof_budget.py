"""Checkpoint 2 planning arithmetic. Local, no records, no requests.

Examples display sensitivities, never a price promise, retry right or approval.
The public worksheet covers the first set of omission and no-record requests.
Helper budgets below use provider token counts including prompts, not records.
"""
from contextlib import redirect_stdout
from decimal import Decimal as D
from io import StringIO
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
with redirect_stdout(StringIO()):
    import checkpoint_odds as prior

CAP = D("50")
SCREEN = D("0.0020239")
RESERVE = D("1.15")
ALLOWANCE = D("1.10")   # Budget margin from the worksheet, no retry grant.
MIDDLE = D(str(prior.prac[1] - prior.scr[1])) + SCREEN
TRIAL = D("0.000572")   # Already includes the worksheet's 10% allowance.
BASE_CHECKS = 200 + 2 * 60 + 200  # Blind replies plus a separate all-item check.
MILLION = D(1_000_000)


def charge(inputs, outputs):
    """Global rates checked 2026-12-31. Each request priced separately."""
    if any(type(n) is not int or n < 0 for n in (inputs, outputs)):
        raise ValueError("Use nonnegative whole token counts")
    multiplier = 1 if inputs <= 100_000 else 5
    return (inputs * D(".10") + outputs * D(".50")) * multiplier / MILLION


def forecast(*, inputs, outputs, four=19, replacements=0, unreadable=0, repairs=0):
    """Example with one request per helper check. See plan/proof-checks.md.

    four counts four-row items among the 38 longer items.
    Stress each replacement at two helper checks and 15 conditions/tries in
    total. Each unreadable response needs up to three independent votes.
    Repairs here are additional helper checks, never replayed original sends.
    """
    if any(type(n) is not int or n < 0 for n in (four, replacements, unreadable, repairs)):
        raise ValueError("Use whole nonnegative counts")
    if four > 38:
        raise ValueError("There are only 38 longer items")
    slots = 3 * (81 * 2 + 38 * 3 + four + 220)
    checks = BASE_CHECKS + 2 * replacements + repairs
    extra = (checks * charge(inputs, outputs) * ALLOWANCE
             + (slots - 1545 + 15 * replacements + 3 * unreadable) * TRIAL)
    reserved = (MIDDLE + extra) * RESERVE
    return {"initial_slots": slots, "helper_checks": checks,
            "increment_over_middle": extra, "practice_with_reserve": reserved,
            "room_with_reserve": CAP - reserved}


def main():
    assert abs(D(str(prior.miss[1])) - 1545 * TRIAL) < D("1e-10")
    assert abs(MIDDLE - D("41.76823711052632")) < D("1e-10")
    assert charge(100_000, 0) == D(".01")
    assert charge(100_001, 0) == D(".0500005")
    assert forecast(inputs=0, outputs=0, four=0)["initial_slots"] == 1488
    assert forecast(inputs=0, outputs=0, four=38)["initial_slots"] == 1602
    assert forecast(inputs=0, outputs=0)["practice_with_reserve"] == MIDDLE * RESERVE
    def room(count):
        return forecast(inputs=16000, outputs=1024, four=38, replacements=20,
                        unreadable=50, repairs=count)["room_with_reserve"]

    assert room(51) >= 0 > room(52)
    high = D(str(prior.prac[2] - prior.scr[2])) + SCREEN
    print("US dollars, planning only. No messages sent.")
    print("High case without helpers or reserve, before and after late practice cut",
          high, high - D(str(prior.half[2])))
    print("16k / 1024, two calls per check, initial with reserve",
          forecast(inputs=16000, outputs=1024, repairs=520)["practice_with_reserve"])
    print("Before helper and correction costs, with reserve", MIDDLE * RESERVE)
    print("Unreserved additions fitting before the same reserve", CAP / RESERVE - MIDDLE)
    # Hypothetical use of a prior local token count as a provider token count.
    # Actual provider tokens and ability to fit one prompt have not been tested.
    print("If 620871 input tokens per request, 200 inputs only", 200 * charge(620_871, 0))
    for inputs, outputs in ((8000, 512), (16000, 1024), (32000, 2048)):
        for label, options in (
            ("initial", {}),
            ("stress", dict(four=38, replacements=20, unreadable=50)),
            ("stress plus 520 further checks",
             dict(four=38, replacements=20, unreadable=50, repairs=520)),
        ):
            row = forecast(inputs=inputs, outputs=outputs, **options)
            print(inputs, outputs, label, "practice including reserve",
                  f"{row['practice_with_reserve']:.4f}", "room", f"{row['room_with_reserve']:.4f}")


if __name__ == "__main__":
    main()
