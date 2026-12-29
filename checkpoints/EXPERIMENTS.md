# Planned experiments

**Reading only.** All ten pages are on hold. [Order, estimated cost, caps, time and owner actions](README.md) apply to each entry. Read the linked **test** and **decision rules** together with the [locked goal](../plan/GOAL.md), especially its seven stop rules. These summaries carry no independent authority. [Open decisions](../plan/PENDING.md) have no effect until approved.

## Shared design

- **Before any work.** Follow [the handoff](../HANDOFF.md#next-step) and [rules](../AGENTS.md#at-every-checkpoint). Once authorized, use the [design steps](../plan/DESIGN.md#steps), [fixed versions](../plan/DESIGN.md#fixed-versions) and [scoring sheet](../plan/scoring.md). A stop returns the decision to the owner. A new study answering the question or a necessary change to the goal also stops the work.
- **Records.** The [private inventory](../work/DATA.md#start-here-the-curated-data-set) lists `dataset/records.jsonl` with 2,717 short Trafford Council records. The 1,242 practice records are a subset. Keep the 190 records in `dataset/update_records.jsonl` from other suppliers for the update only. Systems receive only `id` and `text`. SQL uses the same fields as tables. Never pass the private company links or answers to a tested system.
- **Questions.** Follow the [fixed mix and proofs](../plan/PLAN.md#3-the-test). Separate practice and hidden questions by supplier. A supplier can appear in at most two hidden questions. Exclude untrusted company matches from linked questions and disclose this selection. The practice set must work on both record sizes. The hidden questions stay inaccessible to tuners and the in-house designer. The separate writer and independent validators handle the protected material. The owner privately checks 20 risky answers after 3. Tuners receive only counts from the hidden validation.
- **Comparisons.** Use equal tuning allowances, the same ordered inputs and the [one-pass modes](../plan/scoring.md#settings-the-same-for-all) until the agent test. Route calls through the counter, including retries. Turn off saved replies. The [practice cut](../plan/PLAN.md#6-stages-cost-and-time) reduces tuning from ten to five tries and asks each practice question once. The [cost worksheet](../work/numbers/cost.txt) prices 30 questions per tuning setting. This is an estimate, distinct from scoring all 60.
- **Outputs for every page.** After an authorized run, its own **Result** and **Decision** sections hold the public-safe outcome, date, reason and decision maker. Record every attempt, including failures, in [the run log](../log/runs.md) without protected content. Follow [the review and handoff steps](../AGENTS.md#at-every-checkpoint). Keep full evidence in private storage. [File schemas](../plan/DESIGN.md#files) give planned names, including `questions.jsonl`, `answers.jsonl`, `graph_things.jsonl`, `graph_links.jsonl` and `calls.jsonl`. Their run directories and other unnamed output paths are unspecified. Register actual locations and checksums in [the inventory](../work/DATA.md#results) when available.

## Search coverage

**1 · S1 · [Test](01-question-open.md#test) · [Decision rules](01-question-open.md#pass-rule) · [Output](01-question-open.md#result)**

- **CP1A — Inventory.** Follow the [entry checks](../HANDOFF.md#next-step). Use the [original titles](../work/search/frameworks/all_titles.csv), [search record](../paper/12-frameworks.md#1-search-record) and proceedings specified on [page 1](01-question-open.md#test). Prior private files are `raw_search/seen.json` and `raw_search/oa.json`. Reconcile all pages, duplicates, versions and missing abstracts. Deliver dated source counts, a unique inventory, gaps and a [revised cost forecast](README.md#money-and-time). No model calls or train/test split.
- **CP1B — Screening.** After a 1A pass and separate cost and start approval, use two independent model providers for every eligible title and abstract. Read disagreements and potential matches in full. Keep the per-paper evidence and costs private. Record the safe summary, framework counts and [four-part decision](01-question-open.md#pass-rule). Return incomplete evidence or a stronger candidate to the owner. Only a completed pass brings checkpoint 2 up for review.

Check [remaining specifications](../plan/PENDING.md#p1-search-coverage) before locking. Refresh the search before 6 and 10.

## Questions and scoring

**2 · S2–S4 · [Test](02-questions-and-scoring.md#test) · [Decision rules](02-questions-and-scoring.md#pass-rule) · [Output](02-questions-and-scoring.md#result)**

Can the questions and scoring be trusted after 1B passes? Check access, masking and licences, review names by hand and freeze the records with checksums. After the owner removes unrealistic examples, a separate writer prepares all 60 practice and 200 hidden questions with proofs before any answers. They include 24 and 95 linked questions respectively. Prepare two alternative wordings for 60 hidden questions and a separate 100-question email sample.

Check that no single record suffices. Remove each required record in turn for three tries per linked question. Test answerable questions without records too. Replace items still answered correctly in two of three tries. The [no-record count needs resolution](../plan/PENDING.md#p2-no-record-trials). Rewrite the recipe if more than a quarter fail the linked omission check.

A key-blind helper verifies all 200 answers from sources. Require at most 2% errors. Below 150 provable hidden questions, fewer than 50 linked suppliers or over 2% errors after one whole-key repair means stop. The floor does not reduce the required 200. The owner checks 20 risky answers after 3 passes. One error triggers full rechecking.

Require all 30 hand-made scoring cases correct. In 1,000 draws on 200 questions at the middle noise assumption, allow ≤1% false wins for an equal pair and require ≥95% detection of a 20-point lead. Freeze scoring before practice. Keep the question file, proofs and checks private.

## Room to improve

**3 · S4–S6 · [Test](03-room-to-win.md#test) · [Decision rules](03-room-to-win.md#pass-rule) · [Output](03-room-to-win.md#result)**

After 2's pre-practice checks, can graphs improve on the controls? Only the opponents run. Tune keyword search, combined search and SQL. Use the same 60 practice questions on the small and full sets. Include no records and the correct records supplied directly. Record settings at five and ten tries. If 4 cuts tuning, rescore affected settings at five for parity.

On the full set require ≥85% with correct records, allowing one repair, and ≤90% each for the stronger search and SQL. Otherwise stop for the owner's decision on a harder test. The 24 linked practice questions are descriptive only. Save private answers, call counts, settings and the selected search baseline. Complete the deferred audit in 2 after a pass.

## Framework checks

**4 · S5 · [Test](04-frameworks-work.md#test) · [Decision rules](04-frameworks-work.md#pass-rule) · [Output](04-frameworks-work.md#result)**

Do the frameworks run correctly after the control check in 3? Use 200 synthetic texts. Keyword and combined search, each with GraphRAG's text allowance, must each miss at least half the linked questions. Allow up to five repairs using separate questions. On 30 fresh questions require ≥15/20 linked and ≥8/10 single-record answers, ≥15/20 planted paths recovered and ingestion of ten additional texts. Measure cost and speed on 30 real records and ten questions.

Keep weak runners after independent setup review. If setup was wrong, fix it and retest on 30 new questions. An unsupported update costs a full rebuild. Only unusable or excessively slow frameworks qualify for [reserves and the eight-hour fallback](../plan/PLAN.md#2-the-five-frameworks-and-how-we-picked-them). Stop if fewer than five run after reserves or the $50 practice cap would still fail after cuts. Save adapter versions, paths, update behavior, repairs, timings and call costs.

## Practice forecast

**5 · S6 · [Test](05-worth-its-price.md#test) · [Decision rules](05-worth-its-price.md#pass-rule) · [Output](05-worth-its-price.md#result)**

After 4 and the [owner decision before locking 5](../plan/PENDING.md#p3-detectable-lead), is the main comparison worth its price? Use the small set, the same 60 questions, equal tuning and the opponents from 3. Compare practice builds and questions for variation, cost and hours. The estimate assumes one build each for GraphRAG and Wikontic, two for others. Apply [scoring on limited builds](../plan/scoring.md#ranges).

Require all five runners, a forecast including 15% reserve ≤$250 and a smallest provable lead on all 200 of ≤10 points for systems built three times. Above 10 through 13, continue with a prominent warning. There is no approved extra stop above 13. If over budget, reduce GraphRAG to two builds, then drop emails. Stop if still over $250. Respect the [stage caps](README.md#money-and-time). Save the forecast, measured variation, cuts and short owner report. Practice scores are never main results.

## Main comparison

**6 · S7–S8 · [Test](06-graphs-or-search.md#test) · [Decision rules](06-graphs-or-search.md#pass-rule) · [Output](06-graphs-or-search.md#result)**

After 5 and the search refresh, does a graph beat plain search? Tag the settings and [in-house design](../plan/PLAN.md#4-our-own-framework), name the stronger full-set practice search, define the graph-off controls for 7 and decide any extra Wikontic builds on cost alone before scores are visible. Keep any one dated prediction update alongside the original.

Open the hidden questions once for the main comparison on the full records. Plan three answers per build and three builds per framework, subject to budget cuts and likely one Wikontic build. Opponents have three answers. Conceal names until a fresh checker confirms completeness. Include equal-text search, two extra wordings of 60 questions and one 190-record update. These checks do not enlarge the primary sample.

Apply the [locked verdict table in order](../plan/GOAL.md) separately against plain search and SQL, on all 200 and on the 95 linked. Better or worse needs at least five points in that direction with the entire widened 95% range on that side of zero. Otherwise a lead under five with the 90% upper bound below ten means no big gain. Anything else is inconclusive. Every verdict is valid. Compare SQL with search separately. A graph needs three builds for a consistency score. Plain search and SQL use one set of three answers each.

If a system lacks >2% of answers, retry only failed calls once. Remaining failures count as wrong. Stop at exhausted funds. For answer-key errors, [the goal's one-repair rule governs](../plan/PENDING.md#p4-key-errors). Keep private answers, graph exports, evidence and call logs. Report ranges, [hops](../plan/scoring.md#hops), [consistency](../plan/scoring.md#consistency), [costs](../plan/scoring.md#cost) and a short owner update.

## Explaining results

**7 · S8 · [Test](07-why.md#test) · [Decision rules](07-why.md#pass-rule) · [Output](07-why.md#result)**

Using 6, where did answers go wrong? For every error report the shares lost during graph construction, retrieval and answering. Do not declare a main cause. Only if a graph beat plain search, compare the best winner with itself on the full winning set (200 or 95), graph step on and off, with equal text. Specify that switch per framework before 6.

A graph contribution needs ≥5 points and a wholly positive 95% range. Otherwise report unproven or untestable and explain that better search could account for the gain. Save paired answers and the three shares. No local stop and no change to 6's verdict.

## Second maker and emails

**8 · S9 · [Test](08-second-maker.md#test) · [Decision rules](08-second-maker.md#pass-rule) · [Output](08-second-maker.md#result)**

After 7, do 6's gaps persist? DeepSeek would rebuild the cheaper graphs and answer on the existing Claude graphs for GraphRAG and Wikontic. Check the original gaps against plain search and SQL for all 200 questions and the 95 linked subset. The [cost model](../work/numbers/cost.py) prices one answer per question for each graph, keyword search, combined search, SQL and no records. It omits the supplied-record ceiling for this step. Confirm a better or worse verdict at ≥half the original gap in the same direction. Confirm no big gain if the new gap stays under five. Label answering-only confirmation or failed confirmation alongside the verdict.

Unless cut, separately compare with plain search on 100 balanced questions from the [353 synthetic emails](../work/DATA.md#data-from-others), using `dataset/emails/documents.jsonl` and the selected sample from `dataset/emails/questions.jsonl`. Treat this as a hint. The in-house method can only be called promising, pending outside testing, if it beats all five and search on the council records and stays ahead of search on emails without alteration. No emails means no in-house verdict. Save separate answers, costs and confirmation labels. No local stop.

## Agent comparison

**9 · S10 · [Test](09-ai-agent.md#test) · [Decision rules](09-ai-agent.md#pass-rule) · [Output](09-ai-agent.md#result)**

After 8, using 6's finished graphs, does a step-by-step [agent](../plan/PLAN.md#5-the-extra-an-ai-agent-on-a-graph-or-on-plain-search) benefit? Compare the same agent on plain search first and then each graph. Its tools find, list neighbours, read records and answer. Give it 80 answerable hidden questions, all 30 hidden questions without an answer and ten additional unanswerable questions. Use three tries per question.

A win requires ≥5 points and a wholly positive widened range. The roughly 12-point forecast is an estimate. [Selection and interval details](../plan/PENDING.md#p6-agent-comparison) remain open. Reduce repetitions if the forecast exceeds $16. Stop when $16 is used. Keep private answers, paths, actions and calls. Report accuracy, unsupported answers, wasted moves and repeated paths in two pages.

## Report check

**10 · S11 · [Test](10-claims.md#test) · [Decision rules](10-claims.md#pass-rule) · [Output](10-claims.md#result)**

After 9 and the renewed search, can a buyer rely on the report? Use all authorized outputs, with no new trial or split. A fresh agent with private access recomputes every number from the raw answers and scoring program. Two new critics, a manager and a data engineer, compare the advice to the locked verdicts.

Require exact numerical agreement, claims within the rules and both critics willing to act. Cut excess claims. Stop on an irreproducible main number. The [report](../plan/PLAN.md#7-the-report) includes stand-alone buying advice, limitations and Claude's actual role. Keep review materials private. The owner approves the text. No manuscript transfer or publication without separate permission.

[Return to costs and owner gates](README.md) · [Open decisions and missing specifications](../plan/PENDING.md)
