# Checkpoints and experiments

**Roadmap approved for phases 1 and 2.** Original checkpoint 1 rules locked. [CP1A paused](01-question-open.md#result) on coverage and price. CP1B held. Pages 2–9 remain unrun and subject to their checks, locks and unresolved decisions. Phase 3 (#10) remains proposed. [Handoff](../HANDOFF.md#next-step) controls present authorization.

Phase 1 groups design (#1A and #1B), implementation (#2), evaluation (#3–4) and a practice measurement (#5). Phase 2 covers the hidden comparison (#6), diagnosis (#7), transfer (#8) and agent test (#9). The phase numbers leave the original study IDs unchanged. A pilot cannot establish a winner. Additional model comparisons and the ontology study need a separate decision.

## The order in one look

Choose a **question** for experiments, inputs, controls, outputs and dependencies. **Page** opens the prediction and test. **Rules** opens the exact pass, change and stop conditions. Each page holds its own status, result and decision.

| Question and experiment | After | Estimate | Source |
|---|---|---:|---|
| [1A. Count and price the search](EXPERIMENTS.md#search-coverage) | Goal confirmation, page approval, lock and permission to start 1A | $0 | [Page and rules](01-question-open.md#cp1a) |
| [1B. Is our question still open?](EXPERIMENTS.md#search-coverage) | 1A pass, approved cost and separate permission to start 1B | $18.22 estimate, on hold | [Page](01-question-open.md#cp1b) · [Rules](01-question-open.md#pass-rule) |
| [2. Do our questions need linked records, and is our scoring right?](EXPERIMENTS.md#questions-and-scoring) | 1B pass | $0.90 | [Page](02-questions-and-scoring.md) · [Rules](02-questions-and-scoring.md#pass-rule) |
| [3. Is there room for a graph to win?](EXPERIMENTS.md#room-to-improve) | 2 except owner audit | $4.30 | [Page](03-room-to-win.md) · [Rules](03-room-to-win.md#pass-rule) |
| [4. Does each framework work as it should?](EXPERIMENTS.md#framework-checks) | 3, owner audit due | $3.70 | [Page](04-frameworks-work.md) · [Rules](04-frameworks-work.md#pass-rule) |
| [5. Is the big test worth its price?](EXPERIMENTS.md#practice-forecast) | 4 | $33 | [Page](05-worth-its-price.md) · [Rules](05-worth-its-price.md#pass-rule) |
| [6. Do graphs beat plain search?](EXPERIMENTS.md#main-comparison) | 5 and search refresh | $125 | [Page](06-graphs-or-search.md) · [Rules](06-graphs-or-search.md#pass-rule) |
| [7. Why do graphs win or lose?](EXPERIMENTS.md#explaining-results) | 6 | $0 to $13 | [Page](07-why.md) · [Rules](07-why.md#pass-rule) |
| [8. Does it hold with a second AI maker and other data?](EXPERIMENTS.md#second-maker-and-emails) | 7, using 6 | $24 | [Page](08-second-maker.md) · [Rules](08-second-maker.md#pass-rule) |
| [9. Does an AI agent change the answer?](EXPERIMENTS.md#agent-comparison) | 8, using 6 | $14 | [Page](09-ai-agent.md) · [Rules](09-ai-agent.md#pass-rule) |
| [10. Does the report claim only what we showed?](EXPERIMENTS.md#report-check) | 9 and search refresh | $0 | [Page](10-claims.md) · [Rules](10-claims.md#pass-rule) |

Read in order. A dependency in this table never substitutes for the owner gate. Checkpoints 1–5 can change or halt the study. Checkpoints 6–9 produce results. Checkpoint 10 checks the report. The owner audit in 2 closes after 3. Define the graph-off comparison in 7 **before 6**. Repeat the search before both 6 and 10. The [design steps S1–S11](../plan/DESIGN.md#steps) are supporting tasks and do not add checkpoints.

## Money and time

The estimates above are rounded model-call costs. [The goal](../plan/GOAL.md) limits 1–5 together to **$50**, 6–8 together to **$200**, and the total to **$250**. The agent in 9 has a separate **$16** ceiling. The report in 10 budgets **$0** in calls. No rental or training. See the [current authorization](../HANDOFF.md#where-we-are) for the approved limits and active hold.

**CP1A cost $0. CP1B has no approved price.** The [December 30 forecast](../work/search/cp1a/README.md#cost-and-time) gives a middle estimate of $18.22 for screening alone and $59.99 for 1–5, or $68.99 including the 15% reserve. It supersedes the earlier estimates for this inventory. Coverage and price both prevent a pass.

**Historical assumptions.** The [old worksheet](../work/numbers/cost.py#L25) priced 2,500 papers at $0.59 (rounded to $0.60). For illustration, the same assumptions give $0.000236 per paper for both providers, or $5.90 for 25,000 papers. At 25,000 papers the earlier middle estimate for practice would rise to about $48 before reserve or $55 with it. These examples exclude additional screening retries and extra full-text processing.

In 1A, use the unique count, current provider prices and explicit input and output token assumptions for each model. Include any retry allowance and paid full-text review. Keep the [old forecast](../work/numbers/checkpoint_odds.txt) intact. In a separate forecast, replace its screening cost once and use unrounded figures. Show totals before and after the 15% reserve against the $50 practice cap. If only the reserved forecast exceeds $50, flag this at the CP1B cost decision. Show the [existing practice reduction](../plan/PLAN.md#6-stages-cost-and-time) separately. Do not assume a cut, spend over the cap or begin screening without approval.

The old estimates of $5.70 through 3, $42.40 through 5 and $191.30 through 8 (excluding 7) all use the old screening line. Reprice those totals before relying on them. Checkpoint 7 adds nothing without a win. The largest individual worksheet example is $13.13 in the middle case and $15.27 in the high case before reserve. The rounded $13 is no cap. Resolve the repetition count before relying on it. See [unresolved budgeting](../plan/PENDING.md#p5-spending-limits).

No checkpoint has a wall-clock deadline. The [eight-hour build limit and fallback](../plan/PLAN.md#2-the-five-frameworks-and-how-we-picked-them) apply to builds. Checkpoint 4 would measure speed before any completion estimate. The times below estimate owner effort.

## What we need from the owner

| When | Decision or check | Owner time |
|---|---|---|
| Before 1A | Reconfirm the goal, approve the revised page for locking, check [access requirements](../HANDOFF.md#access-and-data) and separately authorize only the $0 inventory | A few minutes |
| Before 1B | Review coverage and price from 1A. Confirm provider readiness and spending controls. Approve the amount and explicitly authorize screening | Unspecified |
| Before each page | Approve the specific page before it is locked and run. Decide any stop, change to the goal or replacement of a locked candidate outside the reserve rules | Unspecified |
| Before writing questions in 2 | Review 20 sample questions privately and strike unrealistic ones | About 10 minutes |
| After 3 passes | Check 20 risky answers from 2. Any error triggers a whole-key recheck | About 20 minutes |
| Before locking 5 | Decide the [proposed additional stop](../plan/PENDING.md#p3-detectable-lead) | Unspecified |
| After 5 and 6 | Receive short reports. No extra sign-off for the report itself. The next page still needs approval. Decide the [optional side study](../plan/PENDING.md#separate-ontology-study) after 5 | Unspecified |
| In 10 | Review and approve final text. Publication and external delivery require separate permission | Reading time |

## What earlier work this rests on

- Journals that approve a study before it is run ask for control checks set in advance, and for proof that scores are not stuck at the top or bottom ([PNAS Nexus rules](https://academic.oup.com/pnasnexus/pages/registered-reports-guidelines)). That is 2, 3 and 4.
- Medical pilot studies use stop, change and go rules instead of a plain yes or no ([Lewis and others, 2021](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7856754/)). That is 5.
- Public "linked" test questions can largely be solved by shortcuts ([MuSiQue, 2022](https://arxiv.org/abs/2108.00573)). That is 2.

We checked these pages for the point cited, and did not read them all in full.
