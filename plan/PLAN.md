# Which knowledge graph framework is worth it for messy business records?

Plan for a review and a side-by-side test. Written December 28, 2026. **Approved by the owner on December 28, 2026, not started.** Nothing has been run or spent. The sample questions stay private until the test is finished, so that no tested model can have seen them.

# Page one

**Question.** A knowledge graph is a map of things (firms, contracts, payments) and the links between them. Of five ready-made ways to build one and answer questions from it, which gives the most right answers for the money, and the same answer every time? Does any beat plain search?

**What we do.** Test GraphRAG, HippoRAG 2, LinearRAG, Wikontic and Lightfoot, picked from 87 published ones. They race against plain search (keywords and meaning, no graph) and a normal database. At the end we test a design of our own, where we are not neutral.

**Data.** 2,717 real public records about one UK council's suppliers: mostly short records from tables, plus public tender notices in sentences. 200 hidden test questions; 95 of them need facts from two to four records. 60 more for practice.

**Methods.** Same records, same AI model and same number of tuning tries for all. Each graph is built 3 times (Wikontic, hard to price, probably once) and asked 3 times. Claude, Anthropic's AI model, builds and answers; a program scores. DeepSeek, from another maker, checks the result once.

**Budget.** At most $250 for AI calls: $50 for practice, $200 for the rest; about $20 of it as DeepSeek credit. We expect $190 to $215, but it could need up to $400: then we make the cuts listed below, or stop and ask. Your time: about 30 minutes.

**Target.** For each one: better than plain search, worse, no big gain, or cannot tell, plus hints on which suits which situation. We can only prove gaps of about 10 right answers in 100 or more. "Cannot tell" is a likely answer, and one clear winner is unlikely.



---

# 1. What is known, and what is still open

- **Plain search is a strong opponent.** In a July 2026 test on made-up company files, simple keyword search beat all four graph frameworks (2607.26497). Three of our five were in it and lost by 8 to 29 points on the smallest set of files. The other two, Wikontic and Lightfoot, were not.

<!--fig:bm25-->

- **The closest study** compared GraphRAG, LinearRAG, HippoRAG 2, Wikontic and others on 2,162 real Samsung shop pages, with 117 questions (2605.27164). Samsung's own mix of two graphs won. One opponent wrote SQL, but there was no keyword search. It averaged five builds and counted cost in word pieces, but we found no result on hops, consistency or money in it.
- **How big are the gaps?** The better graph frameworks often differ by 0 to 5 right answers in 100; weak ones can fall 20 behind. Two builds from the same text can share only about half of their links.
- **What we add:** we found no earlier study that compares several graph frameworks on real business records and reports right answers, cost, hops and consistency together. Each part alone has been done. We search again just before the report goes out.

# 2. The five frameworks, and how we picked them

We searched arXiv and OpenAlex on December 27: 977 different records, 584 of them from June 2026 or later. We read 312 titles and about 100 abstracts, and kept 87 frameworks. A simple program set the other 665 aside, because their titles do not start with a framework's name. That rule can miss good ones, so we read about 250 of them too, and found no better candidate. The rest follow after your yes. 51 of the 87 first appeared in the last 18 months.

<!--fig:funnel-->

**The rules:** each builds a graph and answers from it with an AI model; has open code that a business may use; installs here; can work with Claude and with another maker's model; and works differently from the others. We took three from the last 14 months, the best-known name in business, and the strongest graph in the July test.

| Framework | First paper | How it works | Fixed ontology? | Licence |
|---|---|---|---|---|
| GraphRAG, Microsoft (2404.16130) | April 2024 | AI pulls out things and links, then writes summaries of groups. Best known in business | No | MIT |
| HippoRAG 2 (2502.14802) | February 2025 | AI pulls out facts; the search spreads through the graph from the best matches. Strongest graph in the July test | No | MIT |
| LinearRAG (2510.10114) | October 2025 | Finds names with a small free tool, not a large AI model, so building costs almost nothing. Its links have no names | No | GPL-3.0 |
| Wikontic (2512.00590) | November 2025 | AI pulls out facts and fits them to a fixed list of types from Wikidata | **Yes** | MIT |
| Lightfoot (2611.11010) | November 2026 | One AI call per text, then fixed rules only. Newest; one author, no outside test yet | No | MIT |

- An **ontology** is an agreed list of things and relations, such as customer, contract and "belongs to". Only Wikontic brings one. GraphRAG, HippoRAG 2 and Lightfoot let the AI name things as it goes; LinearRAG names no links at all.
- **Reserves:** LightRAG (2410.05779), the name we saw most often in recent papers, but weak in several outside tests; and RAGU (2607.11683). If a framework does not run after five separate repairs, a reserve takes its place before the hidden questions are opened. We report the failure, because a business would meet it too.
- **Wikontic is the most likely to be too slow.** Its own faster version speeds up work inside one text, and our texts are short, so that may not help much. If one build takes over 8 hours, we do what Samsung's team did: build in parts and join them, and call it "modified Wikontic". We expect to need this. Only if that fails too does RAGU replace it.
- **After your word to start** we finish the search: three search strings that failed, 401 more hits we have not collected yet, and conference lists. Two AI models screen each record; what stays unclear is kept in. If a clearly better candidate appears, we tell you before the main test.

# 3. The test

**The records.** 2,717 short texts, about 621,000 tokens (word pieces). They join eight public sources: Trafford Council's contracts register, two notice sites, yearly payment summaries, company records, slavery-statement entries, reports on late payment, and ownership records. Most come from tables. The notices, the only real prose, are about a quarter of the text. So the results speak for **short records like these, not for long documents or e-mails.**

**How messy are they?** 367 companies appear in two or more sources. 44 are spelled the same everywhere, 275 differ in small things such as "Ltd", and 48 go by really different names. Dates and amounts come in several formats, some fields are empty, and pound signs are broken in two files. All of this stays in. We take out only official company numbers and personal details.

**What a hop is.** One hop is one step from a real thing to another, such as contract to supplier. Reading a value or a text costs nothing. If the graph misses that two spellings are one firm, the way is cut.

<!--fig:hop-->

**The questions.** All answers are fixed and proven before any system runs.

| Kind | Practice | Hidden | Example |
|---|---|---|---|
| One record, from a field | 8 | 25 | When does this contract end? |
| One notice, from free text | 10 | 30 | How many homes will be built on this site? |
| **Linked:** two records | 16 | 65 | What did we pay the supplier of this contract last year? |
| **Linked:** three or four records | 8 | 30 | Which of these three suppliers pays its own bills slowest? |
| A list or a total | 8 | 20 | Which contracts end in the next six months? |
| Not in the data | 10 | 30 | The only right answer is "not in the data" |

The 95 **linked** questions are what graphs are sold for. They get their own verdict, so that one average cannot hide them.

- **Proof:** answers from tables come from a program that uses the official company numbers. Answers from free text must stand in the notice, word for word or as a sum we write down ("5+3+2 years"). For each question with no answer, a program and a helper search all records first. A separate AI helper then answers all 200 from the sources without seeing our key; every difference is settled at the source. You check 20.
- No supplier appears in both practice and hidden questions, and none in more than two hidden ones. Counting contracts and notices, 176 suppliers are already matched by company number and can carry a two-record question; 59 can carry a longer one. That is enough. Suppliers we cannot match are left out of linked questions, which also leaves out some of the hardest names.
- GraphRAG was made for overview questions such as "what are the main themes?". We ask none, because they have no provable answer. We say so beside its result.
- Most questions need 0 to 2 hops. Chains of 3 or more are rare in these records, and we will say so.
- About half of the questions describe a contract instead of quoting its title, because staff rarely know the title, and exact titles favour keyword search. 60 hidden questions are asked again in two other wordings.
- **A look at e-mails:** 100 questions on the smallest firm in CorporateBench (2608.27391, Apache 2.0): 353 made-up company e-mails. This is a separate hint, against plain search only. We balance the sample, because in some sets most right answers are "0" or "none".

**The opponents**

| Opponent | Why |
|---|---|
| Keyword search | Beat every graph in the July test |
| Keyword plus meaning search, best hits sorted again | What a good company search uses |
| A normal database: the AI writes the query (SQL) | These records come mostly from tables, so a business would try this first. It also holds the notice texts and can search them |
| No records at all | Shows what the AI already knows |
| The right records handed over | The ceiling: shows whether the AI or the search is the weak part |

All systems, graphs and opponents, answer in **one go**. An AI agent that searches many times is a different kind of tool, so it gets its own race (section 5). The better of the two searches on the full set in practice is named "plain search" and fixed before the hidden questions open.

**What we measure.** The exact rules stand in a one-page scoring sheet, fixed with this plan.

| Measure | In plain words |
|---|---|
| **Right answers** | Share of the 200 questions answered right, average of all tries. We also print the share of wrong answers and of "I don't know", because a false answer hurts more |
| **Cost** | One build, one update, 1,000 questions; and from how many questions a month it pays off |
| **Found within the needed hops** | Share of questions where the graph links the thing asked about to the right record in no more hops than the source data needs. A missing record counts as "never found". Graphs only; mainly for the engineer |
| **Right evidence reached** | Share of questions where the needed facts were in what the AI was given |
| **Same answer** | Share of questions with the same answer 3 times, each from a freshly built graph |
| **Dependable** | Right all 3 times. We also print "same but wrong" |

**When does it pay off?** We count a right answer as worth $5: ten minutes of a person who looks it up at $30 an hour. We cannot measure an engineer's set-up time, so we show the result for 5, 10 and 20 days more than plain search needs, at $800 a day. Example: with 10 more right answers in 100 and 10 days of set-up, a graph earns back its first year from about 1,300 questions a month. If the gain is measured as 10 give or take 7, that number lies between about 800 and 4,400, so we always print the range. All of these are our assumptions, and you can change them. The sum leaves out the harm of a false answer and the staff who keep the graph running. We also have no measure for the work of setting up the database, and say so.

**Rules for a fair race**

1. Same texts, one record per text, as plain "field: value" lines, in the same order. The database gets the same fields as tables.
2. Same AI model (Claude Haiku 5.5) for building and answering, at its lowest thinking level, through one gateway that counts every call. Same last instruction: a short answer, or "not in the data".
3. One open model for meaning search, run on this machine, for all that allow it.
4. Each system, plain search and ours included, starts from the maker's settings and may try at most ten changes to how it searches, on practice questions. The search mode of each framework is fixed in the scoring sheet: always one pass, no loops.
5. All systems practise on the same smaller set of 1,242 records. The opponents then answer the practice questions once more on the full set, so that we see early if the test is too easy. Every practice question can be answered in both.
6. Saved AI replies are cleared before each repeat. Otherwise the same answer comes back by itself and looks like perfect consistency.
7. Plain search is also shown with as much text as the graphs use.
8. All systems, ours included, are frozen before the hidden questions are opened, once.

**The verdicts, fixed now.** A **gap** is a difference in right answers, in points out of 100. Each framework gets four verdicts by the same rules: against plain search and against the database, each on all 200 questions and on the 95 linked ones.

<!--fig:verdict-->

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

**Can these questions show it?** These odds rest on guessed noise. The practice round measures the noise. They assume three builds. With one build, a true gain of 10 points for Wikontic shows as "better" 44% of the time, not 55%.

| If a graph is truly | We say, on all 200 | Chance (range) |
|---|---|---|
| 20 points better | "better" | 100% (94 to 100%) |
| 15 points better | "better" | 94% (69 to 100%) |
| 10 points better | "better" | 55% (28 to 90%) |
| 5 points better | "better" | 10% (5 to 23%) |
| 5 points better | "no big gain" | **41% (28 to 50%)** |
| no better | "no big gain" | 88% (69 to 97%) |
| 8 points behind | "worse" | 33% (16 to 68%) |
| 15 points behind | "worse" | 94% (69 to 100%) |

On the 95 linked questions we see less: a true gain of 10 points shows as "better" 24% of the time, one of 20 points 91%.

| Odds of the advice itself | Chance (range) |
|---|---|
| A graph adds nothing, and we can say "do not bother" | 63% (42 to 87%) |
| All five add nothing, and we can say so for all five | **28% (11 to 63%)** |
| All five are 8 points behind, like the best graph in the July test, and we say "worse" or "do not bother" for all five | 91% (63 to 100%) |
| A graph is 5 points better, and we wrongly say "do not bother" | 21% (13 to 32%) |
| Nothing differs, and we wrongly call any graph "better" than plain search or the database | 5% |
| One graph is 10 points ahead of the other four, and we say "pick it" | 24% (6 to 73%) |
| All five are equal, and we say "the choice hardly matters" | 25% (1 to 73%) |
| A true 10-point "better" is confirmed by DeepSeek | 81% (65 to 94%) |

**In plain words:** we very likely spot a big gain or a big loss. If the graphs are about as good as plain search, we will often have to write "cannot tell" for some of them.

**Which one for which situation?** The guide on page 2 covers eight: one fact in one record; a fact in free text; facts that must be linked; lists and totals; a fact that is missing; one supplier under several names; the same answer every time; and the smallest budget. Only "linked" gets a real verdict. The others are marked as **hints**, because with 20 to 30 questions a gap is only known to about 17 to 21 points.

# 4. Our own framework

It comes last in the report, but it is frozen before the hidden questions open, so it cannot learn from them.

**Working idea, called "names first":**

1. Read plain fields with fixed rules. Use the AI only for free text.
2. Join the spellings of one company before linking anything. The AI looks only at unclear pairs.
3. Find a starting point with keyword and meaning search, then follow one or two links.
4. Answer from the original records, and say "not in the data" when they do not hold the answer.

**Why this:** names are the main mess here, plain search is strong, and few AI calls make it cheap. None of the steps is new by itself. The practice round may change the idea; the final version is written down before the main test.

**We are not neutral.** We design it, we know these records, and we also wrote the questions. So the best it can earn is "**promising, needs an outside test**". For that it must be better than all five and than plain search here, and also ahead of plain search on the e-mails without any change. If it fails, the report says so.

# 5. The extra: an AI agent on a graph, or on plain search

**Your question:** what do AI agents do when they are given a graph? We found 25 sources that measured this, 19 of them from 2026. They report wasted moves, loops, stopping too early, and agents that ignore the graph.

**What is known:** the July test put one agent on graphs from three frameworks, built from the same made-up files. The agent gained 22 to 30 points with LightRAG, at most 15 with HippoRAG 2 and nothing with GraphRAG. In a separate check there, an agent with keyword search beat both one-shot keyword search and an agent that reads the files. **What is open:** real records, made-up answers when the fact is missing, and wasted or repeated moves. We found no study that shows these for several frameworks side by side.

**The test:** one agent, four tools (find, list neighbours, read record, answer), on the graphs already built and on plain search. 120 questions, 3 tries each: 80 hidden ones with an answer, the 30 hidden ones without, and 10 more without, written in advance.

**Three findings a manager can use:**

1. Does the agent do better with a graph, or with plain search?
2. When the fact is missing, does it say so, or make something up?
3. How many moves does it waste, and does it take the same path twice?

**Cost:** $16 at most, and no time from you. If it proves dearer (our high estimate is $36), we ask each question fewer times. It can only prove gaps of about 12 points or more. **You approved it** on December 28. It fills two pages at the end: a check on real records, not a new discovery. We start it only after the main test. With several agents or planted false facts it becomes a paper of its own, and we would suggest that as a future study.

# 6. Stages, cost and time

| Stage | What | Expected | Limit | What you hold if we stop here |
|---|---|---|---|---|
| 1. Practice | Start check with 30 records each; tuning; 60 questions; small graphs, built twice (GraphRAG and Wikontic once); finish the search | $38 | $50 | The finished search, real prices, a first picture |
| 2. Main test | 200 hidden questions; 3 builds each, Wikontic once; one update | $125 | | The main result |
| 3. Cross-checks | DeepSeek; the made-up e-mails | $24 | $200 for stages 2 and 3 | The full report |
| **Total** | | **$187** ($215 with a reserve of 15%) | **$250** | |
| Two more Wikontic builds, if the money allows | Gives Wikontic a consistency score | $56 | inside the $250 | |
| Extra, approved | Agent on graphs and on plain search | $14 | $16 | |

- **How sure is this?** Nobody has measured these frameworks on records like these. Our low and high estimates are $81 and $347, or $399 with the reserve. Wikontic is the hardest to guess: its makers claim that it builds cheaply, but Samsung's team measured 2.3 times as many word pieces as for GraphRAG. So the first dollar goes to a start check: 30 records and 10 questions for each framework, with every call counted.
- **If practice looks dearer than $50** after the start check, we tune 5 times instead of 10 and ask each practice question once. If that is not enough, we stop and ask you.
- **The main test starts only if its forecast fits,** with a reserve of 15%. What practice does not use moves on to the main test; the total never passes $250. The gateway that counts the calls stops at the limit. As a second lock, please set the same limit in both AI accounts.
- **If the main test does not fit,** we cut in this order: GraphRAG gets 2 builds and loses its consistency score (saves $21); then the e-mails go ($14), and our own framework gets no verdict. That brings our expected case to $153, but our high case only to $290. Then we stop and ask you, with at most $50 spent. We never cut the opponents or the hidden questions.
- **A cap for Wikontic:** at most 90,000 word pieces per question, because the AI model costs five times more above 100,000.
- **What a buyer would pay for AI,** one build of these records: about $20 each for GraphRAG and Wikontic, $2 for HippoRAG 2, $1 for Lightfoot, close to $0 for LinearRAG. 1,000 questions: about $11 for Wikontic, $1 to $2 for the others and for plain search. Set-up work costs far more than this.
- **Not counted:** this chat's own work, which runs on your Claude plan. Runpod is not needed.
- **First after your word to start:** finish the search, clean the records, write the questions and the answer key, then the start check and the practice round. We give no end date yet: the start check measures the speed.

**Your time: about 30 minutes.** 10 minutes now for the 20 sample questions, and later 20 minutes to check 20 answers.

**We stop and ask you if**

1. handed the right records, the AI still gets under 85% right in practice, even after one repair;
2. plain search or the database already gets over 90% right in practice. That would itself be the answer: do not bother. You then decide if a harder test is worth paying for;
3. more than 2% of the 200 hidden answers are wrong at the source, even after one repair of the whole key;
4. we cannot prove 150 hidden questions, or the linked ones rest on fewer than 50 suppliers;
5. the forecast passes $250 after the fixed cuts;
6. a new study already answers the question;
7. the work can go on only by changing the goal.

# 7. The report

- About 18 pages plus an appendix. Page 2 stands alone: whether any graph is worth it, what it costs, when not to bother, and hints on which one for which situation.
- **Its place:** your manuscripts repository, on a new branch, after your yes to the finished text.
- **Best second place:** a talk at the Knowledge Graph Conference (New York, May 3 to 7, 2027). It wants 300 words by January 15.
- The report says plainly that Claude, made by Anthropic, built the graphs, answered the questions and helped to write.

# 8. What changed from the first plan, and what we ranked lower

**Stays:** public council data, answers proven by official numbers, practice first, plain search and a database as opponents, a second AI maker, fixed verdicts. **Goes:** the race between ready-made ontologies (schema.org, gist, FIBO), the 604,646 single payment lines (too many for these frameworks; we use yearly summaries), and the sample bicycle company.

**Ranked lower:**

1. **A side test on ontologies** (Wikontic with its fixed list, with none, and with our own; about $47). It keeps your first question alive, but 60 questions give only a hint. We advise deciding after the practice round.
2. **More frameworks, fewer repeats.** Then nothing could be said about consistency.
3. **A ready benchmark only.** Cheaper, but it is made-up data, and the July test already did it.
4. **A review without a test.** Costs almost nothing, but it repeats the makers' own numbers.

# 9. Risks

| Risk | What we do |
|---|---|
| The database wins, because most records come from tables and so does most of our answer key | We say so beside the result, and report the free-text questions apart |
| One council's records may not speak for your business | We say so on page 2, and add a look at e-mails |
| About half of the suppliers in the newest register have no matched company number (89 of them) | We use only matched ones for linked questions, and say that this leaves out some hard names |
| A framework breaks, changes or is too slow | Fixed versions, five repairs, 8 hours a build, then the fallback in section 2 |
| The AI model is too weak for good graphs | The "right records handed over" test shows it early |
| LinearRAG's licence (GPL-3.0) can bind companies that share changed code | We copy none of it and tell readers |
| Personal data in public records | Taken out by a filter; about 160 supplier names are still to be checked by hand |
| Makers praise their own work | Their numbers are marked as their own claims |

# 10. What we could not check

- Whether the five start and finish on these records. All five install here, but for most of them we left out the large AI libraries they also need. Nothing has been started.
- The true cost and speed. The token counts come from the makers' tests and one Samsung test on other texts.
- Papers behind failed searches, some conference lists, and a Gothenburg thesis on graphs and consistency.
- The exact licence version of the UK company records. We settle it before we share any data.
- Whether DeepSeek works in all five. Their code accepts other makers' models; we have not tried it.
