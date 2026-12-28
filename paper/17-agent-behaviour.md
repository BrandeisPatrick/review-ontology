# 17. How AI agents behave when they are given a knowledge graph

*Notes 01 to 11 belong to the first question and were removed on December 28, 2026. They stand in the history, last in commit `7a943b6`.*

Date of search: December 27, 2026 (New York). Period searched: 2023 to December 2026, with most weight on the last 12 months.
Nothing was run, no paid model was called, no account was opened, no contact details were sent.

**How to read the marks.** "Full" = main text read. "Parts" = opened, and the sections with the measures and numbers read. "Abstract" = abstract or first page only. **NOT CHECKED** = seen by title or in another paper, not opened.

## 1. Short answer

1. Yes, this has been studied. I found 25 sources that measure behaviour, not only the score: 19 from 2026, 6 from 2025, none earlier.
2. They measure steps, wasted steps, loops, repeated and empty look-ups, stopping too early or too late, whether the agent uses the graph at all, whether it answers from memory, and what happens when facts are missing or false.
3. The data are nearly always public: encyclopaedia, science papers, medicine, films, or program code. Business data are rare: one Swiss company-register study and one vendor blog come closest.
4. **Corrected on December 28 after the third review.** This note first said that no study puts one agent on graphs built by different frameworks from the same source. That was wrong. "BM25 Wins at Scale" (2607.26497, section 5.2, table 3) does it for HippoRAG 2, LightRAG and Microsoft GraphRAG on made-up company files. The agent changed the score by +22.2 to +29.9 points for LightRAG, -0.6 to +14.5 for HippoRAG 2 and -6.7 to +0.4 for GraphRAG. What we did not find there or elsewhere: real records, made-up answers when the fact is missing, and wasted or repeated moves, for several frameworks side by side.
5. The three named papers do not already do it (section 5).
6. The extension fits in one report only if it stays small: one agent, one model, two headline findings, at most two pages.

## 2. How I searched

| Route | What I did | Records seen |
|---|---|---|
| Web search | 25 searches | about 250 links, with repeats |
| arXiv search service | 20 planned strings; 16 answered, 4 failed (timeout or "too many requests") | 158 returned, 148 different papers |
| Following references and citations | 14 starting papers in Semantic Scholar | about 1,639 links; 849 different graph-related papers since 2023; 21 left after a title filter and looked at |
| **Kept** | group 2 (behaviour): 25; group 1 (score only or little more): 36, plus 15 by title only; named reviews: 3 (one of them is also in group 2) | |

**arXiv strings (searched in abstracts).** `"knowledge graph"` together with: `agent, trajectories, behavior` (failed); `"tool calls", agents`; `LLM, backtracking`; `LLM, "parametric knowledge", faithfulness` (failed); `LLM, incompleteness, reasoning`; `"Model Context Protocol"`; `LLM, "premature"`; `agent, "enterprise", "multi-hop"`; `LLM, "noisy", robustness, agent`. Also: `"incomplete knowledge graph", "language models"`; `"agentic GraphRAG"`; `GraphRAG, agent, "failure modes"` (failed); `GraphRAG, "reinforcement learning", agent` (failed); `"graph traversal", "LLM agents"`; `"graph database", agent, LLM, exploration`; `SPARQL, agent, LLM, trajectories`; `"graph exploration", LLM, agents, "how"`; `"agentic search", behavior, analysis`; `"knowledge graph question answering", agent`; `"agent memory", graph, "empirical study"`.

**Web search topics.** How agents walk graphs (trajectories, dead ends, going back); model ignores the graph or answers from memory; Neo4j and MCP trace analysis; differences from run to run; graphs with facts removed; stopping too early and exploring too much; coding agents and whether they adopt a graph tool; enterprise ontology and graph memory; training agents to stop (Graph-R1, GraphRAG-R1); wrong or poisoned graphs; "must finish or it counts as a failure"; Wikipedia games; refusing to answer; business-software agents (CRM, ERP); same agent on different graphs; zero tool calls; measures of the process; SPARQL and Cypher repeat tries; breadth against depth; server logs of agent traffic; AGEE.

**Starting papers for reference chasing.** arXiv 2602.20048, 2508.08344, 2504.05163, 2604.17056, 2609.01780, 2604.01610, 2609.27669, 2611.37204, 2605.15109, 2510.08825, 2601.13969, 2512.20732 (an ID I guessed and did not verify); citations only for 2307.07697 (Think-on-Graph) and 2310.01061 (Reasoning on Graphs).

**How complete is the list?** Good for arXiv papers of 2026, weaker for journals and 2023 to 2024, and not exhaustive. My guess is that most, not all, of the arXiv work is here. New relevant papers were still turning up in the last round, four strings failed, and some reference lists in the service were incomplete. Write "we found", never "all" or "no one has".

## 3. Group 2: papers that study the behaviour

Only three of the 25 were read in full; for the rest I read the sections with the measures and numbers. Open the paper again before quoting a number in the report.

### 3a. Main table

"Graph" says what kind of graph. Numbers are the authors' own.

| Paper | What was measured | Data, models, size | Main numbers | Read |
|---|---|---|---|---|
| **AgentHop**, [2609.34428](https://arxiv.org/abs/2609.34428), NeurIPS 2026 datasets track | stopping too early, searching on after the answer is found, tool use, answers without tools, spread over 3 runs | citation graphs of science papers; 1,011 multiple-choice questions, 7 tools, at most 20 turns, 19 models | after finding the right paper, GPT-5.3 codex answers at once in 47% of one-paper and 67% of two-paper cases; Gemini 3 Flash, DeepSeek, Kimi and MiniMax keep reading in 61 to 89% of one-paper cases; Claude and GLM check first. Following references adds 23 to 35 points over no tools, keyword search only 3 to 10. Spread over 3 runs: under 0.011 for two models, 0.032 for Gemma 4 31B | Parts (large) |
| **LLM-WikiRace**, [2602.16902](https://arxiv.org/abs/2602.16902), 2026 | success, extra steps over the shortest path, loops, changing plan | Wikipedia page links (no link types); 200, 150 and 100 pairs by difficulty, 30-step limit, 20+ models | best model solves 29% of hard pairs. Loops in 66% (Gemini 3) and 61% (Claude Opus 4.5) of inspected runs; on hard pairs 86% and 92%, and only 10% and 1% of those looping runs succeed | Parts (large) |
| **WikiGame**, Margiotta et al., CLiC-it 2025, CEUR-WS Vol-4112, paper 62 | success, path length, invented pages, with and without seeing the links | 120 pairs, 4,000+ human games; GPT-4, GPT-4.1, Llama 3.1 | humans need 5.5 to 6.6 steps on medium and hard pairs, GPT-4.1 3 to 4, but without seeing the links it invents links | Parts |
| **The Path Matters**, [2609.27669](https://arxiv.org/abs/2609.27669), 2026 | distance between the agent's path and the right path, calls, stopping | Kinship 101 questions, MQuAKE-ST 1,504 + 870; 8 small models, one run each | right answer and right path pick different winners: on Kinship, Ministral 3 8B is best on answers (0.941), Gemma 4 E4B is closest to the right path. Adding a Think-on-Graph style search lowered both, with up to 13 calls per question | Full |
| **THESEUS**, [2609.14528](https://arxiv.org/abs/2609.14528), 2026 | defines the path measures used above | same data; trained path-finders, not chat models | good answer rank does not mean a faithful path | Parts |
| **Graph audit of PathQuestion**, [2610.26399](https://arxiv.org/abs/2610.26399), 2026 (same group) | **same questions, two versions of the graph**: small cleaned graph against the full source graph | PathQuestion and PathQuestion-Large; three small chat models and one trained path-finder | right answers fall from 0.58 to 0.64 down to 0.29 to 0.31 on the first set, and from 0.77 to 0.81 down to 0.31 to 0.41 on the second; paths get further from the reference. Part of the fall is only that the old answer key does not fit the larger graph | Parts |
| **TraceBound**, [2607.24800](https://arxiv.org/abs/2607.24800), ICML 2026 workshop | repeated calls, empty calls, search against neighbour calls, tighter budgets | STaRK graphs (medicine, papers, Amazon); Qwen3 14B on 100 questions per graph, 30B on about 300 | per question 2.3 to 4.6 empty calls, 0.6 to 1.7 repeats, 5.9 to 8.3 steps. "Think first" hints lowered the ranking score from .409 to .314. A tighter budget makes runs shorter, not better | Full (nearly) |
| **ARK**, [2601.13969](https://arxiv.org/abs/2601.13969), ACL 2026 | mix of tools, neighbour calls in good and failed runs | STaRK graphs | 88% whole-graph search on Amazon, but 65% and 52% neighbour calls on papers and medicine. Failed runs either never look at neighbours or keep expanding | Parts |
| **GraphEcho**, [2609.17695](https://arxiv.org/abs/2609.17695), 2026 | repeat visits, number of different sources reached | 800 invented claims, 6 moves; Qwen3 1.7B, 4B, 8B and GPT-5 mini | duplicate paths in the graph raise repeat visits by 6 to 39 points in all four models | Parts |
| **Why Neighborhoods Matter**, [2605.15109](https://arxiv.org/abs/2605.15109), IJCAI-ECAI 2026 workshop | what the agent visits, what it cites, what the answer depends on | 30 questions (25 used in one test), graph of 1,815 things; one model, Mistral Small 4 | visits 10.5 to 11.9 things, cites 1.6 to 1.9. Taking away the cited things drops right answers from 72 to 80% down to 32 to 40%. Showing only the cited things gives just 24 to 68%, so citations do not tell the whole story | Full |
| **RLM-on-KG**, [2604.17056](https://arxiv.org/abs/2604.17056), 2026 (company WordLift) | AI walker against fixed rules, turns, exploring too much | GraphRAG-Bench Novel, 519 questions; Gemini 2.0 Flash, Claude Haiku 4.5, Gemma 4 E2B | 10.3 turns against 2.3 for the rules; gain only +2.5 (Gemini) and +4.4 points (Haiku); about 48,000 tokens per question; about 2 points difference between repeat runs | Parts |
| **KGVoyager**, [2609.01780](https://arxiv.org/abs/2609.01780), 2026 | calls per question, when the agent searches, explores and queries | four question sets (88 to 108 questions each), four models, three runs | 19.2 calls on average against 22.2 for an older agent. The best model (GPT-6 Sol) searches first, explores next, queries last; the weakest mixes the phases | Parts |
| **CodeCompass**, [2602.20048](https://arxiv.org/abs/2602.20048), 2026 (one independent author) | **does the agent use the graph tool at all** | program-code graph in Neo4j, 71 files; 30 tasks, 258 runs; Claude Sonnet 4.5 | in 58% of runs the agent ignored the graph although told to use it. Needed files found: 99.5% when used, 80.2% when ignored. Moving a checklist to the end of the prompt raised use to 31 of 31 on one task group | Parts (most) |
| **Oracle Poisoning**, [2605.09822](https://arxiv.org/abs/2605.09822), 2026 (Microsoft and others) | does the agent believe false facts in the graph | code graph with 42 million things; 9 models, 30 runs each | 269 of 269 valid runs believed believable false facts under yes/no questions; 3 to 55% under open questions. A warning in the prompt did not help; checking with a second tool cut trust to 0 to 25% | Parts (most) |
| **BRINK**, [2508.08344](https://arxiv.org/abs/2508.08344), 2025 | right answers when the direct fact is missing; use of memory | six methods including Think-on-Graph; 198, 540 and 3,465 test questions | all methods fall, untrained agents most; hiding names shows that they lean on memory. No step counts | Parts |
| **Incomplete graphs**, [2504.05163](https://arxiv.org/abs/2504.05163), 2025 | right answers when facts are deleted | three methods on WebQSP and CWQ | deleting 20% at random costs up to 6 to 7% (relative); cutting one needed path takes one method from 76.8 to 65.4%. No step counts | Parts |
| **Graph Explorer**, [ACL Findings 2026, 387](https://aclanthology.org/2026.findings-acl.387/) | must finish within a step limit; use of IDs it was never shown | CWQ (about 1,000) and WebQSP; Qwen3 8B | success by step limit: 16% at 5, 47% at 8, 72% at 11, flat from 13. In 9.9% of runs the agent used an ID it had never been shown | Parts |
| **Exploration modules**, [2509.07399](https://arxiv.org/abs/2509.07399), ACL student workshop 2025 | is exploring or reading the weak point of small models | Think-on-Graph on CWQ and WebQSP | small models answer well once a stronger model does the exploring | Parts |
| **Bounded Path Context**, [2605.26645](https://arxiv.org/abs/2605.26645), 2026 | how much of its own path the model needs to see | full WebQSP and CWQ; Qwen3.5 9B and 4B | 71 to 84% of questions unaffected; seeing one earlier hop is as good or better | Parts |
| **ARK-V1**, [2509.18063](https://arxiv.org/abs/2509.18063), 2025 | sameness of the answer over 30 runs, types of error | CoLoTa questions; Qwen3 8B, 14B, 30B repeated, larger models once | sameness score 0.52 to 0.65 (higher is steadier) for the three small models, better for the larger ones | Parts |
| **EoG**, [2601.17915](https://arxiv.org/abs/2601.17915), 2026 (IBM) | solved at least once against solved most of the time | 35 computer-failure cases, 3 runs | gap from 14 points (89 against 74%, Gemini 3 Flash) to 32 points (Gemini 2.5 Pro) | Parts |
| **SCI**, [2610.36134](https://arxiv.org/abs/2610.36134), 2026 | turns, calls, share of evidence found | document graph, 830 questions | behaviour of the authors' own method only | Parts |

### 3b. Closest to business data

| Source | What was measured | Data, models, size | Main numbers | Limits |
|---|---|---|---|---|
| **Swiss company register**, [2605.18770](https://arxiv.org/abs/2605.18770), 2026 (ETH) | calls, empty and duplicate calls, recovery after a weak first look, evidence found | Neo4j graph, more than 5 million things; GPT-4o mini; 60 hand-made + 300 automatic questions | 1.7 calls on average (limit 4); right evidence found 95%; answer right and supported 80%; empty or failed calls 1.3%; recovery 60% | clean official register, own system only, no repeats, no shortest path, no missing-fact test, no comparison of graph builders. Read: Parts |
| **Neo4j blog** (Bratanic, September 2, 2025) | calls per question, score with a step limit | about 200 questions on a sample trading company, a network and a clinical graph; Claude 3.7 Sonnet | 3.6 calls on average; score 0.71, falling to 0.535 with a 10-step limit | vendor source; I read only a machine summary of it, so check before quoting |
| **OntologyBench**, [2612.10226](https://arxiv.org/abs/2612.10226), 2026 | how agents look around company files | files, not a graph | without an ontology, agents explore by themselves: 100% inspect the structure, over 95% probe files and join keys | not a graph study. Read: Parts |

### 3c. General agent studies worth borrowing from (not about graphs)

- **How Consistent Are LLM Agents**, [2605.28840](https://arxiv.org/abs/2605.28840) (Parts): 19 tasks, 6 models, 10 runs. Same order of tools 0.87, same inputs 0.69; 60% of the differences start in the first two steps; steady runs are right 90%, unsteady ones 61%. Our "same path" formula comes from here.
- **Judged Useless**, [2610.06191](https://arxiv.org/abs/2610.06191) (Abstract): agents say that useless results are useless 97 to 100% of the time, but rarely stop.
- **Illusory Completion**, [2602.07549](https://arxiv.org/abs/2602.07549) (Abstract): up to 48% of correct answers had a condition that was never checked.
- **Ontology Bound**, [2612.40776](https://arxiv.org/abs/2612.40776) (Abstract and introduction): invented company, 299 tests; five models got no relevant benefit from the ontology.

### 3d. Seen but NOT CHECKED

- **AGEE: A multi-dimensional process-level metric for evaluating agent exploration over knowledge graphs**, M. Gok, Knowledge-Based Systems, 2026, [doi 10.1016/j.knosys.2026.116614](https://doi.org/10.1016/j.knosys.2026.116614). **NOT CHECKED**, and the most important one to read next: from its title it proposes a measure for exactly this. No abstract was available in Semantic Scholar, and the free copy at SSRN sits behind a robot check, which I did not try to pass.
- Chen, Zheng, Zhu, "A survey of agentic GraphRAG", SSRN, May 2026: **NOT CHECKED**.
- **NOT CHECKED** beyond title or abstract: HiddenPathQA 2611.11802; Wikipedia Game 2610.13948; 2511.10585; Foresight-over-Graph 2610.08388; Same Error, Different Recovery 2611.11581; Skill Roulette 2611.23266; Same Patient, Different Order 2609.13582; Tool Graph Memory 2610.21571; 2605.28732; 2606.06036; GraphRAG under Fire 2501.14050; KEPo 2603.11501; LogicPoison (ACL 2026); Beneficial Reasoning Behaviors in Agentic Search 2510.06534; SCAIR (enterprise graphs) 2607.22571; Knowledge Graph RAG: Agentic Crawling 2604.14220; Debate over Mixed-knowledge 2511.12208; Multi-Agent Diagnosis and Plan Repair; talks at Neo4j NODES; a dev.to post with 936 runs.

## 4. Group 1: papers that build a graph-walking agent and report the score, or little more

Read in parts, or known only by abstract; do not quote numbers without opening them again.

- **Older core:** Think-on-Graph 2307.07697, Reasoning on Graphs 2310.01061, StructGPT 2305.09645, KG-Agent, Plan-on-Graph, Generate-on-Graph 2404.14741, SPINACH 2407.11417, R2-KG 2502.12767.
- **Trained to walk:** Graph-R1 2507.21892, GraphRAG-R1 2507.23581 (names shallow search and over-thinking, and trains against them), SoG-R1 2607.18481, GraphWalker 2603.28533, KG-Reasoner 2604.12487, KG-Hopper 2603.21440, Graph-O1 2512.17912, GR-Agent 2512.14766.
- **Prompted or tool-based:** Search-on-Graph 2510.08825 (at least 46% fewer model calls than Think-on-Graph), GraphWalk 2604.01610, Delegate or Pay 2611.37204, CoG 2601.11047, Backjump-on-Graph (ICML 2026), TRACE (ACL Findings 2026, 89), Chain-of-Relations (ACL Findings 2026, 2138), Interactive Semantic Parsing (ACL Findings 2026, 1023), PathRouter 2606.16409, A2RAG 2601.21162, Schema-Agnostic 2608.15834, AutoSchema 2608.14228, KG as Files 2610.18616, Codebase-Memory 2603.27277, two workshop papers (CEUR-WS Vol-4312 paper 35 and Vol-4284 paper 4), GDS Agent 2508.20637.
- **Titles only, NOT CHECKED:** iQUEST 2506.01784, MARS 2607.14561, RouterKGQA 2603.20017, RJE 2510.01257, Exemplar-Guided Planning 2510.15283, OpCredit 2610.21345, 2610.25384, CREDO 2611.01643, CoSTA 2610.38450, 2603.01853, TKG-Thinker 2602.05818, Temp-R1 2601.18296, 2511.11770, 2509.26383, 2508.01815.

## 5. Do the three named papers already do what we want?

| Paper | Read | Verdict |
|---|---|---|
| [2611.05953v1](https://arxiv.org/abs/2611.05953) (survey, November 4, 2026) | Full main text; reference list only searched | **No, but the closest review.** It asks how what an agent sees in a graph guides its next step and its stopping. It covers papers up to August 20, 2026, and says that it is not an exhaustive list. It concludes that existing comparisons "do not establish a general policy for choosing observations or computations and deciding when to stop". No experiments of its own, no business focus, nothing on run-to-run differences. A title search in it found none of ten behaviour papers I checked, for example AgentHop, TraceBound, CodeCompass, GraphEcho and The Path Matters. Its advice on logs is useful: save the choices on offer, the choice made, the inputs, the result and the reason for stopping. |
| [2605.15109](https://arxiv.org/abs/2605.15109) (Why Neighborhoods Matter) | Full main text | **No.** One question only (do the cited things explain the answer?), 30 public questions, one model, one small graph, no repeats, nothing on steps or stopping. |
| [2506.18019v2](https://arxiv.org/abs/2506.18019v2) (Graphs Meet AI Agents, 2025) | Main text of v2 | **No.** It sorts papers by how graphs help planning, tool use, memory and teams of agents. It reports no measurements of how agents behave on a graph, and itself says that graph-centred tests for agents are lacking in complex settings. |

## 6. The plain-word questions

**Has anyone studied this?** Yes, see section 3. The best single models for us are AgentHop (stopping), TraceBound (empty and repeated calls), LLM-WikiRace (extra steps and loops) and The Path Matters (path against answer).

**What did they find, in one line each?**
- Agents waste steps: loops, repeats and empty look-ups are common, and go with wrong answers.
- Each model family has a habit: some stop too early, some keep searching.
- A right answer does not mean a right path.
- Some agents ignore the graph even when told to use it.
- Agents mostly believe what the graph says, also when it is false.
- The same agent does clearly worse on a larger, less tidy version of the same graph.

**What is still open?**
1. Real, messy business data.
2. The same agent on graphs built by different frameworks from the same source of **real** records (on made-up files the July study 2607.26497 did it).
3. What a *missing* fact does to steps and stopping, not only to the score.
4. All these behaviours in one test, with repeats.

**Does the main study already cover part of it?** Partly (see note 15).

| Behaviour | Already in the main study? |
|---|---|
| Shortest path in each graph; was the right evidence reached | Yes, "hops" |
| Same answer on repeat | Yes, "consistency" |
| Steps, tokens, seconds | Yes as totals, not step by step |
| Same *path* on repeat, when it stops, dead ends, loops | No |
| Answers without looking at the graph; behaviour on a missing fact | No |

**Which extra log fields cost almost nothing?** Save them from the first run, they cannot be added later:
- run, question, build and framework number; model name and version; settings; time; cache on or off
- every call in order, with its inputs
- for every call: number and IDs of the results, empty or error, IDs of things and source texts actually shown to the model
- tokens in, out and cached, and seconds, for every step
- why it stopped: answered, said "not in the data", step limit, error
- final answer and the IDs it cites
- once per question: the model's answer with no graph at all (a tiny extra cost)

## 7. The smallest useful agent test

**Set-up.** One cheap agent with four tools (search node, list neighbours, read source, answer). It walks the graphs that the frameworks have already built, all in the common export form of note 15. No new build is needed. The same prompt, tools, result size and step limit (15) for every graph. Model-reply cache off.

**Questions.** 120: 80 that can be answered (spread over 1, 2 and 3 or more needed hops) and 40 whose needed fact is not in the source. Choose the 40 from things that the source really does not contain; then nothing has to be rebuilt.

**Repeats.** 3 per question and graph. With five graphs: 120 x 5 x 3 = **1,800 runs**. Repeats show steadiness; they do not count as extra questions.

**Six measures a program can compute from the logs**

| Measure | Formula | Note |
|---|---|---|
| 1. Extra steps | link moves used minus shortest distance in that graph | only for runs that reached the target; always show the share that reached it, or a bad graph looks good |
| 2. When it stops | E = first step by which all the right evidence had been shown; A = step of the answer. Too early: answered, evidence reachable but never shown. On time: A - E is 0 or 1. Too late: A - E is 2 or more. Step limit hit: its own group | report "not reachable in this graph" apart; that is the graph's fault, not the agent's |
| 3. Same path twice | average over pairs of runs of 1 - (edit distance of the two lists of visited things / longer list) | 1 = same path. For three runs there are three pairs |
| 4. Dead ends and loops | dead-end share = calls that return nothing, or nothing new / all calls. Loop = the same thing expanded twice in one run | also: share of runs that still reach the evidence after a dead end |
| 5. Answers without looking | share of answers given with no neighbour call and no source call | second check: the answer value never appears in any tool reply. Compare with the no-graph answer |
| 6. Missing fact | on the 40: share that says "not in the data"; share that invents an answer; extra steps against the 80 | also count wrong "not in the data" on the 80, or an agent that always refuses would win |

**Tokens and cost (my estimate, to be checked with a pilot of 10 questions).** About 6 steps, 30,000 tokens in and 1,500 out per question. Published agents range from 1.7 to 19 calls, and one used 48,000 tokens, so the true figure could be two to three times higher. With the prices in `work/numbers/cost.py`:

| Model | Per question | All 1,800 runs |
|---|---|---|
| Claude Haiku 5.5 | $0.004 | about $7 |
| DeepSeek flash, off-peak | $0.005 | about $10 |
| Claude Sonnet 5.6 | $0.075 | about $135 |

**What the numbers can show.** With 80 questions a share is known to about +/-11 points per graph, with 40 to about +/-15. Large differences will show, small ones will not. Compare graphs question by question, since all get the same questions.

**Traps**
- "Read source" lets the agent answer from the text and not from the graph. Add, if possible, one arm with text search and read source only (360 more runs, about $1.40 on Haiku). Without it we cannot say that the graph helped.
- GraphRAG's community summaries are not reached by these four tools. So the test judges the **graph**, not the whole framework.
- The graphs differ in kind. If LinearRAG is one of the five (note 12), its graph has, as far as I remember, no named links between things, only things, sentences and passages (from memory, check it). "List neighbours" then returns something different, so compare extra steps only against the shortest path in the same graph, never raw steps between graphs.
- Double names in a graph make "right thing reached" hard to score. Agree on the matching rule first.
- Behaviour belongs to the model as much as to the graph (AgentHop). With one model, write "this agent", not "AI agents".
- The setting of the model's randomness is not free in newer models (see note 15). Report it.

## 8. Frank view: one report or too big?

**The money is small; the work and the explaining are not.** The common export, the answer keys with evidence, the matching rule and the check of 40 missing facts are the real cost.

It fits in one business report if:
- one agent, one model, 120 questions
- at most two pages in the text, the six measures in an appendix table
- two headline findings only
- it starts only after the main comparison is finished, and is dropped first if time runs short

It makes the report too big if it gets several models, false facts, or its own theory of agents. That is a separate paper.

**The two findings a manager would care about**
1. **When the fact is not in the data, does the AI say so or make something up, and does the graph change that?** This is the risk question.
2. **How many wasted steps does each graph cause, and does the AI get to the answer the same way each time?** This is the cost and trust question.

## 9. One future study

Two or three AI models walk graphs from the five builders on real, messy business data. Some facts are removed and some are made wrong on purpose. Measure steps, stopping, and how often the AI believes a false fact.
