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

## Supplementary source check

**January 2, 2027, 04:58 UTC · 89309e9 · one $0 local preparation.** The [supplement](../plan/additional-evidence.md) added two types of proposals to the previous resources, without rerunning their writers. Both joint calculations agreed on **255 of 260** within 8.771 seconds. The original 212 stands. These are capacities under the respective drafting restrictions. All four new [receipts](../work/DATA.md#supplementary-local-evidence) and 45 public file bindings verified.

Of 599 new proposals, 566 were payment timelines and 33 notice terms. Twelve offers concerned previously offered notices. The verifier checked the remaining 587, including 321 at both sizes with no disagreement by status. Four were withheld due to collisions. There were 564 retained timelines and 19 retained terms on 17 additional notices, with 186 additional possible linked firms. The vocabulary included 2,714 terms in 76 groups written without access to the data. A mention need not describe an obligation or delivery.

| Combined pool | Field | Notice | Two rows | Longer | Collection | Missing leads |
|---|---:|---:|---:|---:|---:|---:|
| Practice bundles | 522 | 14 | 472 | 184 | 261 | 101 |
| Full bundles | 926 | 35 | 910 | 414 | 466 | 167 |
| Practice firms | 185 | 13 | 145 | 36 | 115 | 101 |
| Full firms | 318 | 32 | 273 | 59 | 204 | 167 |
| One practice solution | 8 | 5 | 16 | 8 | 8 | 10 |
| Same solution, hidden | 25 | 30 | 65 | 30 | 20 | 30 |

**The shortage is exactly five notice rows under these restrictions.** The full pool includes practice. The 14 and 35 notice counts cannot be added. Each individual quota has enough candidates before joint use. Only 35 distinct notices are available for 40 positions. Adding the other 220 gives an upper bound of 255, reached by one checked solution. The solution uses every notice and includes 215 provisional answers and 40 unverified absence leads. Its five openings are in practice. Other solutions need not place all five there. Five more compatible notices are necessary and may not suffice. Losses during proof checks could require more.

The separate single-use comparison reached 252 under both matching and enumeration of all 4,096 group subsets. The 32 available notice firms plus 220 other slots bound that count too. The partial single-use check has no linked floor. For the original joint calculation, 95 possible hidden linked firms in isolation justified enforcing the full minimum of 50. No supplier was allocated. One anonymous solution had the following makeup.

| Candidate type or supplier count | Practice | Hidden |
|---|---:|---:|
| Formation day / payment | 3 / 5 | 15 / 10 |
| Earlier notice span / additional term | 2 / 3 | 16 / 14 |
| Named supplier timeline / discover supplier date / discover supplier spend | 13 / 3 / 0 | 49 / 13 / 3 |
| Supplier date plus payment / supplier two-year total | 3 / 5 | 12 / 18 |
| Named firm total / possible missing year | 8 / 10 | 20 / 30 |
| Distinct firms / firms used more than once | 30 / 19 | 141 / 59 |
| Distinct firms in links / firms in multiple links | 20 / 4 | 77 / 18 |

In this possible mix, 62 of 81 two-record items named the firm, including 49 of 65 hidden ones. This could reward calendar arithmetic and simple lookup. The minimum reliance on that operation is unknown. Among the 1,324 linked bundles, 208 had the same spelling and 1,116 spelling variations under narrow normalization. There were 455 pairs shared with longer candidates. Of 2,918 distinct resources, 167 are absence targets. No evidence of actual absence, semantic quality or necessary linkage follows. The two formulations share HiGHS. A single feasible composition cannot determine a sampling policy.

**Decision.** Freeze the incomplete fit. Two independent result reviews and a separate goal check covered public methods and counts. A previously unused source of notice evidence and a check of reliance on already-named suppliers could help. No retry, vocabulary adjustment, new formal attempt, release, model use or inference of a mandatory study-wide stop. Parts (a)–(c) remain open and (d) remains frozen.

## Additional notices and reliance on named firms

**January 2, 2027, 05:18 UTC · 760b880 · $0.** One [distinct local preparation](../plan/notice-coverage.md) took 12.696 seconds. The combined pool can cover all **260 positions** under the drafting restrictions. This is a structural result. There is no selected roster, sealed key, absence proof, business meaning audit, trial or framework evaluation. Preserve the earlier 212 and 255. No repeats. Confirmed all four [protected files](../work/DATA.md#additional-notice-records) and 57 public bindings.

| Prose type | Proposed | Matched | Distinct additional rows |
|---|---:|---:|---:|
| Terms in additional passages | 27 | 17 | 14 |
| Explicit definitions | 10 | 7 | 5 |
| Named references | 26 | 12 | 10 |
| Total after accounting for overlap | 63 | 36 | 22 |

There were 40 distinct submitted rows. The controller withheld 27 offers due to earlier prose submissions, including previously refused ones in the exclusion set of 37 rows. It routed 36. Fifteen were checked at both sizes with no discrepancy. Nine of the 22 new rows were in practice. Eleven of the 22 were also eligible as link starts. A resource cannot be spent twice. Practice now offers 23 notice rows from 22 firms within 57 main rows from 53 firms. The 17 above demand are not necessarily usable replacements. Other category pools are as in the [supplement](#supplementary-source-check). There were 2,940 distinct resources. The reported linkage spelling and shared-pair counts were unchanged.

**How much simple lookup is necessary?** First maximize coverage. Next minimize named-supplier calendar calculations across both sets. Last minimize them in hidden while retaining both optima. Two formulations agreed. Both use HiGHS.

| Pool | Joint capacity | Timelines in 81 two-record places | Practice timelines / 16 | Hidden timelines / 65 | Provisional answers | Unverified missing-year leads |
|---|---:|---:|---:|---:|---:|---:|
| Prior offers, new objective | 255 | 36 | 14 | 22 | 215 | 40 |
| Including new prose | 260 | 30 | 16 | 14 | 220 | 40 |

The previous 62 on the earlier pool was one possible arrangement. The new analysis preserves that observation. The earlier five openings are still notice positions. The new minimum of 30 implies at least 14 in hidden because practice has only 16 places. This solution attains that lower bound. It does not show that practice must have 16. The separate all-distinct-firm calculation reached 260. It cannot do so with only 30 timelines. The original [87 possible supplier-discovery firms](#private-draft-results-before-allocation) cannot supply 89 different firms for the remaining 119 − 30 links. In the all-distinct case at least 32 timelines are necessary.

| One feasible solution at the three expanded optima | Practice | Hidden |
|---|---:|---:|
| Field, notice, two records, longer, collection, missing | 8, 10, 16, 8, 8, 10 | 25, 30, 65, 30, 20, 30 |
| Firms / used more than once | 35 / 21 | 156 / 44 |
| Firms in links / used more than once in links | 22 / 2 | 74 / 21 |
| Incorporation / payment field | 5 / 3 | 6 / 19 |
| Earlier passage / earlier term / continuation / expansion / named | 3 / 4 / 2 / 0 / 1 | 6 / 11 / 8 / 0 / 5 |
| Timelines / discover formation / discover payments | 16 / 0 / 0 | 14 / 30 / 21 |
| Longer mixed / two-year total | 5 / 3 | 18 / 12 |

**Decision.** No allocation. Practice helps select the search opponent. A practice mix without two-record supplier discovery would poorly represent 51 such hidden cases. A maximum of 129 potential contract or notice descriptions follows from 40 notices and 89 possible discovery links, with only 18 practice and 111 hidden in this particular solution. All but the 18 original passage rows require an exact notice title. Even allowing snippets on all 18 and title-free starts on every eligible link, the existing offers can provide at most 107 such positions (89 + 18). These are opportunities, with no demonstration that the wording can identify the right start without quoting it. Never count a verbatim fragment as a verified independent description. Test balance and real title-free wording separately under a new prospective check. Preserve every quota, all refusals, the earlier diagnostics, both approved scoring interpretations and the owner audit. Two public-result reviews and a separate goal check supported preparation only. No registered study-wide stop established. No change to #2(a)–(d).

## Calendar balance and title-free locations

**January 2, 2027, 05:34 UTC · 8f321c2 · $0 · 11.496 seconds.** The single [header and balance preparation](../plan/descriptions.md) reached the closest possible calendar proportions at the prior minimum of 30 named-firm timelines. It found **79 of 260** positions with a checked title-free classification option. This is 30.4% of all positions and 61.2% of 129 potential starts. It does not demonstrate the intended use of descriptions on about half the questions.

The header projection included 335 practice records among 1,002 contracts and notices. The writer proposed 567 starts by mode. The verifier supported 565 including 153 at both sizes. Two unresolved main disagreements were withheld. Of 1,319 retained intents with an eligible operation, 805 had a classification option and 514 lacked one. Only 82 distinct starting rows had such options, 34 eligible in practice. Another 272 intents had an administrative locator with possible overlap, 21 lacked one and the two disagreements affected 10 further administrative options. Keep the unaltered original evidence and every failed or unattempted wording separate. [Four new local files and 67 bindings](../work/DATA.md#title-free-options) were verified.

**One composition at the two optima.** Both integer calculations verified the full 260, the best proportion difference and the maximum of 79 at that difference. They share HiGHS and the same eligibility flags. With 30 timelines, the rate difference has numerator |81p − 480| where p is the practice count. The minimum is 6 at p = 6. This puts 37.5% of practice and 36.9% of hidden two-record positions on a known-firm calendar computation. No other operation or wording proportion was balanced by rule. The split of the 79 options and the firm counts below are properties of one solution.

| Measure | Practice | Hidden |
|---|---:|---:|
| Slots, provisional values, unverified missing leads | 60, 50, 10 | 200, 170, 30 |
| Contributing rows excluding missing leads | 90 | 315 |
| Firms / used more than once | 28 / 20 | 162 / 38 |
| Linked positions / linked firms / firms used in multiple links | 24 / 20 / 4 | 95 / 75 / 20 |
| Known-firm timeline, discover formation, discover spend | 6, 6, 4 | 24, 24, 17 |
| Longer mixed and two-year supplier total | 6, 2 | 19, 11 |
| Potential notice or contract starts | 28 | 101 |
| Classification options / all slots | 13 / 60 | 66 / 200 |
| Of these, supplier discovery on two records / longer / prose | 5 / 4 / 4 | 28 / 22 / 16 |
| Of these, Contracts Finder / Find a Tender / register | 8 / 5 / 0 | 49 / 7 / 10 |
| Source and day already unique on main | 11 / 13 | 50 / 66 |
| Source and day already unique on small | 12 / 13 | Inapplicable |
| At least two adjacent title words retained | 1 / 13 | 3 / 66 |
| Required a second qualifier | 0 | 0 |
| Additional context-only positions | 6 | 13 |

Across both splits, **61 of the 79** classification options already have a unique source and day in the parsed main headers. The classification is needed for only 18 there and one of 13 in the smaller view. A unique start cannot demonstrate a one-record answer or count toward the shortcut trigger. The 19 additional administrative starts are outside the 79, leaving 31 of 129 with neither option. Even dropping the balance objective cannot raise this specific method above 82 positions because each contributing row is used only once. Check the platform name from visible text separately. Neither the exact labels nor the low paired-title overlap establish ordinary staff language. Even an exact half as an illustration would require 51 more independent descriptions if all 79 qualified. There is no new cutoff. Exact titles, hard supplier names, qualifier selection and potential guessing remain material limitations.

**Decision.** Keep the 6/24 feasibility finding, the limited reach of this wording method and the earlier 16/14 outcome under its original objective. Do not adopt the optimizer's solution, adjust thresholds or repeat any attempt. Two fresh independent reviews and a separate goal check covered public evidence only. Next verify supplier roles, account scope and period evidence. Examine business descriptions requiring information beyond platform and day. No sealed set, independent search, verified key, human answer audit or tested system. No change to the prior study status.

## Supplier identities and listed payments

**January 2, 2027 UTC · [procedure](../plan/ledger-audit.md) at a7764c6 · preparation only · $0.** Two isolated readers agreed on the specified fields of 2,717 masked rows and all 1,242 rows in the smaller view. The controller reproduced the typed dates, amounts or calendar calculations in **3,220 of 3,220 proposals** with no difference. All 714 payment summaries reconciled to their signed monthly figures, including the 616 used in one or more proposals. These are agreements with the same summaries. They cannot establish actual invoice amounts, complete spending, a given contract's share, the identity of every winner or the meanings of the requests. The 92 prose proposals and 314 possible missing-year requests received no answer check here.

The 3,626 retained proposals used 1,073 existing rows including company records identifying possible gap targets. On 40 of 1,937 proposals available in both views the review flags differed. Keep concerns from either view. Six of 714 summaries contain additional spellings. For 215 of 714, including 190 of 616 referenced summaries, the financial year was still open at the December 30 source check. In total 1,239 proposals carried an open-period flag, including possible gap targets where applicable. A closed year still does not establish complete coverage. Never equate missing with zero.

| Cumulative screening assumptions | Proposals left | Distinct offers counting eligible sides separately | Positions possible, out of 260 | Distinct linked firms on the hidden side | Named timelines in practice / hidden |
|---|---:|---:|---:|---:|---:|
| Reconciled fields | 3,626 | 4,503 | 260, prior coverage carried forward | Prior floor met | No new solution |
| Also set aside potential identity and role conflicts | 3,514 | 4,338 | 260 | 76 | 14 / 52 |
| Also set aside historical names, open periods and all other cautions | 687 | 867 | 168 | 51 | 2 / 40 |

The 50-firm floor applied throughout. Before combining roles, 95 and 77 distinct linked firms were possible in the two reduced pools. Both capacity implementations agreed. They share HiGHS and rely on the same source readings, reference tables and controller. The identity screen set aside 112 proposals. Among all proposals, 66 had an unconfirmed name, 27 a former label including nine flagged after the recorded end date using the selected reference day (April 1 for summaries), 30 a possible multiple role, 19 a shared label and four a secondary spelling requiring review. These indicators overlap. The broader final screen includes 2,544 proposals involving earlier names and 149 with a shared name stem. A rename or shared stem alone can be benign.

Counts for firms and timelines describe one solution for each new maximum. The second row includes 180 structured proposals, 40 prose requests without a meaning check and 40 unverified gaps. Its reliance on 14/16 and 52/65 named timelines does not establish that these amounts are necessary. In this particular mix only 20 practice and 73 hidden positions could even start from a contract or notice. The 93 combined comprise 40 prose, 38 longer and 15 other two-record slots. That solution alone cannot deliver roughly half descriptions. The third row includes 119 structured proposals, 12 prose requests and 37 unverified gaps. It offers only 17 distinct main prose rows, including five available in practice, against 40 required across the two sets. At least 23 notice slots must therefore stay open in this restricted pool. Its shortfall of 92 positions cannot be assigned to one cause. It is a deliberately restrictive scenario. It cannot establish a global shortage, a count of provable hidden items, failure under the 150-question rule or a cutoff for removing names.

**Limits and next step.** The earlier 6/24 balance and 79 classification options remain separate. No roster saved. All figures precede any test of the systems. Current names can favor easy matches and a comma can truncate an award. Review historical identity, roles and the actual scope of each request independently. Before any allocation, examine whether more informative service descriptions and explicit limits to the supplied payment summaries can coexist with the required quota mix. No change to the rules or authority for an AI check, expenditure or data transfer. [Four files and 78 bindings](../work/DATA.md#supplier-and-payment-check) confirmed on the original machine. One operator invocation took 11.612 seconds. Independent business, engineering and separate goal checks covered the public result.

## Service descriptions and reporting periods

**January 2, 2027 UTC · [procedure](../plan/service-scope.md) at 15fbdf4 · $0 preparation.** Even when limited to closed financial years, a joint fit for all 260 positions was possible. This did not establish the planned wording mix. The conditional maximum with service clues was **67/260** on that screen. The same 67 was attainable with open periods allowed under the timing checks. These maxima are for this method under its fixed priorities. No roster, verified question or measured system result.

**Coverage.** Two separate matchers agreed on all 1,423 options from 1,002 main starts and 548 from 335 practice starts. Of 451 main and 201 practice rows with an option, 450 and 197 respectively had one with a dated competitor in the same window. Cross-checking both views when applicable left choices on 449 main rows. Each choice was saved before the proposed values were loaded for binding. The fixed vocabulary contained 282 groups and 3,298 literal triggers. Matching either the title or main description can miss synonyms or count a mention in passing.

Of 3,626 retained proposals, 1,319 belonged to the eight operations eligible for this wording method. Of these, 372 lacked the necessary start, 20 were withheld for title cues and one for an answer cue. **926 options on only 95 distinct starting records** remained before scenario constraints. Of those 926, 133 shared an adjacent title word pair in one or more versions. The payment clarification attached mechanically to all 3,020 proposals involving payments, timelines or target years, including 757 with a service option. No claim of equivalent meaning. The additional suffix check flagged three proposals. It cannot certify the rest of the awards.

| Cumulative scenario | Candidate proposals | Positions | Minimum named timelines, practice / hidden in one balanced optimum | Balance distance | Links requiring a supplier lookup by design, practice / hidden | Conditional service options, practice / hidden | Eligible starting rows, small / main | Hidden linked firms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Identity | 3,514 | 260 | 9 / 35 | 25 | 15 / 60 | 16 / 59 | 43 / 87 | 78 |
| Timing and other cautions | 3,342 | 260 | 10 / 43 | 38 | 14 / 52 | 17 / 50 | 40 / 82 | 84 |
| Also closed periods | 2,201 | 260 | 10 / 43 | 38 | 14 / 52 | 20 / 47 | 40 / 82 | 88 |

All 12 quotas filled in each calculation. The isolated linked-firm capacity was 95 and the 50-firm floor was active throughout. Each includes 180 structured proposals, 40 prose claims and **40 unverified missing-year targets**. Both formulations agreed. Only overall coverage, fewest calendar joins, best balance distance and combined service count are optimized, in that order. All split counts, open-period exposures and firm counts describe one optimum each. The earlier 6/24 and 79 classification result and the 168 fit from excluding even historical name changes are different scenarios. None was repeated or superseded.

| Other checks in the same solutions | Identity | Timing | Also closed |
|---|---:|---:|---:|
| Conditional service count / upper bound from distinct starting rows | 75 / 87 | 67 / 82 | 67 / 82 |
| Descriptions with all concepts in the body | 60 | 55 | 54 |
| Two topic clues needed | 2 | 3 | 3 |
| Quarter specified | 12 | 10 | 10 |
| Adjacent title pair shared | 9 | 6 | 6 |
| Net amount requests excluding calendar joins / calendar joins | 102 / 44 | 94 / 53 | 90 / 53 |
| Requests using an open-period summary, including calendar joins | 61 | 55 | 0 |
| Potential absence targets for open years | 12 | 7 | 0 |

The small eligible rows are included in main. Do not add the two ceilings. With disjoint use, even perfect wording within these operations and the fixed topic matches cannot exceed the eligible main rows. Even ignoring the vocabulary, at most 159 minus the named timelines can start with contracts or notices in these recipes. That leaves at most 115 under identity or 106 in the timing and closed cases. The 53 timeline cases in the closed fit account for 10/16 practice and 43/65 hidden two-record places. There are only 47 service options among 200 hidden positions in this particular fit. At most 82 hidden positions in that mix can even start with a contract or notice. Whether any link truly requires discovery is untested.

The controller counts calendar requests in payment requests. Subtracting the 53 calendar joins from 29 + 114 payment-related requests leaves 90 amount requests. Adding 40 possible missing years gives 183/260 payment-related places including the calendar joins. A common clarification may cue the intended task or conflict with the original wording. No listed supplier-wide net amount with credits establishes a particular contract's expenditure. Missing does not mean zero.

**Limits.** A closed period still does not prove complete reporting. A possible gap uses a company record and does not establish its name in the target year. All three screens inherit easier normalized names. Both matchers share a projection and vocabulary, and both optimizations use HiGHS. No formal absence, key, single-record, shortcut, guessability or omission check. Neither the word count nor a conditional shortfall is a new threshold. The next issue is how to cover realistic work-led questions in the original categories without relying on exact titles, inventing missing facts or preferentially removing hard suppliers. Consider direct register dates within the original categories. One invocation took 36.937 seconds. [Original-machine inventory](../work/DATA.md#service-and-period-preparation) verified. Independent business and engineering reviews and a separate goal check covered this result.

## Register end dates

**January 2, 2027, 06:40 UTC · local preparation at 37c9138 · $0.** The [one-use procedure](../plan/register-dates.md) took 18.508 seconds. The two restricted readers agreed, including all occurrences in both sizes. All [four original files](../work/DATA.md#register-date-preparation) and 107 bindings verified. No further attempt. No private roster retained, formal absence search or test of a system.

| Register evidence | Practice subset | Main including practice |
|---|---:|---:|
| Rows checked | 220 | 453 |
| Start present and all listed dates in order | 182 | 372 |
| Malformed or repeated date labels | 0 | 0 |
| Earlier row checks used / additional checks | 9 / 1 | 20 / 6 |
| Distinct surviving rows | 8 | 18 |

Of 453 rows, 391 lacked a prior competitive service clue, 247 had a source flag and 81 failed the date conditions. Among the 26 rows checked for additional risks, four had a shared name stem, three an unconfirmed name, three a repeated ID and one each a multiple-role flag, a shared name and the same title with a matching or unclear start. These counts refer to rows, including each affected use of an ID. Reasons overlap. Excluding updates and requiring ordered dates may exclude renewals or early terminations that matter to buyers. Earlier history alone was allowed. An edition, date or role word could favor search or SQL.

All 18 records across 17 firms supplied each of three date roles. There were **54 listed options on 18 records and zero new missing-date leads** among the survivors. Three options shared an adjacent pair of title words. In 51 of the 54, another end role on the same record gave the same value. This leaves only three unshared values by role. Consequently at least 15 of the 18 records must have all three dates equal. The exact alternatives are 15 all-equal rows with three tied pairs, or 17 all-equal rows with one fully distinct triple. For ordered dates the middle member belongs to any tied pair. Even copying the current end from the right record regardless of the requested role would therefore match 51 or 52 of the 54 values. This is arithmetic over overlapping options, with no retrieval or answer trial. A correct date could still come from the wrong field. This is weak evidence for testing whether a system distinguishes renewal options from an original or then-current date. No extension or renewal is inferred.

| One illustrative fit after adding listed dates | Practice | Hidden |
|---|---:|---:|
| Potential positions / total firms | 60 / 46 | 200 / 164 |
| Linked positions / distinct linked firms | 24 / 23 | 95 / 88 |
| Designed supplier discovery / named calendar joins | 14 / 10 | 52 / 43 |
| Work descriptions from earlier roles / new dates | 15 / 0 | 52 / 2 |
| All description concepts in body / adjacent title pair | 14 / 1 | 37 / 8 |
| Two concepts / quarter specified | 1 / 2 | 2 / 8 |
| Amounts / calendar joins / possible missing years | 19 / 10 / 10 | 61 / 43 / 30 |

The new total is 2,255 candidate options. The earlier pool had 82 distinct potential description starts and the expanded pool has 84. Thus 16 of the 18 register starts overlapped. The two formulations agreed on all four priorities. All 260 positions fit under the 12 original quotas with the 50-firm floor enforced. The illustrative 88 exceeds the floor. The isolated capacity of 95 omits other uses. The minimum number of named timelines stayed at 53 and the balance distance at 38 (10/16 and 43/65). The maximum number of provisional work descriptions at those priorities rose from **67 to 69 of 260** (26.5%). None used a possible missing date. The second scenario reused this result without a second solve because no leads qualified. Even before the other constraints, 84 distinct starts in this pool limit this route to 84 such descriptions under disjoint contributions. The approved aim remains about half, with no new rounding rule.

The split and composition in the table are illustrative. First-eligible tie order gave the original end date in both new positions. Each equalled the current date field. In the illustrative hidden fit, 54/200 requests described the work and 134/200 concerned payments or potential gaps. All 30 hidden absence targets concern missing years and 43 of 65 hidden two-record cases name a firm. These patterns can reward financial-year cues and simple date arithmetic. The fit involved 173 payment-related positions compared with 183 in one earlier fit. Payment counts were not optimized. The two new positions cannot explain that entire change. Even with a different tie, these operations and 53 named calendar joins require at least 159 payment-related positions. The 38 longer links need payments, all 28 collection slots use fiscal totals and all 40 missing targets concern a payment year. Together with 10 practice and 43 hidden calendar joins this yields a lower bound of 36/60 and 123/200 respectively. This arithmetic bound is specific to these operations and priorities. The **40 possible missing years are still unverified**. Reaching 260 here includes those 40. The 95 linked positions have no formal necessity evidence.

**Decision.** Keep #2 open. Two rounds of independent business and engineering review and separate goal checks covered the public findings. Preserve the limited result. More date variants alone cannot meet the wording aim. These checks depend on a restrictive dictionary, simpler names, field projection and shared solver. A missing or ambiguous fact, supplier role, material alternative proof or unknown meaning cannot be cleared by an aggregate. The actual requests and evidence need isolated independent reading and, where justified, distinct descriptions of the work within the original categories. No approved roster, checkpoint #2(a)–(c) verdict, goal change, framework ranking or Phase 2 readiness.

## Independent reading and readiness

**January 2, 2027, 06:55 UTC · readiness review for Phase 1 CP2, project #2.** The targeted question review passed on seven papers and five implementations. The older incomplete search remains paused. The approved 20-example review, privacy work and [#2(d) scoring check](#result) are complete. No new charge. No framework ran. No roster or hidden test was opened.

**What the preparation supports.** The latest [limited set](#register-end-dates) could fit 60 practice and 200 hidden positions in a calculation. Only 69 of those slots could use a work description at the fixed priorities. All 40 possible missing facts in that calculation concern payment years. None has a formal absence proof. The conditional payment minimum was 159 of 260, including at least 73 of the 95 hidden links from the 43 named timelines and 30 longer questions. Success on that mix could reward calendar arithmetic and known-supplier lookup. It would give buyers limited evidence about identifying a supplier from a description. These are limits of the restricted pool. No finding on performance, real-world value or study-wide impossibility.

**What was verified.** At [d6de38f](https://github.com/BrandeisPatrick/review-ontology/commit/d6de38fe8930fca593699141ccc5eaa50335a2b5) the [read-only history check](../work/scripts/reading/README.md) matched seven protected indices, 28 files, and their original program bindings in 8.024 seconds. The original S2 local checksums, scoring archive and eight existing receipts also matched independently. The 30 new software tests covered changed judgments, overlapping receipts, variants, source sizes and incomplete evidence. All 48 date tests and 152 scoring development tests passed on synthetic inputs. The [checker](../work/scripts/reading/reading.py) verified bookkeeping on 440 synthetic wording and size combinations. It has no real review input. It cannot verify who saw evidence, its truth, or an actual question.

**Operating limit.** The authorized restricted programs cannot certify full buyer meaning and professional interpretation of source evidence. No independent reviewer with technically isolated local access to the actual materials is established here. Using a second chat agent in this workspace would expose protected content. The current permissions also exclude sending material to an outside service or inviting a person. The [review sequence](../plan/independent-reading.md) is ready for access planning only. Its 7 hours 20 minutes to 22 hours is an illustration for 440 combinations at one to three minutes each, excluding setup, additional cases, source tracing and revisions. No person, rate or cost has been arranged.

**Decision.** Continue pursuing the business question. Independent buyer and engineering reviews and a separate goal check covered the public results. The lead verified the local indices. Those reviewers did not see any private draft. Hold question selection until a qualified independent local reader can verify actual wording, supporting evidence, all supplier roles and variants. Keep revisions with a separate writer and preserve the original disjoint split and supplier limits. Beyond checking the existing material, seek different service descriptions, eligible difficult names and alternatives to missing payment years once isolated review is possible. A reader cannot clear the structural shortage just by rereading the same words. If no authorized review route is available, the evidence gap prevents a fair comparison under goal stop 6. No need to repeat the owner's 20 examples. Keep the later 20-answer owner audit after #3. No first roster, formal absence search, linked omission, no-record or key-blind check has run. #2(a)–(c) remain open. The 150-question and 50-firm impossibility stops have not been demonstrated. Neither #3 nor Phase 2 is ready. No paid work, altered threshold or release follows.

## Next

The local S2 seal has been reverified. The owner confirmed $0 local preparation on January 2. The single diagnostic is complete. Keep its shortfalls. The [new preparation step](../plan/local-drafts.md) evaluates dated starts and fixed terms in notice prose. The 62 public checks, 134 independent writer checks and isolated dry run passed on invented inputs. That preparation is complete. The [supplementary procedure](../plan/additional-evidence.md) is complete. The [additional notice check](../plan/notice-coverage.md) reached structural capacity only. No repeat. All preparation attempts through the [register check](../plan/register-dates.md) are closed. Never repeat. Hold before selection until an independent source reader has an authorized isolated local route for the [required review](../plan/independent-reading.md). The [metadata aid](../work/scripts/reading/README.md) cannot do that reading. Verify the reader and effective access controls before use. No agent receives private language. If an authorized route is established, record the buyer interpretation and evidence before disclosing proposed support to the reviewer. Return needed changes to a separate authorized writer. Preserve the shortage and every draft, including failures. Additional suppliers, harder names and meaning checks remain open. Verify [private writer and source validator separation](../plan/proof-checks.md#keep-responsibilities-separate) before giving either local process its restricted view. A structural count cannot establish valid proofs. Preserve realistic self-contained requests, all quotas and the [separate conversation proposal](../plan/conversations.md). No private transfer, model dispatch or checkpoint 3 until the relevant requirements are met. Keep the 20-answer owner audit after #3.
