#!/usr/bin/env python3
"""Cost calculator for the ontology test (plan stage, 2026-12-27). Makes no network or model calls.

Run:   python3 cost_model.py                 all tables
       python3 cost_model.py --arms 6 --tracks 2 --questions 100 --repeats 3 --model sonnet-5.6
Change an assumption: edit PRICES, SIZE or STAGES below. Every number has its source beside it.
All money is US dollars. "MTok" = one million tokens.

HOW ONE QUESTION IS PRICED
An agent answers in several steps. Each step sends the whole conversation again, so input tokens grow fast:
  step k input = fixed prompt (instructions + tools + ontology text) + question + everything from steps 1..k-1
Text seen before is read from the cache (cheap); new text is written to the cache; the answer text is output.
"hit" = share of the reusable text that really comes from the cache. The rest is billed as a cache write.
"warm" = share of questions that find the fixed prompt already in the cache (same arm asked in a row).
"""
import argparse

# ---------------------------------------------------------------- prices, opened 2026-12-27
# input, cache write, cache read, output ($/MTok); batch = price factor for batch jobs; talk = output tokens relative
# to a frontier model. talk=2 for small/open models is an ASSUMPTION; OntologyBench table 11 measured 4.3-5.7k output
# tokens per question for DeepSeek-V4.1-Flash against 1.2-1.5k for Claude Opus 5.5 (a factor of about 3.5).
ANT = "https://platform.claude.com/docs/en/about-claude/pricing"
OAI = "https://developers.openai.com/api/docs/pricing"
DS = "https://api-docs.deepseek.com/quick_start/pricing"
PRICES = {
    "opus-5.6":       dict(i=4.00, w=5.00, r=0.20, o=20.0, batch=0.5, talk=1, src=ANT),
    "sonnet-5.6":     dict(i=2.00, w=2.50, r=0.10, o=10.0, batch=0.5, talk=1, src=ANT),
    "haiku-5.5":      dict(i=0.10, w=0.125, r=0.01, o=0.50, batch=0.5, talk=2, src=ANT + " (x5 for prompts over 100k tokens)"),
    "gpt-6.2-sol":    dict(i=2.00, w=2.50, r=0.10, o=10.0, batch=0.5, talk=1, src=OAI),
    "gpt-6.1-terra":  dict(i=1.00, w=1.25, r=0.05, o=5.00, batch=0.5, talk=1, src=OAI),
    "gpt-6-luna":     dict(i=0.10, w=0.125, r=0.01, o=0.50, batch=0.5, talk=2, src=OAI),
    # DeepSeek: no separate write price, so write = uncached input; no batch price on its page
    "deepseek-flash off-peak": dict(i=0.15, w=0.15, r=0.003, o=0.60, batch=1.0, talk=2, src=DS),
    "deepseek-flash peak":     dict(i=0.30, w=0.30, r=0.006, o=1.20, batch=1.0, talk=2, src=DS),
}

# ---------------------------------------------------------------- token sizes: ALL ARE ASSUMPTIONS, checked below
# steps            5 / 7 / 10 as asked in the plan. Published: 11-15 turns for a graph-walking agent, under 3 for a
#                  schema-in-prompt SQL agent (arXiv 2608.15834, sect. 6.3); 5-6 turns ClawEval, 9-13 tau2 (2604.22750, table 11)
# prefix           instructions + tools + ontology text. 17k in 2608.15834 for a full schema in the prompt
# result           tokens returned by one tool call (capped query result)
# out_step         tokens written per step, thinking included. OntologyBench table 11: 1.2-1.5k per QUESTION for
#                  Claude Opus 5.5 and GPT-6.1-sol (low case here = 1.25k); 1.0-2.0k in 2608.15834
# hit              94-96% recorded for short agent runs (2604.22750, app. G)
# build_in/out     making or fitting one ontology to one data track. Output: OntologyBench table 23, 45k for Claude Opus 5.5.
#                  Input: not published; about 1.3M worked back from its figure 3 (about $6.2 a unit, READ OFF THE CHART,
#                  at $4 input / $20 output with no cache discount)
# builds           independent builds per ontology and track (building varies between runs)
# chunks           text pieces read per track to fill the graph from messy documents; 0 = tables only
SIZE = {
    "low":    dict(steps=5,  prefix=4_000,  question=300, result=600,   out_step=250, hit=0.95, warm=0.95,
                   build_in=700_000,   build_out=35_000, build_hit=0.90, builds=1,
                   chunks=0,    chunk_in=2_000, chunk_out=600,   judge=0.0, spare=1.15),
    "middle": dict(steps=7,  prefix=12_000, question=300, result=1_200, out_step=450, hit=0.90, warm=0.90,
                   build_in=1_300_000, build_out=45_000, build_hit=0.85, builds=2,
                   chunks=300,  chunk_in=2_000, chunk_out=800,   judge=0.2, spare=1.25),
    "high":   dict(steps=10, prefix=30_000, question=300, result=2_500, out_step=600, hit=0.75, warm=0.80,
                   build_in=2_600_000, build_out=90_000, build_hit=0.75, builds=3,
                   chunks=1000, chunk_in=2_500, chunk_out=1_000, judge=0.5, spare=1.40),
}
JUDGE_IN, JUDGE_OUT = 1_500, 300      # a model checks answers that a script cannot grade ("judge" = that share)

STAGES = {  # arms include the two baselines (no ontology; small home-made one)
    # stage 1 builds each ontology once and reads at most 100 text pieces
    "1 cheap first stage": {k: dict(arms=4, tracks=1, questions=40, repeats=2, builds=1, max_chunks=100) for k in SIZE},
    "2 full run": {"low": dict(arms=6, tracks=2, questions=100, repeats=3),
                   "middle": dict(arms=6, tracks=3, questions=100, repeats=3),
                   "high": dict(arms=6, tracks=3, questions=100, repeats=3)},
    "3 repeat of main result, second model": {
        "low": dict(arms=6, tracks=1, questions=100, repeats=1),
        "middle": dict(arms=6, tracks=2, questions=100, repeats=2),
        "high": dict(arms=6, tracks=3, questions=100, repeats=3)},
}

# ---------------------------------------------------------------- rented graphics card
GPU_HOUR = 2.69     # RTX Pro 6000, 96 GB, https://www.runpod.io/pricing
# output tokens/s for many questions at once, and hours lost to set-up. ASSUMPTION. Best published for Qwen4-35B-A3B on
# this card: 1,757 tok/s at 32 parallel chats (SGLang cookbook, vendor-side, best case); we plan with far less.
# "read" = new input tokens/s. ASSUMPTION, to be measured in the first rented hour.
GPU = {"low": dict(tps=900, read=20_000, setup=1.5), "middle": dict(tps=500, read=10_000, setup=3),
       "high": dict(tps=250, read=5_000, setup=5)}


def question_tokens(s, talk=1):
    """Tokens for one question: (new text written, text re-read, output)."""
    out = s["out_step"] * talk
    grow = s["result"] + out
    total_in = sum(s["prefix"] + s["question"] + k * grow for k in range(s["steps"]))
    new = (1 - s["warm"]) * s["prefix"] + s["question"] + (s["steps"] - 1) * grow
    read = (total_in - new) * s["hit"]
    return total_in - read, read, s["steps"] * out


def dollars(p, write, read, out, batch=False):
    return (write * p["w"] + read * p["r"] + out * p["o"]) / 1e6 * (p["batch"] if batch else 1)


def run_cost(p, s, arms, tracks, questions, repeats, builds=None, max_chunks=10**9, build=True, batch_questions=False):
    runs = arms * tracks * questions * repeats
    ask = runs * dollars(p, *question_tokens(s, p["talk"]), batch=batch_questions)
    judge = runs * s["judge"] * (JUDGE_IN * p["i"] + JUDGE_OUT * p["o"]) / 1e6 * p["batch"]
    make = fill = 0.0
    if build:
        n = (arms - 1) * tracks * (builds or s["builds"])          # the "no ontology" arm needs no build
        read = s["build_in"] * s["build_hit"]
        make = n * dollars(p, s["build_in"] - read, read, s["build_out"] * p["talk"])
        # filling the graph from text: one-shot calls sent as a batch, ontology text cached at 60% (30-98% published)
        c_read = 0.6 * s["prefix"]
        fill = n * min(s["chunks"], max_chunks) * dollars(p, s["prefix"] - c_read + s["chunk_in"], c_read, s["chunk_out"] * p["talk"], True)
    total = (ask + judge + make + fill) * s["spare"]
    return dict(runs=runs, ask=ask, judge=judge, make=make, fill=fill, total=total, per_q=ask / runs)


def table(title, models, stage, build):
    print(f"\n{title}")
    print(f"{'model':26}" + "".join(f"{k:>12}" for k in SIZE) + "    middle case split: asking / judging / building / filling")
    for m in models:
        c = {k: run_cost(PRICES[m], SIZE[k], **STAGES[stage][k], build=build) for k in SIZE}
        x = c["middle"]
        print(f"{m:26}" + "".join(f"{'$%.2f' % c[k]['total']:>12}" for k in SIZE)
              + f"    ${x['ask']:.2f} / ${x['judge']:.2f} / ${x['make']:.2f} / ${x['fill']:.2f}")


def lean():
    """A small-budget package: a cheap model does all repeats, a stronger one confirms once, a second maker repeats."""
    parts = [("stage 1, Sonnet 5.6", "sonnet-5.6", dict(arms=4, tracks=1, questions=40, repeats=2, builds=1, max_chunks=100)),
             ("stage 1, Haiku 5.5", "haiku-5.5", dict(arms=4, tracks=1, questions=40, repeats=2, builds=1, max_chunks=100)),
             ("full 6x2x100x3, Haiku 5.5 asks", "haiku-5.5", dict(arms=6, tracks=2, questions=100, repeats=3, build=False)),
             ("Sonnet 5.6 builds once and asks once", "sonnet-5.6", dict(arms=6, tracks=2, questions=100, repeats=1, builds=1)),
             ("DeepSeek builds once and asks twice", "deepseek-flash peak", dict(arms=6, tracks=2, questions=100, repeats=2, builds=1))]
    print("\nLEAN PACKAGE (6 arms, 2 tracks, 100 questions)")
    tot = dict.fromkeys(SIZE, 0.0)
    for name, m, kw in parts:
        c = {k: run_cost(PRICES[m], SIZE[k], **kw)["total"] for k in SIZE}
        tot = {k: tot[k] + c[k] for k in SIZE}
        print(f"  {name:40}" + "".join(f"{'$%.2f' % c[k]:>11}" for k in SIZE))
    print(f"  {'sum':40}" + "".join(f"{'$%.2f' % tot[k]:>11}" for k in SIZE))


def gpu_table():
    st = STAGES["3 repeat of main result, second model"]
    print("\nSTAGE 3 ON A RENTED CARD (open model, RTX Pro 6000 at $%.2f/hour; graphs reused from stage 2)" % GPU_HOUR)
    for k in SIZE:
        d, g = st[k], GPU[k]
        runs = d["arms"] * d["tracks"] * d["questions"] * d["repeats"]
        new, _, out = (runs * t for t in question_tokens(SIZE[k], 2))
        hours = (out / g["tps"] + new / g["read"]) / 3600 * SIZE[k]["spare"] + g["setup"]
        print(f"  {k:7} {runs:5} question runs, {out/1e6:5.1f} MTok output -> {hours:5.1f} h -> ${hours*GPU_HOUR:6.2f}")


def checks():
    print("\nCHECK AGAINST PUBLISHED AGENT RUNS (one question)")
    for k, s in SIZE.items():
        w, r, o = question_tokens(s)
        print(f"  {k:7} input {(w+r)/1e3:6.0f}k (from cache {r/(w+r):.0%}), output {o/1e3:4.1f}k -> "
              + ", ".join(f"{m} ${dollars(PRICES[m], w, r, o):.3f}" for m in ("opus-5.6", "sonnet-5.6", "haiku-5.5")))
    print("  published, 2604.22750 tables 11/20: 88-209k tokens and $0.06-0.12 a task for Sonnet 5 (tau2, ClawEval)")
    w, r, o = question_tokens(SIZE["low"])
    assert abs(w + r - (5 * 4300 + 10 * 850)) < 1e-6 and o == 1250   # hand-worked: 30,000 in, 1,250 out


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    for f in ("arms", "tracks", "questions", "repeats"):
        a.add_argument("--" + f, type=int)
    a.add_argument("--model", choices=list(PRICES), default="sonnet-5.6")
    a = a.parse_args()
    if a.arms:
        for k, s in SIZE.items():
            c = run_cost(PRICES[a.model], s, a.arms, a.tracks or 2, a.questions or 100, a.repeats or 3)
            print(f"{a.model} {k:7} {c['runs']} runs  total ${c['total']:.2f}  (${c['per_q']:.4f} per question)")
        raise SystemExit
    claude = ["opus-5.6", "sonnet-5.6", "haiku-5.5"]
    second = ["gpt-6.2-sol", "gpt-6.1-terra", "gpt-6-luna", "deepseek-flash off-peak", "deepseek-flash peak"]
    checks()
    for name, d in STAGES.items():
        print(f"\n{name}: " + "; ".join(f"{k} {'x'.join(str(d[k][v]) for v in ('arms', 'tracks', 'questions', 'repeats'))}" for k in SIZE) + "  (arms x tracks x questions x repeats)")
    table("STAGE 1, CHEAP FIRST STAGE", claude, "1 cheap first stage", True)
    table("STAGE 2, FULL RUN", claude, "2 full run", True)
    table("STAGE 3, SECOND MODEL ASKS ONLY (graphs reused from stage 2)", second, "3 repeat of main result, second model", False)
    table("STAGE 3, SECOND MODEL ALSO BUILDS AND FILLS THE GRAPHS", second, "3 repeat of main result, second model", True)
    gpu_table()
    p, s = PRICES["sonnet-5.6"], SIZE["middle"]
    f = STAGES["2 full run"]["middle"]
    full, half = (run_cost(p, s, **f, batch_questions=b)["total"] for b in (False, True))
    print(f"\nSonnet full run, middle: ${full:.0f}; if every agent step were sent as a batch round: ${half:.0f} (slower)")
    lean()
