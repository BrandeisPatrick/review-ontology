# 14. The closest existing comparisons of knowledge graph frameworks

*First proposal. What counts now stands in the goal (`plan/GOAL.md`) and the scoring sheet (`plan/scoring.md`).*

Date of search: December 27, 2026 (New York). Nothing was run, bought, signed up for or sent.

## How to read this note

- **OPENED** = I downloaded the full text and read the abstract, setup, main result tables and limits. I did not read every appendix line.
- **NOT CHECKED** = known only from a search result. Do not cite before opening it.
- **MAKERS' OWN CLAIM** = the authors built or sell one of the systems being compared.
- Numbers from different papers cannot be compared with each other. Data, models and scoring differ.
- Search limits: the arXiv search service refused my requests, so I used general web search plus direct downloads. A very recent paper (November and December 2026) could have been missed.

"Plain search" below means vector search (finding passages with similar meaning) or full text search (BM25, matching the words themselves).

## Short answer

1. I found no study that compares several named graph frameworks on real, messy business data and reports right answers, cost, hops and consistency together. Each piece exists on its own. The combination was not found.
2. On company-like data, plain full text search or a searching agent usually beat the graph frameworks. This happened in three separate papers. A graph built from clean registry or filing fields did beat plain search, in two papers by the graphs' own makers.
3. Differences under about 5 points are common and are often noise. Several headline wins disappeared when answer length, answer format or token budget was made equal.

## Part A. The closest papers

### A1. Summary table (all OPENED)

| # | Paper | Date | Data | Graph frameworks | Plain search included | Questions | Did plain search win? | Cost | Hops | Consistency |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [BM25 Wins at Scale](https://arxiv.org/abs/2607.26497) | Jul 2026 | Invented company, 511,959 documents | MS GraphRAG, LightRAG, HippoRAG 2, LinearRAG | BM25, vector, file-searching agent | 500 | **Yes, BM25 beat every graph** | Yes, tokens | No (model calls only) | No, one run each |
| 2 | [HERB](https://arxiv.org/abs/2506.23139) | Jun 2025 | Invented software company | MS GraphRAG, HippoRAG 2, proposition graph | Vector, vector+BM25, agent | 815 answerable, 699 unanswerable | **Yes, vector+BM25 and the agent** | Not in the parts read | No | No |
| 3 | [When Does Graph RAG Pay Off?](https://lup.lub.lu.se/student-papers/record/9239602) (master's thesis) | Jun 2026 | **Real** Swedish water treatment documents, plus GraphRAG-Bench | LightRAG only, 3 versions | Vector, vector+BM25, reranking | 109 real, 300 per benchmark set | **Nearly a tie** | Yes, tokens | No | Yes, spread over 5 runs |
| 4 | [KG Metadata Enrichment (SEC filings)](https://arxiv.org/abs/2610.37728) | Oct 2026 | **Real** SEC filings, 167,050 filings | One home-made graph, no named framework | Vector, **SQL** | 20, asked 3 times | No. The graph won overall. SQL won totals and nearly tied on identity questions (14 against 15 of 15) | Yes, tokens | No (question types only) | Yes, 3 tries |
| 5 | [Agentic GraphRAG, Swiss registry](https://arxiv.org/abs/2605.18770) | v3 Sep 2026 | **Real** Swiss company registry, 5 million nodes | One home-made graph, no named framework | Vector, full text, both | 300 automatic, 60 by hand | No, graph far ahead | No, tokens not logged for main runs | Partly, tool calls per question | I found no repeated runs |
| 6 | [Lightfoot](https://arxiv.org/abs/2611.11010) | v4 Dec 2026 | Wikipedia sets, plus a **real** 30,000 product catalogue | HippoRAG 2, LightRAG, fast-graphrag, RAPTOR, MS GraphRAG, Lightfoot | Vector, with and without reranking | 300 to 1,000 per set; 500 shopping searches | Not on multi-hop; close on HotpotQA | Yes, dollars and seconds | No | Yes, answers run twice |
| 7 | [GraphRAG-Bench](https://arxiv.org/abs/2506.05690) (ICLR 2026) | v3 Feb 2026 | Novels and medical guidelines | 7 main (MS, HippoRAG 1 and 2, LightRAG, Fast, RAPTOR, Lazy), more in the appendix | Vector, with and without reranking | See the paper | Equal on simple facts, behind on harder ones | Yes, tokens and time | No. It argues hop count is a poor measure of difficulty | No |
| 8 | [RAG vs. GraphRAG](https://arxiv.org/abs/2502.11371) | v4 Nov 2026 | Wikipedia, news, meetings, long documents | Triplet graph, MS GraphRAG local and global, HippoRAG 2, RAPTOR | Vector | Standard public sets | Split by question type | Yes, tokens | No | No |
| 9 | [In-depth Analysis, Unified Framework](https://arxiv.org/abs/2503.04338) | v2 Apr 2026 | 11 public sets | About 10, including GraphRAG, LightRAG, HippoRAG, RAPTOR | Vector, and no search at all | 125 per open-ended set | Often beat LightRAG and GraphRAG | Yes, tokens and time | No | No |
| 10 | [How Significant Are the Real Performance Gains?](https://arxiv.org/abs/2506.06331) | v2 Aug 2026 | University textbooks | MS GraphRAG, LightRAG, FastGraphRAG | Vector | 150 | Beat LightRAG once judging was fair | No | No | Yes, 25 judging rounds |
| 11 | [Do We Still Need GraphRAG?](https://arxiv.org/abs/2604.09666) | Apr 2026 | Wikipedia-type sets | HippoRAG 2, LinearRAG, HypergraphRAG, RAPTOR, MS GraphRAG | Vector, inside agents | Public sets | Level on simple questions, behind on multi-hop | Yes, dollars per 1M tokens | No (search depth) | Small spread table |
| 12 | [Is GraphRAG Needed?](https://arxiv.org/abs/2606.25656) | Jun 2026 | Biomedical half-text, half-graph set (STaRK-Prime) | Home-made, 3 versions | Vector, agent | Scores fit about 109 (my inference) | **Yes, by a little** | Yes, tokens | No | No |
| 13 | [Graph retrieval for industrial graphs](https://arxiv.org/abs/2606.06003) | Jun 2026 | Invented aerospace supply chain, 46 nodes | LightRAG, plus home-made | Vector, TF-IDF, agent | 11, then 23 | No | Speed only, in the parts read | Agent steps, average 5.3 | Scoring repeated, not answers |
| 14 | [Cross-meeting questions](https://arxiv.org/abs/2611.41208) | Nov 2026 | AMI, 4 staged design meetings | MS GraphRAG, HippoRAG, home-made | **None** | 32 | Cannot say | Answer length only | Used for question design | No |
| 15 | [RAGU](https://arxiv.org/abs/2607.11683) | Jul 2026 | Medical, Wikipedia-type sets | RAGU, HippoRAG 2, LightRAG | Vector | Public sets | Beat LightRAG in all six columns of the multi-hop correctness table | Yes, appendix | No | No |
| 16 | [Aethel](https://arxiv.org/abs/2607.24826) | Jul 2026 | **Real** filings and earnings papers, 4,123 pieces | One home-made graph | BM25, vector, fused | 40 | **Yes, BM25** | No | No | Data resampled 5 times |

### A2. Details that matter most

**1. BM25 Wins at Scale. OPENED.**
- Authors: University of Science and Technology of China, Metastone Technology (a company) and a Beijing research centre. I saw no graph product among the compared systems that belongs to them.
- The dataset, EnterpriseRAG-Bench, is **invented** company data. Its makers, Onyx, sell workplace search, and they say plainly that it is synthetic.
- Answer model: Qwen3.6-27B, temperature zero. Same reader for all.
- Scores at the smallest size (1,144 documents): file-searching agent 77.4, BM25 74.7, HippoRAG 2 66.2, vector 58.1, LightRAG 48.0, LinearRAG 46.2, MS GraphRAG 45.9.
- At 131,876 documents: BM25 55.2, HippoRAG 2 41.0. At full size: BM25 50.5, vector 29.9.
- Largest size each graph completed: LightRAG 2,254 documents, MS GraphRAG 8,750, HippoRAG 2 131,876.
- Building cost at the smallest size: BM25 none, HippoRAG 2 7.5M tokens, LightRAG 34.6M, MS GraphRAG 35.1M.
- The file agent used 39 times more tokens per question than BM25.
- An agent that uses BM25 was best at full size on a 150-question sample: 69.4, against 54.8 for BM25 alone and 36.9 for the raw file agent.
- Weak spots: invented data; each system was run once per question; the distractors punish "similar meaning" search; company text has exact names that suit BM25. Reworded questions cut BM25 to 63.9 at the smallest size, still ahead of vector at 51.8.

**2. HERB. OPENED.** Salesforce AI Research. Salesforce sells business software, and one graph method tested (proposition graph) cites a paper by HERB's own lead author.
- GPT-4o answers and judges. Average scores: agent 32.96, vector+BM25 20.61, proposition graph 17.25, HippoRAG 2 17.21, vector 16.77, RAPTOR 14.77, MS GraphRAG 10.31.
- With no documents at all, the model scored 4.55. That shows the questions could not be answered from memory.
- MS GraphRAG was best at spotting unanswerable questions (63.41%, against 25.32% for vector+BM25).
- The agent also had eight structured lookup tools. The graphs did not, so this is not a pure test of graph against no graph.

**3. Lund thesis. OPENED.** Erik Lundberg, supported by Backtick Technologies. No graph product interest seen. **This is the closest to a careful small study on real industry documents.**
- 109 questions approved by an expert, run 5 times.
- Correctness out of 10: LightRAG with vector search and reranking 7.21 ± 0.12; best plain pipeline 7.01 ± 0.25; vector with reranking 6.86 ± 0.14; plain vector 5.65 ± 0.15; LightRAG alone 5.20 ± 0.08.
- The best LightRAG version used about 4 times the input tokens (24,447 against 6,555).
- The author says the 0.20 gap is inside the noise, and that reranking, not the graph, did most of the work.

**4. SEC filings study. OPENED. MAKER'S OWN CLAIM.** Single author, who designed the graph and wrote the questions. He calls this "the most serious threat".
- One model, DeepSeek V4 Flash. Solved on all three tries: graph 16 of 20, SQL 10, vector 3.
- Tokens: graph 520,929, SQL 144,068, vector 118,185.
- SQL won the totals questions 15 of 15 against 6 of 15, for one twelfth of the tokens.
- All six confident false answers came from SQL mixing up people with the same surname.
- 9 of 60 question-and-system pairs changed label across three tries, even at temperature zero.
- One sentence added to the database description changed three of the four category results.
- The paper disagrees with itself in places. The abstract says a language model judged the answers, while the body says scoring was by fixed rules. Repair counts are 19 and 5 in one place, 34 and 7 in another. Ask or recheck before quoting those.
- The graph came from existing filing fields. It was not built by a language model, so it does not test GraphRAG-type frameworks.

**5. Swiss company registry. OPENED. MAKERS' OWN CLAIM.** ETH Zurich and Complexity Science Hub.
- GPT-4o mini answers, GPT-5 judges. On 60 hand-made questions, correctness was 0.83 for the graph and 0.26 for the best plain search.
- The plain search was simple, with a very small embedding model. The authors themselves say it is not a full baseline test. No SQL baseline, although the source fields are structured. No named framework.
- Mean tool calls per question: 1.27 (60-question set) and 1.67 (300-question set). This is the nearest thing to a "steps" measure on real business data.
- Human check of the judge: 40 items, agreement (kappa) 0.702.

**6. Lightfoot. OPENED. MAKERS' OWN CLAIM**, but unusually careful.
- Exact-match answers: Lightfoot and HippoRAG 2 not significantly different on any set. On MuSiQue: Lightfoot 40.6%, HippoRAG 2 38.8%, vector with reranking 34.8%, RAPTOR 32.0%, LightRAG 29.8%.
- Two identical runs of the answer step changed 3.8% to 6.0% of answers from right to wrong or back.
- On the real product catalogue it tested finding, not answering. The authors say so.
- It also reports "silent" failures in baselines: runs that finish but are quietly wrong.

**7. GraphRAG-Bench. OPENED.** Xiamen University and Hong Kong Polytechnic University. GPT-4o-mini.
- Novels, simple facts: vector with reranking 60.9, HippoRAG 2 60.1, LightRAG 58.6, MS GraphRAG 49.3.
- Novels, harder reasoning: HippoRAG 2 53.4, MS GraphRAG 50.9, LightRAG 49.1, vector with reranking 42.9.
- Medical, harder reasoning: HippoRAG 2 62.0, vector with reranking 58.6.
- Average prompt size on novels: vector 879 tokens, HippoRAG 2 1,008, MS GraphRAG local 38,707, LightRAG 100,832, MS GraphRAG global 331,375.
- No BM25 baseline in the main table.
- Another benchmark also uses the name GraphRAG-Bench ([2506.02404](https://arxiv.org/abs/2506.02404), textbooks). I downloaded it but did not study it: **NOT CHECKED**.

**8. RAG vs. GraphRAG. OPENED.** Michigan State, Oregon, Texas at Arlington, Meta, IBM.
- **The most useful single result for our design:** on MultiHop-RAG with Llama 3.1-70B, plain vector search scored 65.77 and GraphRAG 71.17. When vector search got the same number of tokens it scored 71.01. The gap fell from 5.4 points to 0.2.
- Combining both improved on the best single method by up to 6.4%.
- Swapping the order of two summaries sometimes reversed the judge's choice.

**9. In-depth Analysis. OPENED.** Chinese University of Hong Kong, Shenzhen, and Huawei Cloud. Llama-3-8B.
- On MultihopQA the model with **no documents** scored 49.0, vector search 50.6, LightRAG (hybrid) 50.3, RAPTOR 56.1. Where the model already does this well without documents, a test says little about the frameworks.
- On MuSiQue: vector 17.2, LightRAG (hybrid) 11.0, GraphRAG (local) 12.5.

**10. How Significant Are the Real Performance Gains? OPENED.** Wuhan University and Shanghai Jiao Tong University. See Part B.

**11. Do We Still Need GraphRAG? OPENED.** New York University Shanghai.
- An agent narrows the gap, but graphs stay ahead on multi-hop questions, by about 27 points on average.
- **Caution: this may not be a like-for-like test.** The paper says plain search used the whole 2018 Wikipedia, while the graphs were built from the context supplied with each question. A smaller pool is easier to search. I read this from the setup text and did not check the code.
- Building cost per 1M tokens: MS GraphRAG $13.19, RAPTOR $6.38, HippoRAG 2 $2.85, LinearRAG $0.

**12. Is GraphRAG Needed? OPENED.** Amazon Web Services and Cisco. AWS sells the services used.
- First answer correct: plain search with neighbour facts written into the documents 69.7%, agent with one search tool 68.8%, best graph version in the main table 65.1%, graph built by a language model 56.0%.
- Lesson: writing the one-step links into each document gave plain search most of the benefit.

**13. Industrial graphs. OPENED. MAKER'S OWN CLAIM.** Siemens Digital Industries Software, single author. 46 nodes and 11 questions designed with the system. The first-version score of 11 out of 11 is, in the author's words, a ceiling effect. On correctness LightRAG got 3 of 11.

**14. Cross-meeting questions. OPENED. MAKERS' OWN CLAIM for one system.** University of Sydney. 32 questions. GraphRAG scored highest, but its answers averaged 265 words against 9 for HippoRAG. There was no plain search baseline.

**15. RAGU. OPENED. MAKERS' OWN CLAIM.** On 2WikiMultiHop its gap to HippoRAG 2 fell from 19.3 points to 5.5 when all systems were told to answer briefly.

**16. Aethel. OPENED. MAKER'S OWN CLAIM, against its own system.** Top-5 hit rate on 40 real-finance questions: BM25 0.65, vector 0.45, graph 0.425. On the 20 multi-hop questions: BM25 0.70, graph 0.60, vector 0.45. The graph won in tiny test pools and lost on the full set.

### A3. Consistency studies, not framework comparisons (OPENED)

- [Agentic Systems Need Multi-Run Evaluation](https://arxiv.org/abs/2611.31266), Adobe, October 2026. A live company system, 739 questions, 10 runs each. The right page was found in at least one run for 69.4% of questions, in every run for 50.9%, and per run 61.5%. It has no graph.
- [Drift Contracts for Stochastic Graph Views (GraphGuard)](https://www.vldb.org/pvldb/vol20/p594-wang.pdf), Renmin University, PVLDB 2026. Building a graph twice with the same text and settings (temperature 0.3) still gave different graphs, with only 57% of links shared on average between two builds, on a standard document set. Changing the prompt or labels changed more. 20 to 30% of rebuilt graphs made downstream answers clearly worse.
- [HyperSU](https://arxiv.org/abs/2606.28351), June 2026 (relevant tables only). MAKERS' OWN CLAIM. Whole-test scores over 9 runs moved by about 0.3 to 0.8 points (standard deviation).

### A4. Seen but NOT CHECKED

- [EffiRAG, When Is Graph Structure Worth Its Cost?](https://arxiv.org/abs/2609.18099): partly read. Makers' own claim of 57% lower cost than LightRAG on 120 open questions.
- [The Commercial Tax](https://arxiv.org/abs/2608.16096): abstract read. Says three of five audited systems do not disclose indexing cost.
- [LiteRAG](https://arxiv.org/abs/2609.10239), [LineageRAG](https://arxiv.org/abs/2608.16004), [post-graph-rag](https://arxiv.org/abs/2608.24921), [NGDBench](https://arxiv.org/abs/2603.05529), [RAGRouter-Bench](https://arxiv.org/abs/2602.00296), [Ontology Learning and KG Construction comparison](https://arxiv.org/abs/2511.05991).
- [GRADE](https://arxiv.org/abs/2508.16994) and [S-Path-RAG](https://arxiv.org/abs/2603.23512): report results by number of hops.
- [Code graphs, parsed against model-extracted](https://arxiv.org/abs/2601.08773): search result says it advises repeating the indexing.
- [Gothenburg thesis](https://gupea.ub.gu.se/handle/2077/89828): search result says graph retrieval lost about 31 points of consistency when questions were reworded. **Worth opening next**, because it bears directly on our consistency measure.
- [Schema discovery over tables and documents](https://arxiv.org/abs/2606.05415): abstract read. Makers' own claim.

## Part B. Known evaluation traps, and what careful papers do

| Trap | Evidence | What careful papers do | What we should do |
|---|---|---|---|
| Judges favour longer answers | A gap of 25 tokens in 200 gave a win-rate gap above 50% (paper 10) | Match lengths before judging | Ask for one short answer in a fixed form. Score by rules where possible |
| Judges favour a position | Swapping order sometimes reversed the result (papers 8, 10) | Judge both orders, allow ties | Score each answer alone against a known right answer. Avoid "which is better?" |
| Judges disagree with themselves | LightRAG against itself: 90% to 10% (paper 10) | Repeat judging, report the spread | Test every framework against itself first. The result must be a tie |
| Same model writes, answers and judges | Admitted by papers 5 and 13; also true of papers 2 and 10 | Second judge, human sample | Use a different model family as judge. Check at least 100 answers by hand, without showing which system wrote them |
| Different token budgets | Equal tokens cut a 5.4 point gap to 0.2 (paper 8). Prompt sizes ranged from 879 to 331,375 tokens (paper 7) | Token-matched arm | Report twice: each framework's normal setting, and one equal budget. Say where a cap is impossible |
| Different answer styles | Brief answers cut a 19.3 point gap to 5.5 (paper 15) | Same answer prompt for all | One shared answer step. Also report each framework's own answer step |
| Untuned or weak baselines | Paper 5 used a very small embedding model. Reranking alone lifted vector from 5.65 to 6.86 (paper 3) | Give the same reranker to all; tune on separate questions | Same embedding model and reranker for all. Same number of tuning tries. Publish the log |
| Data the model already knows | No documents 49.0, vector 50.6 (paper 9) | A no-documents arm | Run it. Remove or mark questions answered without documents. Change names or use recent data |
| Questions written from the graph, or by the graph's author | Papers 4, 5 and 13 | Fix categories in advance, including ones the graph should lose | Independent question writers who have not seen the graph. Lock questions before any run |
| Tiny or unequal test pools | Vector led at 100 pieces and lost badly at 4,123 (paper 16). Plain search and graphs appear to have searched different pools in paper 11 | Test several sizes | Same documents for every system, at two sizes or more |
| One run only | Papers 1, 7, 8 | Repeats at the graph-building level | Repeat both graph building and answering |
| Quiet failures | Baselines that finish but lose data (paper 6) | Check counts after every build | Log failed calls, skipped documents and empty answers. Count failures as wrong, and also show results without them |

## Part C. Plain answers

### (1) What is still open?

**The exact combination has not been done, as far as I could find.** What exists:

- Several named frameworks side by side: yes, on novels, textbooks, Wikipedia and invented companies.
- Real business data: yes, but with one home-made graph (papers 4, 5, 16), one framework (paper 3), or finding without answering (paper 6).
- Cost: now common. It is not new by itself.
- Consistency: measured in a few places, but not across several frameworks on business data, and not split into graph rebuilds and answer repeats.
- **Hops to the right node: nobody I read reports it as a result.** Papers use hops to describe how hard a question is, or count tool calls. This is the most open measure and also the hardest to define fairly.

**Honest limits on the claim.** We cannot say "first comparison of graph frameworks", "first on company data" or "first to measure cost". A safe sentence is: "We found no earlier study that compares several graph frameworks on real business records and reports right answers, cost, steps to the right record and consistency together."

**A warning about hops.** These frameworks do not all walk a graph. HippoRAG 2 spreads scores over the whole graph at once, MS GraphRAG global reads summaries, and LightRAG matches keywords and then takes one step. So "hops" needs two numbers:
- **Shortest path:** the number of links between the starting node and the right node in the graph each framework built. Record "not reachable" as its own result.
- **Search steps:** the number of search calls before the right record appears.
Plain search and SQL have no path. Give them search steps only, and write "does not apply" for the first number.

**What could spoil the novelty:** paper 1 could be repeated on real data quickly, and its authors say their size ladder is reusable. Search again just before publishing.

### (2) Which baselines must be in?

| Baseline | Needed? | Why |
|---|---|---|
| BM25 full text | **Must** | Beat every graph in paper 1 and led in paper 16. Leaving it out would be the first complaint |
| Vector search with reranking | **Must** | The standard comparison. Without reranking it looks weaker than it is |
| BM25 + vector + reranking | **Must** | Real companies use this. In paper 3 this kind of stack nearly tied the best graph |
| Agent searching with BM25 | **Must** | Best at full size in paper 1. If only one agent fits, choose this over raw file search |
| SQL over the tables | **Must, if any data is tables** | Beat the graph 15 to 6 on totals in paper 4. Give it a full description of the tables |
| No documents at all | **Must** | Very cheap. Shows what the model already knows |
| Agent over raw files | Good to have | Best on small sets, costly on large ones |
| Plain search with linked facts written into each record | Good to have | Beat the graph in paper 12. It tests whether the graph is needed, or only the links |

Also report plain search at the same token budget as the graphs.

### (3) What effect sizes and noise should we expect?

**Effect sizes seen**
- Between good graph frameworks: often 0 to 5 points.
- Good graph against plain search on public multi-hop sets: usually about 3 to 18 points for the graph (papers 6, 7, 15). Paper 11 reports an average of 27, but see the caution below.
- On company-like data: 8 to 29 points **against** the graphs compared with BM25 (paper 1, smallest size).
- On real records with clean identifiers, the graphs' own makers report wins of 50 points or more over plain search (papers 4 and 5). Treat these as a ceiling, not an expectation.

**Noise seen**
- Same graph, answers run twice: 4 to 6% of answers change (paper 6).
- Three tries per question: 9 of 60 pairs, or 15%, not stable (paper 4).
- Live agent system: 18.5 points between "right at least once" and "right every time" (Adobe).
- Whole-test score between runs: about 0.3 to 0.8 points (HyperSU, large sets), or 0.08 to 0.25 on a 10-point scale (paper 3, 109 questions).
- Rebuilding the graph: only about 57% of links are shared between two builds of the same text (GraphGuard, temperature 0.3). How far this moves the final score of GraphRAG, LightRAG or HippoRAG 2 was not measured in anything I read. **Our pilot must measure it.**

**What this means for the number of questions (my own calculation, not from a paper)**

I worked backwards from the published error ranges in papers 1 and 6 to see how much two systems differ from question to question. I then used the standard formula for two systems answering the same questions, with an 80% chance of detecting a real gap.

| Real gap to detect | One planned comparison | Ten comparisons (all pairs of five frameworks) |
|---|---|---|
| 5 points | about 400 to 850 questions | about 700 to 1,440 |
| 10 points | about 100 to 210 | about 175 to 360 |
| 15 points | about 45 to 95 | about 80 to 160 |

**Recommendation**
- **300 questions**, locked in advance, spread evenly over question types: single fact, 2 links, 3 or more links, totals and counts, and "no answer exists". This can support claims about gaps of roughly 10 points overall.
- Do **not** claim a winner inside one question type unless the gap is very large. With 60 questions, one score alone is uncertain by about 12 points either way.
- If only 200 questions are possible, name a few main comparisons in advance instead of testing every pair.
- **Repeats: 3 separate graph builds per framework, and 3 answer runs on each build** (9 answers per question). If money is short, keep the 3 builds and cut answer runs before cutting questions. More repeats do not replace more questions.
- Report three consistency numbers: right on average, right every time, and share of questions whose answer changed. Separate rebuild noise from answer noise.
- Report the uncertainty range on every gap and correct for the number of comparisons. Call gaps under 5 points "no clear difference".
- Run a pilot of about 40 questions first. Use it to replace my noise estimates with our own, then fix the final number before the main run.

## What I could not settle

- Whether a December 2026 paper has just filled the gap. The arXiv search service was not usable.
- How much whole-graph rebuilds change the final score of the main frameworks.
- Whether any vendor has unpublished tests on real customer data.
