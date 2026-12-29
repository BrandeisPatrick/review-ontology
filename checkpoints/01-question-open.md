# 1. Is our question still open?

**Revised draft · December 29, 2026 · On hold.** CP1A and CP1B are parts of one checkpoint. Neither has started. The revision changes the plan for the search. It grants no permission to run or spend. See [owner decisions and limits](README.md#what-we-need-from-the-owner) and the [handoff](../HANDOFF.md#next-step).

## Question

Has another study already answered the business question in the [locked goal](../plan/GOAL.md)?

## Prediction

We expect the question to remain open. [SpecsQA](https://aclanthology.org/2026.findings-emnlp.1319.pdf) compared four of the five frameworks on real product pages and reported token use. It did not report a standalone keyword-search result. The search is incomplete.

## Test

### CP1A

**Count the papers and price the search · $0.** No model calls or credit purchases. Before starting, confirm the goal and checkpoint rules with the owner, lock the approved page, complete the [entry checks](../HANDOFF.md#access-and-data) and verify permission to start CP1A.

1. Record the search cutoff, sources, queries, venue tracks and dates. Revisit all [977 existing titles](../work/search/frameworks/all_titles.csv) because earlier screening decisions cannot be reconstructed.
2. Recheck the [search record](../paper/12-frameworks.md#1-search-record). Retry A1, A2 and A5. Recover the remaining B1 hits (601 found, 200 collected) and A9 hits (172 found, 150 collected). Fetch all pages and reconcile source totals. The gaps of 401 and 22 may overlap each other and existing records.
3. Account for the 2025 and 2026 proceedings of ACL, VLDB, ICLR, NeurIPS, KDD and WWW. Record each venue and year separately. No filtering by framework name or convenience.
4. Remove exact duplicates. Link preprints to published versions, preserving any version with a materially different comparison. Keep uncertain matches separate. Recover missing abstracts from primary sources where possible. Keep each unresolved item in the inventory. Treat a missing source, paper or abstract as material if it could hide a qualifying comparison. Explain how each gap was resolved or why it cannot affect the verdict.
5. Freeze a dated inventory with source counts, duplicate links, exclusions, unresolved items and the unique screening count. Use the [cost instructions](README.md#money-and-time) to price both models, retries and any paid full-text work. Show the resulting forecast for checkpoints 1–5 against the $50 limit.

**CP1A pass.** Every source is accounted for, gaps are documented, no material gap remains, and a priced screening plan fits the available budget. Present the inventory and forecast to the owner. Flag any shortfall that arises only after adding the reserve for the CP1B cost decision. CP1A establishes coverage only.

**Pause** if important coverage is missing, the cost is unknown or the forecast exceeds the available budget. Report the gap and options. Do not silently narrow the search or raise the limits.

### CP1B

**Check whether another study answers the question · Price set after CP1A.** Require a CP1A pass, the owner's separate approval of the screening cost and permission to start CP1B. Confirm model versions, access, account limits and working call metering before the first call. Keep the [existing caps](../plan/GOAL.md) in force.

Freeze the model identifiers, screening instructions and decision categories before screening. Two models from different providers independently check each title and abstract retained in the CP1A inventory against all four criteria. Each records whether the criterion is met, absent or unclear. Preserve both decisions. For every disagreement, uncertain case or potential match, the researcher reads the full paper and cites evidence for the final classification. If a paper cannot be evaluated, keep it unresolved and pause. Count failed and repeated calls. Pause before exceeding an approved limit.

## Pass rule

**One study must meet all four criteria to stop for duplication.**

1. It uses real business records.
2. It compares at least three of GraphRAG, HippoRAG 2, LinearRAG, Wikontic and Lightfoot.
3. It reports keyword search as a standalone opponent.
4. It reports answer accuracy together with cost or consistency.

| Outcome | Decision |
|---|---|
| Stop | A full paper establishes all four. Cite the evidence and return to the owner under goal stop rule 6. |
| Pause | Coverage or evidence is incomplete, screening cannot finish within the approved amount, or a key interpretation could change the verdict. Resolve it before claiming a pass. |
| Change | A potentially stronger framework appears. Refer it to the owner and keep the locked five unchanged. |
| Go on | Screening and full-text checks are complete, no study meets all four and no issue above remains. Report that no qualifying study was found within the documented search. Submit checkpoint 2 for separate approval. |

## Evidence to retain

Keep the dated inventory, cost calculation, individual screening decisions, full-text evidence and call log in private project storage. Register paths and checksums in the [inventory](../work/DATA.md#results). Report only safe totals, citations, remaining limitations and the decision here. Refresh the search before checkpoints 6 and 10.

<!-- LOCK LINE: once the owner approves this page, nothing from "Question" down to this line may change. -->

## Result

- **CP1A** — Pending. No inventory or revised cost yet.
- **CP1B** — Pending. No screening verdict yet.

## Decision

Pending for both parts. After review, record the date, decision, reason and decision maker for each part without private approval text.

## Next

Remain on hold. Follow the [authorization sequence](../HANDOFF.md#next-step). A CP1A pass cannot start CP1B. A CP1B pass cannot start checkpoint 2.
