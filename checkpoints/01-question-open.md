# 1. Is our question still open?

**Rules approved and locked · December 29, 2026.** CP1A and CP1B are parts of one checkpoint. CP1A paused. CP1B has not started. Rule approval alone grants no permission to run or spend. See [owner decisions and limits](README.md#what-we-need-from-the-owner) and the [handoff](../HANDOFF.md#next-step).

## Question

Has another study already answered the business question in the [locked goal](../plan/GOAL.md)?

## Prediction

We expect the question to remain open. [SpecsQA](https://aclanthology.org/2026.findings-emnlp.1319.pdf) compared four of the five frameworks on real product pages and reported token use. It did not report a standalone keyword-search result. The search is incomplete.

## Test

### Search details for both parts

**Cutoff.** Include versions available to the public through December 28, 2026 UTC, the last full day before the start request. Record each version's first public date. Keep the 977 original records and their source links. Reconstruct the recorded query windows up to the cutoff. Run separate extensions for any earlier end dates and reconcile the intervals. Before collecting records, freeze a manifest of query strings, endpoints, date filters, track lists and exclusion codes. Log pagination, source totals and stable identifiers. Retain timestamped responses where permitted and checksum the evidence. Investigate changed historical counts separately from identifiable missing papers. Isolate later versions for the next refresh.

**Proceedings.** List the 2025 and 2026 editions of ACL, VLDB, ICLR, NeurIPS, KDD and WWW separately. Include every paper in every official proceedings track and associated archival workshop volume, regardless of title. Check short papers, Findings, industry, datasets and benchmarks, demos, companion volumes and workshops where present. For VLDB check the PVLDB volumes assigned to each edition and remaining conference tracks. Document non-paper exclusions, unavailable tracks and the reason for each gap.

**Screening units.** Map each source record to a screening ID or documented exclusion. Collapse exact duplicates by identifier and version. Link preprints and publications by explicit cross-reference or verified agreement in title, authors and experiment. Merge versions only when the task, records, systems, opponents and reported measures agree. Keep uncertain or materially different versions separate.

**Missing evidence.** Seek missing abstracts at the venue, publisher or author archive. If no abstract exists, retain a cited introduction from public full text for both providers and account for its length. A missing track, version, date, paper or abstract that could hide a qualifying comparison prevents a pass. Record the evidence for treating any gap as harmless. Pause if a potentially relevant case cannot be resolved.

**Screening in CP1B.** Absence requires affirmative evidence that a criterion fails. Silence means unclear. Both providers independently classify all four criteria. Read the full paper for any disagreement, unclear rating or potential match, even if both providers agree on uncertainty. Exclude without this reading only if the providers agree on all ratings, none is unclear and at least one criterion demonstrably fails. Preserve citations and escalate any interpretation that could change the outcome.

**Same comparison.** Require the named frameworks and standalone keyword search on the same real business task. Require answer accuracy plus measured monetary cost, comparable token usage or repeated-answer agreement. Count tokens only for matching workloads, processing stages, input and output coverage and tokenizer, reported separately by system. Describe them as resource use. A context limit, model price, retrieval recall or variation in average scores alone cannot establish the criterion. A qualifying study triggers owner review. It does not settle every buying question.

**Budget.** Price Claude Haiku 5.5 and an identified DeepSeek version at current rates. Separate build and screening assumptions. Estimate the worst-case reading hours if all papers require full-text review, access gaps, paid processing if any and retries. Follow the [cost instructions](README.md#money-and-time) with unrounded figures and replace the old screening line once. Show the existing cost reductions separately. Do not assume a cut. A base total over $50 or unknown cost pauses 1A. If only the 15% reserve takes the forecast above $50, report coverage separately and refer that shortfall to the owner before 1B. No spending follows automatically.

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

- **CP1A · December 30, 2026 UTC.** The [inventory and cost report](../work/search/cp1a/README.md) covers all 977 earlier rows and checks both years for all six venues. It retains 53,436 candidate versions and unresolved entries. 1,507 lack usable text. The 2026 NeurIPS proceedings, workshop coverage, earlier OpenAlex ranks and many first public dates remain unverified. No novelty finding.
- **Cost.** The inventory cost $0. Screening alone is estimated at $18.22. The middle forecast for 1–5 is $59.99 before reserve and $68.99 with 15% reserve. No cost reductions were applied. Paid full-text access needs are unknown.
- **CP1B** remains unstarted. No eligibility decisions or research model calls.

## Decision

**Pause · December 30, 2026 UTC.** The researcher applied the approved CP1A rule. Passing requires an accounted-for search with no material gap and a priced screening plan within the practice budget for 1–5. A qualifying paper could be missing. The base estimate also exceeds the $50 limit for 1–5. Either issue prevents a pass. The duplication test remains open.

## Next

Return the gaps and options to the owner. Keep scope and limits fixed. [Further work](../HANDOFF.md#next-step) requires a separate decision. Screening requires a 1A pass, price approval, explicit start permission and verified provider and cost controls. No later checkpoint starts automatically.
