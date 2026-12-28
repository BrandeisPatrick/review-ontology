# PROPOSED goal (not locked; becomes GOAL.md only after the owner approves it in their own words)

**Question.** Which ready-made ontologies are the most efficient, and which ones help a business get right answers out of messy data? As far as the evidence allows, a reader should know at the end which one to pick for which situation, what it costs, and when not to bother.

An ontology is the agreed list of things and relations (customer, contract, "belongs to") that a knowledge graph is built on.

**Audience.** Business: a manager who decides whether to pay, and the data engineer who must build it. Useful and right matters more than new.

**Scope.**
- Part 1: a systematic review of ready-made ontologies that pass five written rules, and of measured evidence on their effect, cost and upkeep.
- Part 2: a fair test of three ready-made ontologies (schema.org, gist, FIBO), plus, if the money allows, a specialist (ePO) on public purchasing data only, against three baselines: raw tables; clean tables with a plain data dictionary; a small home-made ontology.
- Only public data, or data made up for the test. Results on real mess and on added mess are shown apart.

**Main measure (core business value).** Share of business questions answered right in six question families, each family counting the same. A question type is scored only if, after perfect cleaning, two sensible maps of the same data could still give different answers; the others are dropped. A control group of 12 plain types is asked as well. The gain over all types, control included, is always printed beside the verdict and used for payback.

**Efficient** means: no other option gives at least as many right answers at a lower one-year cost. One-year cost = building + answering 1,000 questions a month + repairing the map after one upgrade + a person's check of the map. AI cost is measured; the person's check is an estimate. We always show the cost with and without it.

**Verdict rules, fixed before any run.**

A **gap** is a difference in right answers, in points out of 100. The **95% range** is where the true gap very probably lies; the 90% range is a little narrower. **Ahead** means: best estimate 5 points or more, and the whole 95% range above zero, corrected because several ontologies are compared.

| Question | Verdict | Rule |
|---|---|---|
| A. Which ready-made ontology? | Pick X | X is ahead of both other ready-made ontologies and of clean tables |
| | X leads, but skip it | X is ahead of both others, and X itself meets the "not worth it" limits in B |
| | X leads, worth not proven | X is ahead of both others, and neither of the two rows above applies |
| | The choice hardly matters | All three gaps have a best estimate under 5 points and a 90% range inside 10 points |
| | Cannot tell | Anything else |
| B. Is a ready-made ontology worth it? | Worth it | At least one is ahead of clean tables with a data dictionary. We name each one that is |
| | Not worth it when used this way | For all three, best estimate under 5 points and top of the 90% range under 10 |
| | Cannot tell | Anything else |
| C. Ready-made or your own? | Take the one that is ahead | The best ready-made one against the small home-made one, same meaning of "ahead" |
| | Choose on cost | Best estimate under 5 points and 90% range inside 10 points |
| | Cannot tell | Anything else; the costs are shown beside it |
| D. The purchasing specialist (ePO) | Side finding only | Judged on the public purchasing questions; never changes A, B or C |
| E. One situation, such as spend | A likely pick | In that family alone, one is ahead of both other ready-made ontologies and of clean tables. Marked "likely", never "proven" |
| | No evidence of a difference | Anything else: start with the cheapest one that has the terms you need |
| F. Does the second model confirm it? | Confirmed | For a pick or "worth it": the same ontology comes out ahead in the best estimates. For "hardly matters": no gap reaches 10 points in its best estimates. For "not worth it": no gain reaches 5 points |
| | Not confirmed | Anything else. The second model's numbers are always printed beside the verdict |

If A says the choice hardly matters, but B holds only for some ontologies, we name the cheapest of those. **Cheapest** always means the lowest one-year cost with a person's check included. Every verdict is printed with its range. The headline uses all scored question types. If the result on real mess alone points the other way, we print "not firm".

**Success.** Verdicts A and B come out firm, or an honest "cannot tell" with the range shown; every number can be made again from the repository; two fresh critics (manager, data engineer) would act on the report.

**Stop and ask the owner if**
1. in the practice round clean tables already get over 90% right, or every set-up gets under 20%, after one repair of question difficulty;
2. a separate AI helper finds more than 3 wrong answers among 150 that it traces to the source rows, even after one repair of the whole key;
3. fewer than 80 question types can be scored, or fewer than 10 in any family;
4. the forecast passes the budget after the fixed cuts;
5. a new study already answers the question;
6. the work can go on only by changing this goal.

**Budget.** At most $250 for paid model calls: $40 practice, $150 main test, $60 second model and graph check. Runpod share: $0. No model training.

**Limits.** No employer or client data. Licences written down. No vendor claim stands as a finding. Claude's role is stated. Thresholds never move.

**Wait for the owner's yes:** renting or spending more, publishing, making anything public, contacting people, pushing to main or merging, accepting terms or opening accounts, deleting what cannot be made again.
