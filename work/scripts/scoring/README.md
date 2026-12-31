# Offline scoring draft

**Engineering only, December 31, 2026.** These functions use caller-provided, typed values and opaque metadata. They do not read records, create questions, call providers, run a framework, freeze data or issue study approvals. The [handoff](../../../HANDOFF.md#next-step), [goal](../../../plan/GOAL.md), [scoring sheet](../../../plan/scoring.md) and [checkpoint 2](../../../checkpoints/02-questions-and-scoring.md) control later use. No formal 30-case audit or 1,000-draw calibration has run. Software fixtures are excluded from both.

## Record omissions and no-record attempts

[conditions.py](conditions.py) checks one full first-round allocation of 60 practice and 200 hidden item IDs against the fixed six-category mix. For the separate private validator only, archive the output of `roster_id` before submitting anything. Supply that stored value as `expected_roster` to `audit`. The digest covers IDs, categories, splits and omission targets, independent of row order. It cannot replace immutable, versioned proofs and the private question, key and receipt manifests.

There are 81 two-record items and 38 requiring three or four records. At three attempts per omission, 828–942 slots are required. The 220 answerable items add 660 no-record slots. The initial total is 1,488–1,602. At the [middle worksheet rate](../../numbers/checkpoint_odds.py) the range due to record count alone is $0.851136–$0.916344. The midpoint estimate remains $0.883740. These estimates exclude separate verification and replacements. The limits and preflight gates are unchanged.

Each completed slot requires its own fresh attempt and distinct receipt. Identical reply text can be legitimate. The validator must verify actual freshness, non-reuse across rounds and the complete paid-attempt ledger independently. Failed or ungraded slots stay unresolved. Two correct replies trigger replacement only within one condition. A known failure survives missing attempts. The recipe trigger counts each linked item once, including confirmed single-record shortcuts, and excludes no-record-only failures. At 30 distinct failures the trigger is true. If fewer are known and part (a) is incomplete, the trigger is unresolved. Missing (b) attempts do not change a complete (a) result.

Use only the aggregate `counts()` in reviewed summaries. Never serialize the full object or publish item, record or receipt identifiers. Separately prove eligibility, supplier separation, absence of alternate evidence, and first-round outcomes before any replacement.

## Typed answers

[answers.py](answers.py) expects normalized `Value` objects. The key supplies accepted variants ahead of time. Decimal strings and finite decimals avoid floating-point errors at the inclusive money, percentage and day boundaries. A percentage uses 1% of the reference value. Date and month are distinct types. Company labels ignore punctuation and the specified common words. Lists use one-to-one matching and report the share found even when extra entries make the answer wrong. Pair components retain their order.

`summarize` requires all slots from the declared build plan. It computes accuracy, separate right and wrong supplied-value and abstention rates, list recall when defined, the share adjudicated and the three fixed consistency measures. The rates of correct answers and abstentions overlap when missing information is identified correctly. The four component rates do not overlap. Three builds use the three rotated sets and all pair comparisons. One or two graph builds have no consistency result. A control has one triple.

Treat unreadable inputs as pending. Two independent blinded votes decide correctness, with a third only on disagreement. A vote alone cannot reconstruct a value or establish equal wording. Unavailable value-based measures remain undefined for the entire item rather than silently averaging a smaller subset. Verify actual blinding in the separate private workflow. No helper is called here.

**Open before formal use.** Confirm normalization of punctuation, units, absent answers that also contain a claim, duplicate list entries and ambiguous aliases. Relative percentage tolerance can give different answers when comparing two responses in reverse order. The software raises `NeedsReview` in that case. A rule ambiguity must be settled prospectively. It is not a parsing dispute. The parser for each system's raw output, identity mapping, evidence support and operational integration still need independent checks.

## Reproduce the software checks

From the project root, run `python3 -I -B work/scripts/scoring/test_answers.py` and `python3 -I -B work/scripts/scoring/test_conditions.py`. These use the Python standard library, invented ordinals, no benchmark questions and no private files. Keep unreviewed defaults out of the study.
