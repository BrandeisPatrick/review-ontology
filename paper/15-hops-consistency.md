# 15. Measuring hops and consistency fairly

*First proposal. What counts now stands in the goal (`plan/GOAL.md`) and the scoring sheet (`plan/scoring.md`).*

Date: 27 December 2026 (New York). Reading and searching only. No framework was run, no paid model was called.

**How to read the source marks.** OPENED = I downloaded the paper, page or code and read the passages I cite (not every page). ABSTRACT ONLY = I read only the summary page. NOT CHECKED = I saw it only in a search result. CODE = I read the source file. "My proposal" and "my calculation" are mine, not from a paper.

---

## 1. The short answer

**Hops.** Do not publish one raw "number of hops". Publish one headline and three supporting numbers.

| | Name for the manager | What it is | Works for all frameworks? |
|---|---|---|---|
| Headline | **Found within the needed hops** | Share of all questions where the right record is in the graph and can be reached from the thing named in the question in no more steps than the source data needs | Every framework that builds a graph |
| Support 1 | **Hops in the graph** | Middle value (median) of the shortest distance to the right record. A missing record counts as "never", not as zero and not left out | Every framework that builds a graph |
| Support 2 | **Right evidence put in front of the model** | Share of questions where the right source text was in what the answering model was given | All, plus the no-graph baseline |
| Support 3 | **Work per question** | Model calls, graph look-ups, tokens, seconds | All, plus the no-graph baseline |

**Consistency.** Three numbers.

| | Name for the manager | What it is |
|---|---|---|
| Headline | **Right every time** | Share of questions answered correctly in all 3 repeats |
| Support 1 | **Same answer** | Chance that two runs of one question agree. Give it for the same graph, after a rebuild, and for re-worded questions. Always show next to it **"same but wrong"** |
| Support 2 | **Same graph** | Share of facts that two builds from the same data have in common |

Smallest sensible design: **3 builds x 3 answers per question = 9 answers per question per framework, at least 200 questions.** Expected range: about plus or minus 5 to 7 points on each share. More questions narrow the range much faster than more repeats.

Three warnings:

1. **Perfect sameness cannot be bought with a setting.** Claude 4.7 and later accept only the default temperature. DeepSeek ignores temperature in its default thinking mode (section 6).
2. **Saved answers fake consistency.** GraphRAG, LightRAG, PathRAG and HippoRAG 2 all save model replies on disk. Repeat a question without clearing that and you get the old answer back, which looks like 100% consistency.
3. **I found no paper that rebuilds GraphRAG, LightRAG or HippoRAG 2 several times and reports how much the graph and the answers change.** I ran three searches, so this is "not found", not "does not exist". It may be a real gap this study can fill.

---

## 2. How papers count hops and steps

| What is counted | Who | How exactly | Mark |
|---|---|---|---|
| Hops as a property of the question | MuSiQue (2021/22), https://arxiv.org/abs/2108.00573 | Number of single questions chained together, 2 to 4, in six shapes. Fixed before any system runs | OPENED |
| Hops as relations in the correct query | Think-on-Graph (ICLR 2024), https://arxiv.org/abs/2307.07697 | Number of relations in the known-correct SPARQL query. The authors call it approximate | OPENED |
| Shortest path from named thing to answer | Reasoning on Graphs (ICLR 2024), https://arxiv.org/abs/2310.01061 ; SubgraphRAG (ICLR 2025), https://arxiv.org/abs/2410.20724 | Shortest path in a ready-made graph, used mostly as training signal. SubgraphRAG reports results per hop count | OPENED |
| Was the right thing fetched at all | GNN-RAG, https://arxiv.org/abs/2405.20139 ; SubgraphRAG | "Answer coverage": at least one right answer was fetched. "Answer entity recall": share of right answers fetched. Both split by hop count | OPENED |
| Rank of the right text | HippoRAG 2, https://arxiv.org/abs/2502.14802 | Passage recall@5: is the right passage in the first five. No path is counted | OPENED |
| Hops between needed facts | GraphRAG-Bench (ICLR 2026), https://arxiv.org/abs/2506.05690 | "Breadth" = number of facts needed. "Depth" = inference hops between them. It also warns that hop counts are ambiguous | OPENED |
| Limit on search depth | Think-on-Graph; PathRAG, https://arxiv.org/abs/2502.14902 | Depth limit 3 in both (PathRAG: read in code) | OPENED, CODE |
| Model calls | Think-on-Graph | At most 2ND+D+1 calls (N = width, D = depth). Measured averages 7.6 to 14.3 calls per question across nine data sets | OPENED |
| Rounds of searching | Test-time strategies for agentic RAG (ACL student workshop 2026), https://aclanthology.org/2026.acl-srw.41.pdf | Average number of turns per question | OPENED |
| Wasted or missing searches | Search Wisely (EMNLP 2025), https://arxiv.org/abs/2505.17281 | Over-search: a search that was not needed. Under-search: a needed search was skipped. Search-R1 could have answered without searching in 27.7% of its search steps | OPENED |

### Four lessons

**Lesson 1. "Hops" is not one thing, even on the same data.** Two papers describe the same public question set (CWQ) with different hop counts, in their own tables:

| | 1 hop | 2 hops | 3 or more |
|---|---|---|---|
| Reasoning on Graphs, Table 8 | 40.9% | 38.3% | 20.8% |
| SubgraphRAG, Table 2 | 28.0% | 65.9% | 6.1% |

The gap may come partly from using a different part of the set or different filtering; I did not trace it. The lesson holds: we must write down our own rule and compute it with one program for everybody.

**Lesson 2. The shortest path is not always the right path.** M3GQA (ACL 2025), https://aclanthology.org/2025.acl-long.1478.pdf (OPENED), says so directly: the true reasoning path need not be the shortest, and several shortest paths with different meanings can exist.

**Lesson 3. Reachable is not the same as supported.** EvLink (2026), https://arxiv.org/abs/2609.29695 (OPENED, first pages), says that reaching a passage through the graph often shows only that the topics are related, not that the passage proves the answer. So distance must never be reported without the found rate and the right-answer rate.

**Lesson 4. A smaller number is not always better.** A graph where everything is linked to everything has short distances and is useless. GraphRAG-Bench built graphs from the same texts with five frameworks: average links per node ranged from 1.5 to 8.8 on one text set and from 1.8 to 13.3 on the other (OPENED). So every distance needs a comparison: how far is a random record of the same kind?

---

## 3. Proposed definition of hops (my proposal)

### 3.1 The counting rule, one for all

> One hop = moving from one real-world thing to another (customer to order, order to supplier). Reading a value or a text that belongs to a thing you already reached costs 0.

Every framework's graph is exported to the same simple form: **things**, **links between things**, and **texts that each thing came from**. One program then does all the counting.

- Every link the framework's own search can walk costs 1, including "same as" links between two spellings of one name. Needing such a link is a real cost of messy data.
- Moving from thing to thing through a shared text costs 1, but only if the framework's search really does that (HippoRAG 2 does; its passages are nodes).
- Direction of links is ignored, unless the framework's search obeys it.

### 3.2 The four measures

**(a) Needed hops. A property of the question.**
Fixed before any build, from the clean source data and the known-correct query. It is the number of moves between things on the correct chain. If the question branches ("which customers bought X and complained about Y"), use the longest branch and also record how many source facts are needed. Group questions as 0-1, 2, and 3 or more needed hops. It is identical for every framework, so results can be compared inside each group.

**(b) Hops in the graph. A property of the built graph.**
The program finds:
- *start nodes*: nodes matching the names in the question. One matching rule for everybody, and the list of names is fixed in advance;
- *target nodes*: nodes whose recorded source text includes a right-answer record **and** whose name or description contains the right value.

Distance = shortest walk from any start node to any target node. If the question needs several targets, use the farthest one.

Then:
- **Found within the needed hops** = questions with distance no greater than needed hops / all questions.
- **Extra hops** = distance minus needed hops, only where a path exists. Above 0 means the graph broke a chain or split one thing into several nodes. Below 0 is a shortcut: it can be good (the fact was written into the node's description) or bad (a false link). Check 50 shortcuts by hand.
- Run a second version starting from the **framework's own entry nodes**. The difference shows whether the graph or the entry step is weak.

**(c) Steps really used. A property of the run.**
Count four things separately and never add them up: model calls, graph look-ups, tokens in and out, seconds. Count model calls in one shared wrapper around the model, not in the frameworks' own counters, because not all have one.

**(d) Was the right evidence reached, and how high up?**
- **Right evidence given**: the right source text, or the right value, is in the final material handed to the answering model (yes or no).
- **How high up**: how many tokens the model must read before reaching it. Use tokens, not list position, because one item can be a 10-word fact, a full page or a long summary. Report found rates within the first 2,000, 8,000 and all tokens. The two cut-offs are my choice; test them in the pilot.

### 3.3 What to do in the awkward cases

| Case | Rule |
|---|---|
| Right node is missing from the graph | Distance = "never". It stays in the bottom of every fraction and in the median. Never drop it, never write 0 |
| Start node is missing | Same: "never", with its own code |
| Both exist but no path joins them | Same: "never", with its own code |
| Fewer than half of the questions have a path | The median itself is "never". Say so, and show the curve "share found within 1, 2, 3, 4 hops" |
| No path in the search method (PageRank, community summaries) | (b) can still be computed, because a graph exists. Label it "distance in the graph, not steps taken". Leave (c) graph look-ups as "not applicable", not 0 |
| Community summaries | For (d), check whether the right value stands in the summaries that were read. A right source somewhere underneath a summary is not enough, because the summary may have dropped the fact |
| No-graph baseline | (a) is the same. (b) is "not applicable", never 0. (c) and (d) work as for everyone |
| Question whose right answer is "not in the data" | Leave out of (b) and (d). Score it only on right answers and consistency |

**Do not average hops only over the questions where the node was found.** A framework that loses all hard questions would then look best.

Report the reasons for "never" as three counts (start missing, target missing, no path). They tell the manager whether to repair name matching, reading, or linking.

**Compare with chance.** For each question also measure the distance to 20 random nodes of the same kind. If the right node is not nearer than a random one, the short distance means nothing.

---

## 4. Test on paper: what can be read out of each framework

I downloaded the code on 27 December 2026 and read the files named. Versions: GraphRAG 9f83790 (14 Dec 2026), LightRAG df498b7 (25 Dec 2026), HippoRAG d5c8329 (6 Oct 2026), PathRAG 32567bf (17 Dec 2025), ToG 7ccbb92 (24 Mar 2024), Graph-R1 7271ce6 (2 Nov 2026), neo4j-graphrag 1d8441e (25 Dec 2026).

(a) needed hops never depends on the framework, so it is not in the table.

| Framework | (b) Hops in the graph | (c) Steps used | (d) Right evidence given |
|---|---|---|---|
| **GraphRAG, local search** | **Yes.** Things, links and texts are saved as tables; things keep the ids of their source texts | **Partly.** The result object gives model calls and tokens. The search takes the best-matching things (default 10) and their direct links, so the depth is always 1 and says nothing about the question | **Yes.** The result carries the tables used. (The option that also lists candidates not used, with an "in context" mark, is off by default) |
| **GraphRAG, global search** (community summaries) | **Yes, but only as a property of the graph.** The search never walks it | **Partly.** Model calls and tokens: yes. Graph steps: do not exist | **Only by looking for the value** in the summaries read. Rank is weak: summaries are read in batches |
| **GraphRAG, DRIFT search** | Yes | **Yes, best of the three.** It keeps a tree of follow-up questions (default depth 3) with model calls for each | Yes, per follow-up |
| **LightRAG** | **Yes.** Things and links keep the id of their source text | **No depth.** Vector search (default 40 things) plus direct links; always 1. I saw no model-call count in the structured result; use the wrapper | **Yes, the easiest.** `aquery_data` returns things, links and texts without writing an answer. It does not mark which things were the entry points, as far as I saw |
| **HippoRAG 2** (PageRank) | **Yes.** The graph is saved. Links are tagged fact, passage or synonym | **No hops exist.** PageRank spreads a score over the whole graph at once. Do not turn its damping setting (default 0.5) into "average hops": that is a property of the setting, not of the question | **Yes, for texts.** Returns ranked passages with scores, plus a `graph_seeds` field: the facts it kept as entry points. **If that list is empty, the code falls back to plain vector search and the graph is not used at all.** Count how often this happens. Recall@k is built in |
| **PathRAG** (paths) | **Yes.** Same style of storage as LightRAG, with source text ids | **Partly.** It counts 1-, 2- and 3-hop paths internally but never returns the counts, so a small code change is needed. **Trap:** these are paths *between the nodes it fetched*, not from the question to the answer. They are not our hops | **Yes, as text only** (`only_need_context`). At most 15 paths are kept |
| **Think-on-Graph** (agent steps) | **Yes in principle, but it does not build a graph.** The code expects Freebase or Wikidata | **Yes.** It saves the chain found at each depth and prints the depth where it stopped. Model calls are not saved | **Yes**: look for the right thing in the saved chains |
| **Graph-R1** (agent steps, builds its own graph) | Probably; it has a build script. Graph format NOT CHECKED | **Yes.** It counts turns. It needs a specially trained model, so it may not fit an "any model" study | Tool replies are in the transcript; format NOT CHECKED |
| **neo4j-graphrag, text to query** | **Yes**, by a query on the database | **Yes, the cleanest.** It returns the written query. Hops = number of links in the pattern. A query with open length ("1 to 5 links") must be read from the returned path | **Yes**: rows returned. A broken query raises an error: count as "never", with its own code. Totals and counts return a number, not a node, so check the rows behind it |

### What the test shows

- (a), (b) and (d) can be obtained for **every** graph-building framework, using one outside program. This is why the headline should come from (b), with (d) beside it.
- (c) graph steps mean something only for agent, follow-up and query-writing frameworks. For the others the number is a fixed setting. Publishing "LightRAG 1 hop, agent 3 hops" would mislead.
- (d) is the only hop-type measure that includes the no-graph baseline.
- Weak spot: the target rule in (b) needs reliable links from node to source text. If a chosen framework loses them, it cannot be scored on (b) without a code change. **Check this in the pilot, before the final choice of five.**
- Weak spot: matching names in the question to nodes will make mistakes. Hand-check 100 matches per framework and report the error rate.

---

## 5. How papers measure consistency

### (a) Same question again

| Measure | Source | Result reported |
|---|---|---|
| **Total agreement rate**: share of questions where all N runs give the same answer. One version compares the exact text, one compares only the extracted answer | "Non-Determinism of 'Deterministic' LLM Settings", https://arxiv.org/abs/2408.04667 (OPENED) | Temperature 0, fixed seed, 10 runs. GPT-4o gave the same extracted answer in all 10 runs on 99.6% of questions in the best task and 50.0% in the worst. For exact text the range was 0% to 46%. Accuracy moved by up to 15 points between runs |
| **pass^k**: chance that all k tries succeed. With n tries and c successes: C(c,k) / C(n,k), averaged over tasks | tau-bench, https://arxiv.org/abs/2406.12045 (OPENED) | GPT-4o: above 60% on one try, below 25% for eight in a row (retail tasks) |
| Average and spread of the total score | HyperSU, https://arxiv.org/abs/2606.28351 (OPENED, appendix) | 9 runs, spread 0.3 to 0.8 points. **Caution:** a steady average can hide many single answers that flip |

Compare extracted answers, never exact text. Two correct answers in different words are not an inconsistency.

### (b) Question in other words

| Measure | Source | Result reported |
|---|---|---|
| Average agreement over all pairs of wordings, for the whole system and, with the texts held fixed, for the model alone. Also overlap of the texts fetched | Con-RAG (2025), https://arxiv.org/abs/2510.04392 (OPENED) | Ordinary text search with Llama-3.1-8B: 77.8% on TriviaQA, 62.5% on HotpotQA, 48.2% on MuSiQue (judged by a model). Harder questions, less agreement |
| Same prediction across wordings | ParaRel (2021), https://arxiv.org/abs/2102.01017 (OPENED) | Origin of the idea |
| Wording changes for search in a graph | Thesis, https://gupea.ub.gu.se/handle/2077/89828 (ABSTRACT ONLY) | Agreement fell about 31 points and accuracy about 11 points |

### (c) Same data, built twice

| Measure | Source | Result reported |
|---|---|---|
| **Fact overlap (Jaccard)**: shared facts / all facts in either graph, after name matching. Also overlap of answers to fixed queries on both graphs | "Drift Contracts" (PVLDB vol. 20, 2026), https://www.vldb.org/pvldb/vol20/p594-wang.pdf (OPENED). **The closest and strongest source** | Same input, temperature 0.3, five seeds: average link overlap **0.57**. In a two-document test, changing only the seed moved the graph by 0.28 and the query answers by 0.15. Graph change is an incomplete guide to answer change, so measure both |
| Fact overlap with the first run | ATOM, https://arxiv.org/abs/2510.22590 (OPENED) | GPT-4.1, three runs: 0.55 and 0.53 from short single facts, but only **0.21 and 0.22 from whole paragraphs** |
| Link overlap between rebuilds | Graph-of-Skills, https://arxiv.org/abs/2604.05333 (OPENED) | 0.61 when only links are rebuilt, **0.30** when node details are also rewritten |
| Grouping step | Core-based hierarchies, https://arxiv.org/abs/2603.05207 (OPENED) | Proves that on thin graphs the grouping used by GraphRAG has very many nearly equal solutions, so groups change with the seed. The GraphRAG code fixes that seed by default, but the graph underneath still changes |

So a fact overlap of 0.3 to 0.6 is normal in these papers. **Prepare the manager: a low number here is expected and is not a mistake in our study.**

### (d) Agreement when the right answer is known

- ParaRel adds "Consistent-Acc": a fact counts only if **all** wordings give the right answer. It also notes that a system which always says the same common word is perfectly consistent. That is exactly the trap.
- tau-bench's pass^k does the same for repeats.
- "Confident and Wrong" (2026), https://arxiv.org/abs/2603.25764 (OPENED, first pages): the outcomes are "confidently and consistently wrong", so consistency checks look healthy exactly when the system should not be trusted. In one model, 80% of failing runs were in tasks that failed all five times.
- "Frugal Knowledge Graph Construction", https://arxiv.org/abs/2604.11104 (OPENED): on 181 hard questions, high agreement went with **lower** accuracy (0.21) than medium agreement (0.31).

---

## 6. What today's models allow

### Anthropic (public documentation, OPENED)

- API version 2026-10-21: sending `temperature`, `top_p` or `top_k` "returns a 400 error on every model". https://platform.claude.com/docs/en/api/versioning.md
- The migration page says that **Claude 4.7 and later models already accept only the defaults** (temperature 1.0). Older ones such as Sonnet 4.6 still accept other values on the older API version 2023-06-01. "No other setting replaces it." https://platform.claude.com/docs/en/api/migration-2026-10-21.md
- Even with temperature 0, "the results will not be fully deterministic, and identical inputs might produce different outputs". https://platform.claude.com/docs/en/about-claude/glossary.md
- I found no `seed` setting on the Messages page.

### DeepSeek (public documentation, OPENED)

- Thinking mode is the default. There, temperature is accepted **but has no effect, and no error is shown**. https://api-docs.deepseek.com/guides/thinking_mode and https://api-docs.deepseek.com/quick_start/pricing
- With thinking switched off, temperature works (0 to 2, default 1). The word "seed" does not appear on the chat page. https://api-docs.deepseek.com/api/create-chat-completion
- Each reply carries a `system_fingerprint` for the back-end setup. Save it. The name `deepseek-flash` currently stands for V4.1-Flash-1214 and can point to another version later.

### Why temperature 0 is not enough

Thinking Machines (Sept 2025), https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/ (OPENED): 1,000 replies to one question at temperature 0 gave **80 different texts**. Main cause: the number of other users being served at the same moment changes the arithmetic slightly. With their special software all 1,000 were identical. So true sameness is possible only with an open model on one's own machine.

### Rules for the study

1. Use the same model and the same settings for every framework, and write them down. Overwrite the frameworks' own defaults: GraphRAG local search and HippoRAG 2 use temperature 0, LightRAG has a default constant of 1.0, ToG uses 0.4 for exploring (all CODE).
2. If the model accepts temperature, use 0. If not, use the default and say so. Do not mix the two in one ranking.
3. **Use an empty folder for every build and switch off saved replies for every repeat.** Saved replies are on by default in GraphRAG (file cache), LightRAG (also for reading documents) and PathRAG, and HippoRAG 2 keeps a small database of replies (all CODE). Check: a repeat must cause new model calls on the bill.
4. Run all repeats of all frameworks in mixed order within a few days, so that a change at the provider does not hit only one of them.
5. ToG draws a random sample of candidates without a fixed seed. Fix such seeds where they exist.

---

## 7. Proposed consistency numbers (my proposal)

Design: B = 3 builds from empty, R = 3 answers per question per build, Q questions. That is 9 answers per question.

Turn each answer into a standard form first: number, date, name or list, matched against the agreed list of names. Use a program, not a model as judge. A model judge changes its own verdicts: https://arxiv.org/abs/2506.06331 (OPENED) names this "trial bias", and swapping the order of two answers could move win rates by over 30%.

### Number 1. Right every time (headline)

> Of 100 questions, how many does it get right on all 3 tries?

For each question and build: 1 if all 3 answers are right, else 0. Average over builds, then over questions.
This is pass^3. It cannot reward "consistently wrong". Always print the number of tries, because the value falls as tries increase. Show plain accuracy next to it; **accuracy minus "right every time" is the price of unsteadiness.**

### Number 2. Same answer, split into right and wrong

> If I ask twice, how often do I get the same answer?

For each question: pairs of answers that agree / all pairs. Average over questions. Give it three times:

- **same graph** (pairs inside one build: 9 pairs per question);
- **after a rebuild** (pairs from different builds: 27 pairs per question);
- **in other words** (3 wordings per question, checked by a person to mean the same; one answer each on one build, compared with each other).

The drop from "same graph" to "after a rebuild" is the instability caused by building.

Next to it always print **"same but wrong"**: questions with the same wrong answer on all 3 tries / all questions. This is the most dangerous group, because nobody will notice.

Two details:
- "I don't know" every time counts as the same, but not as right. Report its share separately.
- Yes/no questions agree by luck about half the time or more. Report them apart or use few of them.

### Number 3. Same graph

> If we build twice from the same data, how much of the graph is the same?

Shared facts / facts in either graph, after matching names, averaged over the 3 pairs of builds. A fact = thing, link, thing. Give three lines: things only, linked pairs without link names, full facts. Free wording of link names ("supplies", "is supplier of") makes full facts look worse than they are; the "Drift Contracts" paper also separates these.
Use **the same matching program for all frameworks**, and show the number before matching too.
Also give it for **the facts the questions need**: share of needed facts present in all 3 graphs. That matters more to the business than noise in unimportant corners.

This number informs; it should not decide the ranking. More facts mean more chances to differ, so a rich graph is punished against a poor one. Decide on numbers 1 and 2.

### Expected width of the range

Simple formula for a share p over Q questions, 95% range: plus or minus 1.96 x square root of (p(1-p)/Q).

| Questions | Worst case (p = 50%) | At p = 80% | Difference between two frameworks, same questions, 20% of questions differ |
|---|---|---|---|
| 50 | 13.9 | 11.1 | 12.4 |
| 100 | 9.8 | 7.8 | 8.8 |
| 200 | 6.9 | 5.5 | 6.2 |
| 300 | 5.7 | 4.5 | 5.1 |
| 400 | 4.9 | 3.9 | 4.4 |

(Plus or minus, in points. My calculation.)

I also simulated the 3 x 3 design. **The inputs are my assumptions, not measured data**: about 42% right every time, most questions either easy or hard. Result, plus or minus points:

| Questions | Right every time | Same answer, same graph | Same answer, after rebuild | Same but wrong |
|---|---|---|---|---|
| 100 | 7.9 | 6.5 | 6.5 | 2.0 |
| 200 | 5.6 | 4.6 | 4.7 | 1.5 |
| 300 | 4.6 | 3.8 | 3.9 | 1.2 |

More repeats help less. In a second simulation with 200 questions, "same answer" had a range of 5.7 with 3 repeats, 5.0 with 5 and 4.2 with 10. **Spend money on questions before repeats.**

Rules for the ranges:
- Compute them by drawing whole questions again and again (bootstrap), keeping all 9 answers of a question together. The 9 answers are not 9 independent facts.
- Three builds are too few for a trustworthy range about builds. **Print the three values**, and do not claim more.
- With 200 questions, differences under about 6 points between two frameworks are a tie. With five frameworks there are 10 pairs, so correct for many comparisons; the tie zone then grows further.
- Per hop group (for example 60 questions with 3 or more needed hops), the range is about plus or minus 13 points. Show it, but do not rank on it.

---

## 8. If money is short

1. Keep 3 builds and 200 questions. Cut to 2 answers per question on builds 2 and 3.
2. Do the re-wording test on 60 questions only (range about plus or minus 13 points).
3. Keep hop measures (a), (b) and (d). (b) costs no model calls, because it is computed after the build.

If building is very costly for one framework, 2 builds give one overlap value and no idea of its spread. Say so openly.

---

## 9. Still open

- Graph-R1's graph format: NOT CHECKED.
- Whether the five chosen frameworks all keep node-to-text links after merging nodes in practice. I read the code but ran nothing.
- Cut-offs of 2,000 and 8,000 tokens, and 20 random nodes, are my choices. Test in the pilot, then freeze.
- All expected ranges must be recalculated from pilot data.
- Works seen only in search results and not used as evidence: SCORE (https://arxiv.org/abs/2602.10017), ReliabilityBench (https://arxiv.org/abs/2601.06112), "When Agents Disagree With Themselves" (https://arxiv.org/abs/2602.11619), HiPRAG (https://arxiv.org/abs/2510.07794), QSGNN (https://arxiv.org/abs/2510.11541, downloaded but not read). All NOT CHECKED.
