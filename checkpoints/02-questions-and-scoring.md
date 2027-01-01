# 2. Do our questions need linked records, and is our scoring right?

**Design locked · January 1, 2027. Checkpoint open.** Phase 1 is approved. The read-only [S2 record inspection](02-record-inspection.md#result) verified the files. The owner replaced the manual privacy checklist with [local verification](02-local-privacy.md). The later 20-answer owner audit remains open. The owner approved the three-attempt no-record check. Both [scoring interpretations](../plan/PENDING.md#checkpoint-2-evidence-and-repeatability) were approved on January 1. The lead applied the [standing Phase 1 authorization](README.md#what-we-need-from-the-owner) after independent review. The design lock leaves execution gates in place. An [offline software draft](../work/scripts/scoring/README.md) has unit checks on invented inputs. The [S2 private checksum freeze](02-local-privacy.md#decision) is complete. The 30 independent scorer cases have been checked. No study questions, calibration or benchmark model check yet. [Timing and owner checks](README.md#what-we-need-from-the-owner) and the [current handoff](../HANDOFF.md#next-step) govern execution. The [December 28 proposal](https://github.com/BrandeisPatrick/review-ontology/blob/1d51bb70262281b23afdc89caf57bee74203b1b1/checkpoints/02-questions-and-scoring.md) remains available for comparison.

## Question

Do our questions need linked records, and is our scoring right?

## Prediction

At least 9 in 10 linked questions cannot be answered once a needed record is missing. Describe the first round on all 119 linked cases. Report the model omission results and the independent single- and multi-record proof findings separately, including overlaps and unresolved cases. Do not treat a missing check as success. The prediction supplies no additional pass rule.

## Test

**Readiness first.** Verify the [curated sources](../work/DATA.md#start-here-the-curated-data-set) and masking inputs against the full private manifest. Compare counts, record IDs and key links, the 1,242 practice rows inside 2,717 main records, 190 update rows and separation of their suppliers. Exclude sister-firm data. Check contact details, flag doubtful identities and near copies and complete [the approved local scan, masking and independent verification](02-local-privacy.md) before freezing by checksum. No raw record or key in Git. Any unresolved issue affecting privacy, eligibility, permissions or integrity blocks use of affected data. A correct digest alone cannot clear privacy.

**Question writing.** Follow the [prospective proof procedure](../plan/proof-checks.md#fixed-request-and-replacement-procedure) without changing the approved mix. The owner must first review 20 private business examples. The independent writer needs the frozen records and the owner's exclusions. Use the [approved question mix and proofs](../plan/PLAN.md#3-the-test). Fix all 60 practice and 200 hidden questions, answers and proofs before any AI answers one. Verify practice answers against both record sizes. Keep question supplier sets disjoint and cap each supplier at two hidden questions. Before allocating the set, verify that the distinct firms can support all question categories and both constraints. Maintain proofs and a replacement history privately. Each replacement must match its original category, pass the same checks and preserve the fixed sample. Never replace based on later benchmark scores.

A separate agent runs the private question checks. Whoever tunes the systems or designs our own framework sees only the counts, never the hidden questions.

**(a) Really linked?** A program checks that no single record holds both the thing asked about and the answer. Then an AI gets each of the 119 linked questions (24 practice and 95 hidden) with one needed record missing, each in turn, three fresh tries per omission. Check for duplicate records and other combinations that prove the answer after each removal across both record sizes for practice and main for hidden items. Count a failed question only once even when more than one omission fails.

**(b) Known by heart?** Under the [approved clarification](../plan/PENDING.md#p2-no-record-trials), run one additional condition with no records. For each of the 220 answerable questions (50 practice and 170 hidden), use three fresh tries, for 660 planned calls in this condition. The 40 deliberately unanswerable items are excluded from this check. Three trials implement the existing two-of-three rule and match the [cost worksheet](../work/numbers/checkpoint_odds.py).

**(c) Right key?** A helper without access to the key answers all 200 hidden questions from the sources. Resolve discrepancies at the source. Record original errors before correcting them. The owner checks 20 of the riskiest name matches after #3 passes. This second audit is separate from reviewing the 20 examples. It remains open until complete.

**(d) Right scoring?** Use the [independent case and calibration procedure](../plan/scorer-check.md). Test the [scorer](../plan/scoring.md) on 30 independently specified hand-made cases. For money and percentage agreement, each of the three response pairs must be within 1% in both directions. Accuracy remains relative to the true value. Use synthetic paired results on 200 questions per draw at the [middle noise assumptions](../work/numbers/power.py), one pair at a time. Keep the original decision rule. Before simulation record the generator, seeds, grouping, three-build variation and uncertainty calculation. Run the actual grouped resampling and build-variance calculation from the scorer. Use 100 groups of two, a within-group correlation of 0.25 in the base paired difference, and three graph builds with independent two-point signed shifts. Compare one fixed control with one graph. A normal approximation is insufficient for this check. Do not choose a seed or change a threshold in response to a result.

**Timing and money.** Checks of files and local code cost $0 in model use. Before paid checks verify the gateway, budget and permissions. Use Claude Haiku 5.5, low effort, no saved answers for repeats, separate calls and metering of every attempt. With 3.5 records per longer question the initial omissions and no-record checks total (16 × 2 + 8 × 3.5 + 65 × 2 + 30 × 3.5 + 220) × 3 = 1,545 calls. The middle estimate is $0.88374, including the worksheet retry allowance. Price replacements, separate helpers and any repairs before use. No deadline. The owner estimates are 10 minutes for sample review and 20 for the later answers. No measured runtime yet.

## Pass rule

**(a) and (b)** Replace a question if any omission or the no-record condition yields at least two correct answers in three tries. A single-record shortcut also invalidates a linked question. If another combination of multiple records still proves the answer after a removal, require a replacement in the same split and category. Report those cases separately. Record all first-round failures before replacement and count each replacement once across reasons. More than a quarter of 119 means at least 30 distinct original linked questions with a single-record shortcut or at least two correct replies in a given omission condition. Neither a multi-record alternative alone nor a no-record failure alone contributes to that trigger. The nine-in-ten prediction is separate from this rule. Incomplete checks are unresolved, never evidence of a valid question.

**(c)** At most 2% of the key is wrong (four of 200). Resolve all known errors even when within tolerance. Apply the [single whole-key repair and minimum coverage rules](../plan/GOAL.md).

**(d)** All 30 cases are right. In 1,000 draws per scenario, at most 10 false better verdicts for a prespecified equal pair, and at least 950 correct better verdicts for a 20-point lead. These are per-pair checks. No family-wide rate is inferred.

| Outcome | What it means |
|---|---|
| Go on | All pre-practice checks pass. The 20-answer audit remains pending until after #3. Do not close #2 without it |
| Change | More than a quarter of the linked questions fail (a): rewrite the recipe, not only the question. One wrong answer among the owner's 20: recheck the whole key |
| Stop | Key over 2% wrong after one repair (stop rule 3), or fewer than 150 provable questions or 50 suppliers (stop rule 4) |

## Why now, and what it exposes

- **Why now:** Every later number rests on these questions and this program.
- **Weak spot it exposes.** Independent uniform guesses among three options give about a 26% probability of at least two successes in three tries. Ask for a difference or a total that needs every contribution. An illustrative independent 10% chance of error on each of 20 checks gives about an 88% probability of finding at least one. The risk-selected audit need not have independent errors or that detection rate.

<!-- LOCK LINE: once the owner approves this page, nothing from "Question" down to this line may change. -->

## Result

**January 1, 2027 · part (d) only.** The two independent synthetic keys agreed on all 30 cases before scoring. The single formal pass at 3d9313a returned 30 correct output vectors with no difference or error. This is separate from the development tests. See the [bound procedure](../plan/scorer-check.md) and [local recovery](../work/DATA.md#checkpoint-2d-local-audit). Calibration, result review and all outstanding source and trial checks remain open.

## Decision

Empty. Later: go on, change or stop, with the date, the reason and who decided.

## Next

Verify the [S2 local seal](02-local-privacy.md#decision) and assess proof and supplier capacity privately before any question allocation. The owner indicated no sample exclusions and asked for realistic conversations. The local seal alone grants no permission to write questions, run a system or transfer data. Start only the [synthetic scoring checks](../plan/scorer-check.md) after their separate preflight. Keep real inputs, private questions and paid validation on hold. The [conversation proposal](../plan/conversations.md) is separate from this test. Checkpoint 3 depends on the pre-practice checks. No hidden run follows directly from this page.
