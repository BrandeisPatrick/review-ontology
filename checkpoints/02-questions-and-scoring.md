# 2. Do our questions need linked records, and is our scoring right?

**Design locked · January 1, 2027. Checkpoint open.** Phase 1 is approved. The read-only [S2 record inspection](02-record-inspection.md#result) verified the files. The owner replaced the manual privacy checklist with [local verification](02-local-privacy.md). The later 20-answer owner audit remains open. The owner approved the three-attempt no-record check. Both [scoring interpretations](../plan/PENDING.md#checkpoint-2-evidence-and-repeatability) were approved on January 1. The lead applied the [standing Phase 1 authorization](README.md#what-we-need-from-the-owner) after independent review. The design lock leaves execution gates in place. An [offline software draft](../work/scripts/scoring/README.md) has unit checks on invented inputs. The [S2 private checksum freeze](02-local-privacy.md#decision) is complete. [Part (d)](#result) met its synthetic thresholds. The unchanged scoring sheet is frozen. Parts (a)–(c) remain open. Private drafts only. No roster or framework trials yet. [Timing and owner checks](README.md#what-we-need-from-the-owner) and the [current handoff](../HANDOFF.md#next-step) govern execution. The [December 28 proposal](https://github.com/BrandeisPatrick/review-ontology/blob/1d51bb70262281b23afdc89caf57bee74203b1b1/checkpoints/02-questions-and-scoring.md) remains available for comparison.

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

**January 1, 2027 UTC · part (d) only.** Two independent keys agreed on all 30 synthetic cases before scoring. The checker worked from unlabeled inputs. Both supplied separate coverage checks. All 30 output vectors matched on the sole attempt, with zero differences or errors. Case scoring took 0.0072 seconds. Development tests did not count. The [protocol](../plan/scorer-check.md) was fixed at f1fbc36 before implementation 3d9313a.

The paired simulations ran once for 54.718 seconds. Each row covers 1,000 draws of 200 positions in 100 groups of two, three graph builds and 10,000 paired group resamples per draw. All attempts were retained. The [archive check](../work/DATA.md#checkpoint-2d-local-audit) verified the 2,000 receipts. An independent calculation recovered every verdict and both uncertainty summaries from the recorded fractions. Total external cost **$0**.

| Expected lead | Better | Worse | No big gain | Cannot tell | Win rate | Simulation SE in points | 95% Wilson interval for win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Zero | 5 | 1 | 886 | 108 | 0.50% | 0.223 | 0.214% to 1.165% |
| 20 points | 998 | 0 | 0 | 2 | 99.80% | 0.141 | 99.274% to 99.945% |

At equality the five false wins meet the maximum of ten. The one loss is reported separately. The 998 correct wins at a 20-point advantage meet the minimum of 950. The first interval extends above 1%. Passing the count rule does not establish an underlying false-win probability below 1%.

This checks one artificial comparison at the specified noise level. Smaller leads, unequal supplier groups, the 95 linked items and simultaneous comparisons may behave differently. Real answer extraction, framework integration, accuracy, costs and purchase advice remain untested.

## Decision

**Part (d) met. Checkpoint 2 remains open.** On January 1 the lead froze the [unchanged scoring sheet](../plan/scoring.md) under the approved goal after independent business and engineering reviews and a separate goal check. The reviewers of the result saw the method and aggregate evidence. Individual cases and answers stay private. The two approved interpretations and all pass rules stand. No extra trial, spending or authority follows.

## Starting points in the masked records

**January 2, 2027, 04:15 UTC · $0 engineering result.** The one [precommitted diagnostic](../plan/visible-evidence.md) at dfbe3b4 took 1.234 seconds. Both restricted readers agreed on all 2,717 records. The solver bound and a separate witness check agreed for every screen. No allocation or question was retained.

| Screen | Maximum out of 260 | Unfilled | Maximum linked firms in isolation | Practice pools | Full pools |
|---|---:|---:|---:|---|---|
| Reference only | 217 | 43 | 82 | 229, 30, 45, 36, 125, 244 | 364, 71, 82, 63, 217, 401 |
| Visible names | 212 | 48 | 72 | 229, 30, 41, 29, 125, 244 | 364, 71, 72, 51, 217, 401 |
| Visible names plus numeric prose | 191 | 69 | 72 | 229, 2, 41, 29, 125, 244 | 364, 8, 72, 51, 217, 401 |

Pools count distinct suppliers before combining the six requirements in order of field, notice, two rows, longer link, collection, missing-fact starting point. The main pool includes practice. All three joint results require 50 distinct hidden linked suppliers. The separate maxima for linked firms omit other uses.

Of the 2,717 rows, 1,994 met the basic conditions and 723 did not. Overlapping flags covered 636 without one clear supplier, 28 name-only links, 24 doubtful cases, 96 near copies, nine edited rows, 357 unparsed parties and 287 ambiguous parties. Across the inventory 604 starts had repeated titles. Among the usable records the check found 361 formation dates, 652 payment targets, 130 distinct starting records, 82 notice passages and eight passages meeting the numeric pattern.

These recipes need a separate starting record for each of 119 links and 40 notice questions. At least 29 are missing even before checking the other conditions. The two visible screens also have only 72 eligible linked firms. Every longer candidate can serve a two-record link. Reserving 50 for hidden leaves at most 22 for 24 practice links under the diagnostic's single-use restriction. Eight numeric signals cannot supply 40 notice questions. These gaps overlap. They cannot be added or attributed to one particular set of slots.

**Decision.** None of the three restricted recipes suffices. The previous metadata findings stand. These restrictions favor simple names and titles. The reference screen can depend on private clues. Even a usable row cannot prove identity, necessity, absence or a valid business question. The results establish neither of the study's 150-question or 50-supplier stops. Continue independent source work within the original mix. No result for #2(a)–(c), procurement recommendation or paid test. Both independent result reviews and the separate goal check are complete.

## Private draft results before allocation

**January 2, 2027, 04:37 UTC · one local preparation at a4bf3c5 · $0.** The independent operator completed the [preparation](../plan/local-drafts.md) in 8.919 seconds with no truncation. All four [private files](../work/DATA.md#private-proposal-preparation) and 40 code and procedure hashes verified. The two separate capacity calculations agreed on **212 of 260 positions**, leaving **48** under this draft pool and its extra disjoint-row rule. One possible arrangement used 172 answer candidates and 40 unverified missing-year leads. The chosen arrangement was discarded. The same total as the earlier visible screen is coincidental. The methods and restrictions differ.

* All 2,717 masked rows were available for collision checks, including the 1,242 practice records. There were 401 candidate firms. Of 715 rows held from contribution, overlapping flags included 662 without a clear firm under these rules, 96 near copies and nine edited rows.
* The writer returned 3,036 drafts, each with three proposed wordings. Ten exposed a supplier cue before validation. The verifier checked 3,026 drafts on main and 1,619 additionally on practice. No returning status differed between sizes. Ten locator failures and nine unclear formation times were withheld. All 29 withheld drafts and reasons remain private.
* Values matched for 2,693 drafts, including 37 terms at nominated offsets. Another 314 were possible missing-year requests, none proved absent. Of all 3,007 retained proposals, 1,706 use a named firm, 226 a title, 462 a dated title and 613 a dated excerpt. Excerpts quote the text. These counts do not establish equivalence of the three versions or meet the requirement for realistic descriptions.

| Operation | Written | Value matched | Absence pending |
|---|---:|---:|---:|
| Formation day | 314 | 314 | 0 |
| Fiscal payment | 612 | 612 | 0 |
| Notice term | 37 | 37 | 0 |
| Supplier formation | 202 | 200 | 0 |
| Supplier payment | 383 | 377 | 0 |
| Supplier date and payment | 376 | 370 | 0 |
| Supplier total over two periods | 323 | 317 | 0 |
| Named firm total over two periods | 466 | 466 | 0 |
| Missing-year target | 323 | 0 | 314 |

The 2,337 distinct resources comprise 2,170 category and contribution-row combinations plus 167 possible absence targets. They cannot all be used at once. The full pool includes the practice subset.

| Pool | Field | Notice | Two records | Longer | Collection | Missing leads |
|---|---:|---:|---:|---:|---:|---:|
| Practice bundles | 522 | 6 | 164 | 184 | 261 | 101 |
| Main bundles | 926 | 18 | 346 | 414 | 466 | 167 |
| Practice firms | 185 | 5 | 51 | 36 | 115 | 101 |
| Main firms | 318 | 15 | 87 | 59 | 204 | 167 |

**Why more work is necessary.** The separate quota deficits of four practice notices and twelve main notices give a lower bound of 16. Since both draw on the same 18 notices and a contributing row can be used only once here, the combined deficit is at least 22 of 40. Even 40 entirely new notice slots free of conflicts could give at most 252 overall with the old non-notice pool. Removing notices from any such solution still leaves a feasible solution under the original ceilings and linked-firm floor, so at most 212 of the other 220 can fit. At least eight non-notice positions also need other opportunities. These bounds do not partition the 48.

Of 346 two-record resource combinations, 310 also occur within longer ones. The 760 link bundles include 203 exact visible spellings and 557 variations after allowing only narrow normalization. These do not establish difficult identity joins. Up to 87 distinct firms could serve hidden links alone. Both joint calculations required at least 50. Even without reserving any for practice, 95 hidden links from 87 firms require at least eight firms to support two distinct linked roles each. Every firm reserved for practice tightens this requirement.

**Decision.** Stop this exact procedure. Two independent reviews of the aggregate result and public implementation and a separate goal check support broader evidence preparation only. Keep the frozen results. No independent reviewer received actual drafts or records. No official roster, formal shortcut test, key audit, confirmed absence, framework comparison or business verdict. Neither the 150 provable hidden questions nor 50 qualifying linked suppliers has been established or ruled out under the approved full procedure.

## Next

The local S2 seal has been reverified. The owner confirmed $0 local preparation on January 2. The single diagnostic is complete. Keep its shortfalls. The [new preparation step](../plan/local-drafts.md) evaluates dated starts and fixed terms in notice prose. The 62 public checks, 134 independent writer checks and isolated dry run passed on invented inputs. That preparation is complete. A separate [prospective procedure](../plan/additional-evidence.md) checks only new types of request and includes the earlier bound resources in one joint coverage calculation. Preserve the shortage and every draft, including failures. Additional suppliers, harder names and meaning checks remain open. Verify [private writer and source validator separation](../plan/proof-checks.md#keep-responsibilities-separate) before giving either local process its restricted view. A structural count cannot establish valid proofs. Preserve realistic self-contained requests, all quotas and the [separate conversation proposal](../plan/conversations.md). No private transfer, model dispatch or checkpoint 3 until the relevant requirements are met. Keep the 20-answer owner audit after #3.
