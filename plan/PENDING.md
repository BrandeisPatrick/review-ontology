# Decisions still open

**Planning only.** The first proposal is reflected in the [revised checkpoint 1 draft](../checkpoints/01-question-open.md). P2–P6 remain pending. The [goal](GOAL.md), [original plan](PLAN.md), [scoring rules](scoring.md) and [remaining checkpoint pages](../checkpoints/README.md) are unchanged. The owner alone can change the question, data, thresholds or budget. See [the hold and approval sequence](../HANDOFF.md#next-step). A decision about one item grants no other permission.

## P1 Search coverage

**Revision incorporated, execution on hold.** [CP1A](../checkpoints/01-question-open.md#cp1a) now requires reconciling the A9 shortfall (172 found, 150 collected) and producing a new forecast. Neither has been completed. [CP1B](../checkpoints/01-question-open.md#cp1b) needs separate approval after the inventory. No change to the four-part match rule.

Before locking, record the cutoff, eligible venue tracks, how to adjudicate missing abstracts and different versions, and how to interpret cost and consistency in borderline papers. In particular, decide whether token counts alone qualify. Keep material ambiguities open for review. Do not treat missing evidence as a negative finding.

For context, the [published Samsung comparison](https://aclanthology.org/2026.findings-emnlp.1319.pdf) reports token use and score variation but lacks the standalone keyword opponent. Those measures differ from dollar cost and same-answer consistency. A formal search remains due.

## P2 No-record trials

**Before approving [2](../checkpoints/02-questions-and-scoring.md#test).** The no-record instruction describes one more attempt, while the replacement rule requires two correct answers in three. Specify three no-record tries per answerable question. This makes the rule usable and agrees with the [cost calculation](../work/numbers/checkpoint_odds.py). It adds calls compared with a literal single attempt. Do not change the threshold or quietly exempt this check.

## P3 Detectable lead

**Before locking [5](../checkpoints/05-worth-its-price.md#pass-rule).** The owner must decide whether to add a stop and review before the main test if the smallest provable gap on all 200 exceeds 13 points for frameworks built three times. The [estimated odds](../work/numbers/checkpoint_odds.txt) give a 66% chance of recognizing a true 15-point advantage at a 13-point cutoff. Even a 10-point cutoff gives only 50% detection of a true 10-point gain.

This could avoid an inconclusive $125 comparison. It costs nothing to decide. A new stop requires the [owner's goal-change process](../AGENTS.md#rules-against-drift). The existing page already covers up to 10 and the warning through 13. It has no approved additional stop above that.

## P4 Key errors

**Before approving [6](../checkpoints/06-graphs-or-search.md#pass-rule).** Page 6 says to stop when more than 2% erroneous key answers come to light. [Goal stop rule 3](GOAL.md) already controls and allows **one whole-key repair**. Clarify page 6 by pausing on discovery, checking whether the repair has been used and applying the goal after that single repair. This avoids both a premature final stop and a second repair. Failed model answers are a separate retry rule.

## P5 Spending limits

**Before spending.** The [goal](GOAL.md) caps practice at $50 and main plus cross-checks at $200. The [plan](PLAN.md#6-stages-cost-and-time) allows practice savings to carry forward. Keep the goal's split unless the owner changes it. Resolve the conflict explicitly to avoid silently enlarging the main budget.

Price the conditional graph-off check, retries and any full rebuilds before the decision at 5. The [calculator](../work/numbers/cost.py) assumes an update costs 7% of a build. Page 4 charges a full build when updates fail. Two optional Wikontic builds cost about $56 and must fit inside the limits. Decide by money alone before seeing hidden scores, as required by [scoring](scoring.md#ranges). These adjustments could trigger existing cuts earlier.

The estimates have no separate allowance for paid search refreshes before 6 and 10 or for repeating the controls in 3 if the cut in 4 changes their settings. The $0 report stage cannot be taken as authority for unpriced calls. Clarify how these would be covered before committing funds.

## P6 Agent comparison

**Before results can affect selection.** Fix the 80 answerable question IDs and ten extra missing-fact questions privately before seeing the main outcomes. The [agent page](../checkpoints/09-ai-agent.md#next) currently puts writing the extras at the start of 9. Specify the widening calculation, comparison family and repetition reduction before the agent run. The [forecast](../work/numbers/power.py) uses a factor of 2.51 without fixing a scoring rule. This would limit selection bias and allow independent reproduction. Retain the proposed sample size, five-point minimum and $16 cap.

## Separate ontology study

The [optional comparison](PLAN.md#8-what-changed-from-the-first-plan-and-what-we-ranked-lower) is outside the ten checkpoints. Decide after 5. It would compare Wikontic's default ontology, no ontology and a custom one on 60 practice questions. The [cost estimate](../work/numbers/cost.txt) assumes two additional modes, two small builds per extra mode and three answers per question, about $47 before reserve. Only exploratory evidence is contemplated. No authorization, dedicated spending or time cap, final design, decision thresholds or output paths exist for this option.

## Missing specifications and materials

These are gaps for a future researcher to resolve before the affected work. The list creates no extra checkpoint.

| Where | Still missing or unverified |
|---|---|
| 1B | The [counter](scoring.md#settings-the-same-for-all) must cover every screening call. Its implementation, tested limits and the exact provider versions are outstanding. |
| 1A | Earlier screening history is missing. Record the inventory location and version rules. The [arXiv script](../work/search/frameworks/arxiv.py) caps each query and [OpenAlex](../work/search/frameworks/openalex.py) reads two pages. Reconcile all pages against dated totals before relying on either. |
| 2 | Authorized private card and full manifest check, human name review, UK company-record licence version and frozen checksums. The [curation script](../work/scripts/v2_data/curate_dataset.py) requires private `draft_records/masks.json`, absent from the [public input list](../work/DATA.md#behind-it-drafts-and-input-files). Verify its presence privately. |
| 2–3 | Questions, proofs, split IDs, alternate wordings, simulation seeds, scoring code and call counter. The 1% false-win check concerns one equal pair. The [plan's estimate across 20 comparisons](PLAN.md#3-the-test) is different. The 150-question stop floor leaves no permission to shrink the required 200. |
| 3 | The [forecast](../work/numbers/checkpoint_odds.py) treats each of the 60 questions as one trial. The [cost model](../work/numbers/cost.py) prices three answers per question before cuts. Reconcile the assumptions with [averaging over tries](scoring.md#right-answer) before interpreting the odds. |
| 3–5 | Opponent settings and tie handling, [meaning-search and reranking models](DESIGN.md#fixed-versions), reserve LightRAG version, adapters, synthetic texts, test questions and planted paths. Time to finish and actual model costs remain unknown. |
| 6–7 | Frozen settings and in-house method, per-framework graph-off definitions, winner and set tie handling, pairing, repetitions and interval method for the graph-off comparison. [Cost estimates](../work/numbers/checkpoint_odds.py) use three tries per condition. Page 7 describes one run per condition. |
| 8–9 | Exact second-provider model, compatibility, repeats, balanced email selection, agent model and move limits, how to count wasted moves and repeated paths. The [cost model](../work/numbers/cost.py) includes extra email controls beyond the plan's plain-search comparison. Budget assumptions alone do not define the experimental design. |
| All outputs and 10 | Private per-run directories, filenames for exports beyond the [declared schemas](DESIGN.md#files), final manuscript path, and access for authorized recomputation. [Current inventory](../work/DATA.md#does-not-exist-yet) records no experimental results. |

## Limits on interpretation

[First-year break-even](scoring.md#cost) assumes $5 saved per extra correct answer and 5, 10 or 20 extra engineer days at $800 per day. Report the range. If added query cost consumes all savings there is no finite payoff. Maintenance labour, harm from wrong answers and SQL setup effort are unpriced. Results concern one council's short records with trusted matches on linked questions. A no-big-gain verdict can still allow a five-to-nine-point benefit. SQL gets its own verdict and cannot turn a loss to search into a buying recommendation.
