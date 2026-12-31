# 2 · Source capacity before question writing

December 31, 2026 UTC. This is a read-only readiness check within [2](02-questions-and-scoring.md) and [the question step](../plan/DESIGN.md#steps). It uses standing Phase 1 authority. It adds no study threshold and does not authorize writing the questions. The [goal](../plan/GOAL.md), [fixed question mix](../plan/PLAN.md#3-the-test), [privacy decision](02-local-privacy.md#decision) and [handoff](../HANDOFF.md#next-step) control.

## Question

Do the stored links and record types provide enough distinct potential suppliers to investigate the fixed question mix without sharing suppliers between practice and hidden questions?

## Prediction

The counts in the plan suggest room for the linked questions. Single-winner notices and three-source combinations may be limiting. Counting suppliers separately for different categories can overstate capacity when the same firm is needed several times.

## Inspection

Use only the verified local S2 seal, its approved inputs and private key tables. Cost $0. No transfer, study system, question writing, prompt, answer, graph, mail, external data or change to a record. Recheck input identity and key links, the main and practice sizes, separation from updates, near-copy references and the fixed six categories. Report counts only. Process no supplier, question or record assignment outside private memory. Preserve no allocation.

Count two pools separately. The broad pool uses a stored company number on a main record, including possible multiple winners. A cautious view uses only records with a single named, fully linked company, without doubtful or name-derived links, indexed near copies or new S2 edits. In both pools the practice size uses only its 1,242 rows. The hidden size may use all 2,717 rows. Neither pool establishes that all roles or identities are correct.

Use a structured source for a possible field, a notice for possible free text, at least two rows for a possible collection and any row for a supplier mentioned in a possible missing-fact request. A structured source here means a non-notice business source. For the linked counts require a contract or notice and at least two or three distinct sources respectively. Also count storage opportunities using two or three distinct rows, including a contract or notice, to show the effect of requiring different sources. No row count proves distinct facts, absence or a valid answer.

Check whether each slot could have its own distinct supplier simultaneously. Cover each of the six categories at their fixed practice and hidden sizes. Compare the largest such matching with an independent calculation and check any assignment privately. This is a diagnostic that asks for more distinct firms than required. In the actual study a supplier may carry up to two hidden questions and none in practice if used for hidden questions. A question may involve several suppliers or none. Report possible shortfalls without treating this diagnostic as a mandatory eligibility filter.

Keep each official company identifier intact as a string. Count distinct records once per company. Exclude every endpoint of an indexed near copy and every edited row from the cautious view. Check monotonicity across the two pools, both record sizes and the two definitions of linked opportunities. Run a maximum bipartite matching over the twelve category and split groups together, with capacity one per company across both sets. Cross-check with independent eligibility code and maximum shortfall across all 4,096 subsets of the twelve groups. Verify the matching against each original opportunity and the fixed quotas. Report any shared bottleneck, not arbitrary unmatched slots from a single optimum. Never retain an assignment.

## Decision rule

Stop on an inconsistent input, wrong grouping, private disclosure, unresolved computational discrepancy or material evidence problem. Apply the [owner's stop rules](../plan/GOAL.md) if actual infeasibility is established. A successful count supports only further private feasibility work. Failure of a restrictive diagnostic calls for checking the reason against the actual rules. It cannot establish infeasibility, justify dropping a category, relaxing the fixed counts or accepting a weaker proof.

The independent author and validator must still prove the exact 60 and 200, including 24 and 95 linked items, disjoint supplier sets across all roles, the two-use hidden cap, at least 50 suppliers for linked hidden questions, duplicate and shortcut checks and all remaining [requirements of 2](02-questions-and-scoring.md). The separate 150-question stop floor never shrinks the required 200. No allocation, human audit, provider or system permission follows from this page.

<!-- LOCK LINE: read-only source capacity only. -->

## Result

**December 31 · preliminary counts · $0.** A separate operator and the lead reproduced the same aggregate counts after verifying the source seal. The two programs agreed in all four cases. They found the following possible supplier counts, including the same firm in different columns when eligible. No assignments retained.

| View and size | Field | Notice | Two | Longer | Collection | Missing request |
|---|---:|---:|---:|---:|---:|---:|
| Practice requested | 8 | 10 | 16 | 8 | 8 | 10 |
| Broad practice, rows | 242 | 139 | 141 | 133 | 231 | 290 |
| Broad practice, sources | 242 | 139 | 141 | 133 | 231 | 290 |
| Cautious practice, rows | 240 | 59 | 101 | 94 | 228 | 244 |
| Cautious practice, sources | 240 | 59 | 101 | 94 | 228 | 244 |
| Hidden requested | 25 | 30 | 65 | 30 | 20 | 30 |
| Broad main, rows | 381 | 216 | 191 | 177 | 380 | 454 |
| Broad main, sources | 381 | 216 | 180 | 174 | 380 | 454 |
| Cautious main, rows | 379 | 121 | 146 | 134 | 375 | 401 |
| Cautious main, sources | 379 | 121 | 135 | 132 | 375 | 401 |

A row-based view counts different records for linked opportunities. A source-based view requires different source types. Matching all 260 slots simultaneously to different suppliers succeeded in both broad views and the cautious row view. The cautious source view matched **258 of 260**. The 159 notice and linked slots together have only 157 available suppliers in that view. These include 40 notice slots and 119 linked slots, across both question sets. This bottleneck is invisible from the individual counts alone. It does not establish a shortage under the actual two-use rule. The old planning estimates of 176 and 59 had no matching executable definition in this diagnostic. Do not interpret the new counts as additional verified questions.

Run `python3 -I -B work/scripts/inspection/capacity.py --counts` only with approved local access. The [matching algorithm](../work/scripts/inspection/capacity.py) checks the maximum against [independent group counts and subset enumeration](../work/scripts/inspection/capacity_check.py). Both use the Python standard library. The tests use only invented metadata.

### Follow-up proposed before any further inspection

The narrow check below responds to the observed shortfall under the existing decision rule. Keep the 258 result unchanged. In the cautious source view require two distinct companies each capable of supporting one hidden notice slot and one hidden two-source slot on three distinct records. Reserve one notice and two other records of different source types, at least one of the latter a contract or notice. Each paired company is unavailable anywhere else. Check the remaining 256 slots against 256 other distinct companies, with independent eligibility and maximum checks. Equivalently, include two composite slots in the joint matching in place of four hidden slots. Keep counts only. This is an existence check on structural opportunities, never a change to the sample or a choice of questions. A miss would require a closer look under the full rules. It would not license a change in thresholds.

**Calculation fixed before the follow-up.** Leave all 60 practice slots intact. Reduce the single hidden notice and two-source demands to 28 and 63 for this calculation only. Add two composite slots. Independently compare the firms eligible for pairing in memory and check the maximum by enumerating all 8,192 subsets of the 13 groups. Require 258 distinct matches to exhibit this configuration. Expand them privately to the original 260 slots and verify the exact quotas, uniqueness across the two sets, at most two hidden uses per firm and 95 distinct hidden linked anchors. Discard assignments. If successful the six constrained groups would have no spare firm in this configuration.

### Follow-up result

**December 31, 03:44 UTC · $0.** The independent operator ran the [paired check](../work/scripts/inspection/reuse.py) once under the existing rule. Both programs found the same 57 firms with a qualifying three-record combination. The [separate calculation](../work/scripts/inspection/reuse_check.py) checked the 13 counts and all 8,192 group subsets. Both found 258 distinct matches. The in-memory expansion verified all **260 slots**, with 60 practice and 200 hidden, two hidden suppliers counted twice, 95 distinct hidden linked anchors, and zero overlap between practice and hidden **anchor IDs**. The original 258-of-260 single-use finding is unchanged. No change to exclusions, approved rules, input data or spending.

The constrained groups still need every one of the 157 eligible firms in that configuration. The 57 possible pairs are not 57 spare firms. One unsuitable anchor can break this particular arrangement. The test checked metadata only, without allocating any questions or retaining any assignments. No proof of informative text, source truth, distinct facts, missing information, supplier separation across every role or absence of shortcuts. Keep the full range of eligible records available to the independent author under the original rules. A cautious view that sidesteps hard supplier names must not become a sampling rule.

Use `python3 -I -B work/scripts/inspection/reuse.py --counts` only for an authorized, intentional local reproduction. It rechecks the primary diagnostic internally. The four software test suites are `test_capacity.py`, `test_capacity_check.py`, `test_reuse.py` and `test_reuse_check.py` in the same directory. All 28 tests passed after the two fixture and import repairs. The private data, firm identifiers and actual questions are not test fixtures.

## Decision

**December 31, 03:44 UTC · local diagnostic complete, $0.** Independent business and technical reviews and a separate check against the goal support private proof planning. No proven structural shortage or mandatory stop. This result cannot demonstrate proof capacity or establish that any question is usable. No overall checkpoint pass, question allocation, provider permission or system run.
