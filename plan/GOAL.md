# Goal

**Version 2 · approved December 30, 2026.** The owner approved a targeted comparison for business readers and a Claude-first review of seven public abstracts up to $0.05 within practice. The [original goal](GOAL-v1.md), [approved plan](PLAN.md) and [paused first review](../checkpoints/01-question-open.md) remain historical records. This amendment replaces only the literature coverage, screening and duplication requirements in those texts. Use the [current checkpoint](../checkpoints/01-targeted-review.md) and [handoff](../HANDOFF.md#next-step). No other verdict, sample, control or cap changes.

The owner's authorization covers routine work within Phases 1 and 2, subject to locked tests, reviews, owner audits and mandatory decisions. The side test on ontologies and additional frontier models require separate decisions. Keep the second provider deferred until separately cleared.

**Question.** A knowledge graph is a map of things (firms, contracts, payments) and the links between them. Of five ready-made ways to build one from messy business records and answer questions from it, which gives the most right answers for the money, reaches the right record in the fewest hops (steps from one thing to the next), and gives the same answer every time? Is any of them worth it over plain search or a normal database? A reader should know at the end whether any is worth it, what it costs and when not to bother, with hints on which one to pick for which situation.

**Audience.** Business: a manager who decides whether to pay, and the data engineer who must build it. Useful and right matters more than new.

**Scope.**
- A documented, targeted review of the five framework papers and implementations, SpecsQA and BM25 Wins at Scale. Cite overlaps and limitations and flag missing procurement evidence. Make no claim of an exhaustive search or priority.
- A fair test of five: GraphRAG, HippoRAG 2, LinearRAG, Wikontic, Lightfoot. Reserves: LightRAG, RAGU.
- Opponents: keyword search; combined search (keywords plus meaning, best hits sorted again); a database with SQL; no records; the right records handed over.
- At the end, one framework of our own, frozen before the hidden questions open.
- Real, public, messy records about Trafford Council's suppliers: short records, mostly from tables, plus notices with free text. 200 hidden questions, 95 of them linked (facts from two to four records). A look at 353 made-up e-mails as a separate hint.
- The approved extra: one AI agent (a helper that searches step by step) on the graphs against the same agent on plain search. It starts only after the main test.

**Measures.** Right answers. Cost (build, update, 1,000 questions, and from how many questions a month it pays off). Found within the needed hops, and right evidence reached. Same answer 3 times, dependable (right 3 times), same but wrong. The exact rules stand in the scoring sheet (plan/scoring.md). It is frozen after a test on 30 hand-made cases, before the practice round.

**Verdict rules, fixed before any run.** A **gap** is a difference in right answers, in points out of 100. Each framework gets four verdicts by the same rules: against plain search and against the database, each on all 200 questions and on the 95 linked ones.

| Verdict | Rule, checked in this order |
|---|---|
| Better | At least 5 ahead, and the whole 95% range above zero, widened because ten comparisons are made against each opponent (five frameworks, two question sets) |
| Worse | At least 5 behind, and the whole widened range below zero |
| No big gain | Less than 5 ahead, and the top of the 90% range under 10. A gain of 10 or more is very unlikely. **A gain of 5 to 9 is not ruled out** |
| Cannot tell | Anything else |

In practice, "better" and "worse" take a measured gap of about 10, or about 14 on the 95 linked questions.

**What page 2 of the report says about each framework**

| Against plain search | Then we write |
|---|---|
| Better on all 200 | "Beats plain search", with its verdict on the linked ones beside it, and the number of questions a month from which it pays off |
| Better only on the linked ones | "Beats plain search when facts must be linked", and how it does on the rest |
| Worse on all 200, not better on the linked ones | "Worse than plain search. Do not use it for records like these" |
| No big gain on all 200, and no big gain or worse on the linked ones | "Do not bother". Only if one of the two 90% ranges (all 200, or linked) still reaches a gain of 5, we add: "unless you ask very many questions". A gain of 5 to 9 pays off only above about 1,500 to 2,700 a month with 10 days of set-up (740 to 5,300 for 5 to 20 days) |
| Anything else | Both halves as they are, for example "no big gain overall, cannot tell for linked questions", with the ranges |

**The database gets its own sentence.** It never turns a no into a yes.

| If the graph beats plain search, and on the same questions it does this against the database | We add |
|---|---|
| Better | "It also beats a normal database" |
| Worse or no big gain | "But if your records are in a database, use that instead" |
| Cannot tell | "If your records are in a database, we cannot tell whether a graph helps" |

If the graph does not beat plain search, we only state the result: "Against a normal database: better, worse, no big gain or cannot tell."

- We also compare the database with plain search by the same rules. If the graphs lose, that is the choice you need.
- **Which of the five?** "Pick X" if X is better than the other four. "The choice hardly matters" if all gaps are under 5 and all 90% ranges stay inside 10. Otherwise we show who is still in the race, and the cheapest of them.
- **Which is steadier?** Only for frameworks built 3 times. The same "better" rule, on "same answer", and only if "dependable" is not lower. Otherwise a system that always says "I don't know" would win.
- **Does it hold with another AI maker?** DeepSeek builds the cheap graphs itself, and answers from Claude's graphs for GraphRAG and Wikontic. "Better" or "worse" is confirmed if DeepSeek shows at least half the gap; "no big gain" if its gap stays under 5. We write "confirmed", "confirmed for answering only" or "not confirmed".
- If all five are worse or show no big gain, on both sets, the headline is: **do not bother with a graph for records like these.**
- "Plain search" is the better of keyword search and combined search on the full set in the practice round, named before the hidden questions open. All answer in one pass.
- If the e-mail test is cut, our own framework gets no verdict.
- Our own framework can earn only "promising, needs an outside test": better than all five and than plain search here, and ahead of plain search on the made-up e-mails without any change.

**Success.** Each framework gets a verdict, or an honest "cannot tell" with its range; every number can be made again from the repository; two fresh AI critics (manager, data engineer) would act on the report.

**Stop and ask the owner if**
1. handed the right records, the AI still gets under 85% right in practice, even after one repair;
2. plain search or the database already gets over 90% right in practice: that would itself be the answer, and the owner decides if a harder test is worth paying for;
3. more than 2% of the 200 hidden answers are wrong at the source, even after one repair of the whole key;
4. we cannot prove 150 hidden questions, or the linked ones rest on fewer than 50 suppliers;
5. the forecast passes $250 after the cuts listed in the plan (plan/PLAN.md, section 6);
6. a material evidence gap prevents a fair comparison. Prior work answering the same question is welcome as a replication target.
7. the work can go on only by changing this goal.

**Budget.** At most $250 for paid model calls: $50 practice, $200 main test and cross-checks. The main test starts only if its forecast fits after those cuts. Agent test: at most $16 more, approved. Rented machines (Runpod): $0. No model training.

**Limits.** No employer or client data. Licences written down. No vendor claim stands as a finding. Claude's role is stated. Thresholds never move.

**Wait for the owner's yes:** renting or spending more, publishing, making anything public, contacting people, pushing to main or merging, accepting terms or opening accounts, deleting what cannot be made again.
