"""Offline audit of the first 1B dispatch. No send, retry or ledger mutation.

A repository clone lacks the private receipts and must never try to trust
an empty replacement. The public fingerprint commits to the entire first
dispatch including the separately reconciled, truncated response.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import screen as s
from screen import require, digest, encode

FIRST_HASH = "21fa53b26a806f9c916caf6c48c017bbc4f32afd97f1a4d01d8f1f60062eb1e7"


def audit_first(ledger, ticket, packets, read_receipt):
    """Check exactly the initial 19 entries. Never treat this as launch approval."""
    require(digest(ledger) == FIRST_HASH, "First dispatch history differs")
    require(ticket["manifest"] == s.SOURCE_HASH and ticket["packets"] == digest(encode(packets)),
            "Input mismatch")
    require(ticket["runner_sha256"] == digest(Path(s.__file__).read_bytes()), "Runner mismatch")
    require(ticket["model"] == s.MODEL and ticket["nano_usd_cap"] == s.CAP, "Terms mismatch")
    rows = [json.loads(row) for row in ledger.splitlines()]
    require(len(rows) == 19, "Expected seven counts, two sends and one reconciliation")
    counted = {}
    spent = 0
    calls = [(k, "count") for k in s.IDS] + [(k, "send") for k in s.IDS[:2]]
    for i, (key, stage) in enumerate(calls):
        paid = stage == "send"
        packet = packets[key]
        request = dict(packet, max_tokens=512, output_config={"effort": "low"}) if paid else packet
        attempt = rows[2*i:] if i == len(calls)-1 else rows[2*i:2*i+2]
        truncated = paid and key == "hipporag2"
        history = ["reserve", "unresolved", "settled_truncation"] if truncated else ["reserve", "success"]
        require([r["event"] for r in attempt] == history, "Unsettled attempt")
        require(all((r["id"], r["stage"], r["model"], r["request_sha256"]) ==
                    (key, stage, s.MODEL, digest(encode(request))) for r in attempt),
                "Request mismatch")
        hold = attempt[0]["hold"]
        require(hold == (s.RESERVATION if paid else 0), "Reservation mismatch")
        last = attempt[-1]
        raw = read_receipt(key, stage)
        require(last["http"] == 200 and last["receipt_sha256"] == digest(raw), "Receipt mismatch")
        data = json.loads(raw)
        if truncated:
            require(data["model"] == s.MODEL and data["stop_reason"] == last["reason"] == "max_tokens",
                    "Truncation unverified")
            usage = s.checked_usage(data["usage"])
            require(usage[1] == 512, "Unexpected output length")
        else:
            usage = s.check_response(data, stage)
        a, b, cost = usage
        require(usage == (last["input_tokens"], last["output_tokens"], last["nano_usd"]),
                "Settlement mismatch")
        require(cost <= hold and spent + hold <= s.CAP, "Reservation exceeded")
        if paid:
            require(a == counted[key], "Count mismatch")
            require(data["usage"]["speed"] == "standard" and data["usage"]["inference_geo"] == "global",
                    "Unexpected rate")
        else:
            counted[key] = a
        spent += cost
    require(sum(counted.values()) == 4539 and spent == 551700, "First dispatch total mismatch")
    return spent


def audit_pause():
    ticket = json.loads(s.TICKET.read_bytes())
    require(ticket["status"] == "paused" and (s.PRIVATE / "paused").is_file()
            and not (s.PRIVATE / "open").exists(), "Expected a paused dispatch")
    require(ticket["ledger_identity"] == digest((s.PRIVATE / "identity").read_bytes()), "Run mismatch")
    expected = {k + ".count.json" for k in s.IDS} | {k + ".send.json" for k in s.IDS[:2]}
    actual = {p.name for suffix in ("*.count.json", "*.send.json") for p in s.PRIVATE.glob(suffix)}
    require(actual == expected, "Unexpected or missing receipt")
    spent = audit_first(s.LEDGER.read_bytes(), ticket, s.packets(),
                        lambda key, stage: (s.PRIVATE / f"{key}.{stage}.json").read_bytes())
    require((ticket["accepted_requests"], ticket["complete"], ticket["truncated"],
             ticket["unresolved_delivery"], ticket["settled_nano_usd"]) == (2, 1, 1, 0, spent),
            "Public status mismatch")
    print(f"First 1B dispatch verified. Seven counts, one complete, one truncated. USD {spent/1e9:.7f}.")


if __name__ == "__main__":
    try:
        audit_pause()
    except (s.Hold, OSError, ValueError, KeyError, TypeError):
        sys.exit("STOP. Missing or inconsistent private record or paused status. No network action.")
