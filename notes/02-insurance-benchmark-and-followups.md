# 02. The insurance benchmark (16% to 54%), its follow-ups, and cases where ontologies did not help

Date: 2026-12-27. Reading only: no model was run. "My calculation" means I worked it out from published numbers or published result files.
"NOT CHECKED" means I saw it only in a search result or could not open the source.

Words used here. **KG** = knowledge graph. **SQL** = the usual database query language; **SPARQL** = the query language of RDF knowledge graphs. **DDL** = the bare list of tables and columns. **Semantic layer** = a file of agreed business measures and joins, sold by dbt, Cube, AtScale and others. **RAG** = looking up text passages and giving them to the model.

## 1. What changes our plan

1. **The 16% to 54% result mixes two things: extra business facts, and the graph that carries them.** The graph arm was told which code means "agent" and which means "policy holder". The SQL arm was not. 19 of the 43 questions need an agent or policy holder.
2. **In dbt Labs' own published re-run, the whole 2023 gap sits in the 4 questions that mention an agent or policy holder** (section 3.2): 0% against 76.3%. On the other 7, SQL and semantic layer both scored 51.4%. The benchmark's own data folder has a lookup table that explains the codes (`Party_Role.csv`: AG = Agent, PH = PolicyHolder), but the table list shown to the model leaves it out.
3. **I found no study that gives the same business facts once as plain text and once as an ontology, on business tables.** This is the most useful open question, and cheap to add: one more arm, "same facts, plain data dictionary".
4. **43 questions is thin and 11 is far too few.** With 11 questions, most gaps of 6 to 16 points cannot be told from chance.
5. **The insurance data can be reused (Apache 2.0) but is not messy**: 2 policies, 2 claims.
6. **Ontologies drafted by AI and not checked by people gave no reliable gain** in the best independent test (OntologyBench). Test "checked by a person" and "AI draft" separately, and record the hours.
7. **Query language can swamp the ontology effect.** In an independent test on identical data, SQL scored 47% and SPARQL 3% without examples.

## 2. Task A: arXiv 2311.07509, read in full

Source: https://arxiv.org/abs/2311.07509 (v1, 13 Nov 2023; Sequeda, Allemang, Jacob). Paper licence CC BY 4.0 (arXiv page).
Data and code: https://github.com/datadotworld/cwd-benchmark-data

### 2.1 Design

| Item | What they did |
|---|---|
| Schema | OMG Property and Casualty model: 199 tables in total, **13 used** |
| Questions | 43 in the paper (12 / 11 / 10 / 10 per group). The repository file lists 44 question items |
| Groups | Easy or hard question, crossed with few tables (0 to 4) or many tables (more than 4) |
| Model | GPT-4 only, no examples, temperature 0.3, run 20 Sep to 13 Oct 2023 |
| SQL arm | Prompt = DDL + question |
| KG arm | Prompt = ontology (OWL, in Turtle) + question + one line on how to call the mapped data; the SPARQL is run by data.world's own software |
| Score | Share of runs whose result matches the reference answer, averaged per question, then over questions. Partly right = wrong |
| Not reported | Number of runs per question, cost, speed, hours to build the ontology and mapping |

### 2.2 Numbers (their Table 1) and how sure we can be

| Group | Questions | SQL | KG | Rough 95% range SQL | Rough 95% range KG |
|---|---|---|---|---|---|
| All | 43 | 16.7% | 54.2% | 8 to 30% | 40 to 68% |
| Easy question, few tables | 12 | 25.5% | 71.1% | 9 to 54% | 43 to 89% |
| Hard question, few tables | 11 | 37.4% | 66.9% | wide | wide |
| Easy question, many tables | 10 | 0% | 35.7% | wide | wide |
| Hard question, many tables | 10 | 0% | 38.5% (text says 38.7%) | wide | 16 to 68% |

- Ranges are Wilson intervals with the question as the unit (my calculation). The group scores correctly average to 16.7 and 54.2.
- Second method: I read the per-question scores off their Figure 7 (they reproduce 16.69 and 54.21) and resampled questions. SQL 8 to 27%, KG 42 to 66%, **difference 37.5 points, range about 22 to 52**.
- 28 of 43 questions scored exactly 0% with SQL; 6 of 43 did with the KG.
- So the gap is not luck **on this test**. The range says nothing about other companies: it is one tiny database, one model, one team.

### 2.3 Is the comparison fair? No, not as a test of "graph against no graph"

Checked in the repository files (`ACME_small.ddl`, the ontology, the R2RML mapping and the question file).

| What the KG arm gets | What the SQL arm gets |
|---|---|
| Classes `Agent` and `PolicyHolder`; the mapping hard-codes `party_role_code = 'AG'` and `'PH'` | A column `Party_Role_Code varchar(20)`. The DDL never says which codes exist, and leaves out the lookup table that does (`Party_Role`, present in the data folder with "AG, Agent" and "PH, PolicyHolder") |
| Joins already worked out (loss payment, reserves, premium) and a monthly calculation. 39 mapping entries use hand-written SQL, 23 point straight at a table | Must work out all joins itself |
| Business names such as `claimNumber` | Names such as `Company_Claim_Number` beside `Claim_Identifier` |
| A complete path from policy to person | The DDL points to tables it does not list (for example Agreement, Party, Party_Role), although their data files are in the repository |

- **19 of 43 questions mention an agent or policy holder**, 9 of the 10 in "easy question, many tables", where SQL scored 0%.
- The same team wrote the ontology, the mapping and the questions.
- The authors partly concede this: "One can argue that this is a predictable result given that the SPARQL query over a Knowledge Graph representation of the SQL database contains all the required context."
- There is no arm with the same facts in plain words. The query language also differs between arms.
- Equal in both arms: model, temperature, no examples.
- The data files are tiny (2 policies, 2 claims, 4 role rows, 6 coverage rows), so a wrong query can match by luck, and nothing is messy.

### 2.4 Who made it, who gains

- All three authors worked at **data.world**, which sold a data catalogue built on a knowledge graph. The paper advises firms to invest in "a data catalog platform with a knowledge graph architecture".
- Owner now: **ServiceNow**. Agreement announced 7 May 2025 (https://newsroom.servicenow.com/press-releases/details/2025/ServiceNow-Enhances-Its-Workflow-Data-Fabric-With-New-Ecosystem-to-Power-AI-agents-and-Workflows-With-Real-Time-Intelligence/default.aspx); completed **July 2025**, called "not material", no price given (quarterly report, https://s205.q4cdn.com/916135447/files/doc_financials/2025/q3/Q3-2025-10-Q.pdf).
- **Licence of code and data: Apache License 2.0** (`LICENSE.txt` in the repository). Business use is allowed. I did not check the licence of the underlying OMG model.

## 3. Task B: follow-ups on the same insurance data

### 3.1 Overview

| Study | Who, and what they sell | Test | Result | Caveat |
|---|---|---|---|---|
| Allemang and Sequeda 2024, https://arxiv.org/abs/2405.11706 | data.world; the method is in its product | Same 43 questions, GPT-4; the ontology checks the query and the model repairs it, up to 3 times | 72.55% right, 8% "don't know", 19.44% wrong | SQL got no such repair loop. Without repairs the KG arm scored **42.88%**, not 54.2% (scoring differs, so not strictly comparable) |
| dbt Labs 2023, https://roundup.getdbt.com/p/semantic-layer-as-the-data-interface | Sells a semantic layer | 11 questions | 83% on the 8 it could answer | Left out the many-table questions |
| dbt Labs 2026, https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026 | Same (now merged with Fivetran) | Same 11 questions, 20 runs each | See 3.2 | Results are public, so checkable |
| Lucy 2024, https://arxiv.org/abs/2407.05153 | VMware Research (Broadcom); no KG product tested | 45 questions, GPT-4 | Bare DDL 9 right; DDL + column descriptions 13; their tool **30**; data.world's KG 24 (count taken from the 2023 paper) | **Repeats the low SQL score independently.** A non-graph tool did at least as well as the KG. They repaired missing tables |
| Yi Ai, Aug 2026, https://arxiv.org/abs/2608.16663 | Single author, employer not seen | 38 questions, 3 runs, GPT-5.6-luna | Right on all 3 runs: bare DDL 21 of 38 (55.3%), ontology + fixed query builder 37 of 38 (97.4%). On all 44: 50.0% and 86.4% | Exclusions chosen after seeing results; built while looking at these questions; the baseline lacked the business facts. The author says so |
| Bodo.ai (PyDough), Sep 2026, https://www.bodo.ai/blog/how-pydough-reached-100-accuracy-on-dbts-semantic-layer-benchmark | Sells the tool | dbt's 11 questions | 220 of 220 | Seller's own test; 11 questions |

**I found no independent repeat of the graph (SPARQL) arm with newer models.**

### 3.2 Does the gap shrink with better models? dbt's published results, re-analysed

Source: results file in https://github.com/dbt-labs/dbt-llm-sl-bench (Apache 2.0). SL = dbt's semantic layer. Ranges are mine, resampling the 11 questions.

| Model | Tables | SQL | SL | Gap | 95% range |
|---|---|---|---|---|---|
| GPT-4 (2023) | raw | 32.7% | 60.5% | +27.7 | -9 to +62 |
| Sonnet 4.6 | raw | 64.5% | 72.7% | +8.2 | -29 to +46 |
| GPT-5.3-codex | raw | 64.5% | 72.7% | +8.2 | -37 to +54 |
| Sonnet 4.6 | tidied first | 90.0% | 98.2% | +8.2 | -5 to +28 |
| GPT-5.3-codex | tidied first | 84.1% | 100% | +15.9 | 0 to +38 |
| Opus 5 | tidied first | 88.9% | 100% | +11.1 | 0 to +29 |
| GPT-5.6-sol | tidied first | 90.9% | 100% | +9.1 | 0 to +27 |
| GPT-5.6-luna | tidied first | 89.5% | 83.6% | **-5.9** | -29 to +20 |

**Splitting the same results by whether the question needs the agent or policy-holder code (my calculation, made after seeing the data, so a lead and not a proof):**

| Model, raw tables | 7 other questions: SQL / SL | 4 role questions: SQL / SL |
|---|---|---|
| GPT-4 (2023) | 51.4 / 51.4 | **0 / 76.3** |
| Sonnet 4.6 | 87.1 / 57.1 | 25.0 / 100 |
| GPT-5.2 | 90.7 / 57.1 | 6.3 / 100 |
| GPT-5.3-codex | 100 / 57.1 | 2.5 / 100 |

- In the 2026 raw-table runs of Sonnet 4.6, GPT-5.2 and GPT-5.3-codex, 211 of the 213 wrong SQL answers to role questions went to the right table but guessed the code: `'POLICY_HOLDER'`, `'PolicyHolder'`, `'AGENT'`. The data say `'PH'` and `'AG'`. No model can know that from the DDL.
- In 2023 GPT-4 also had other trouble: of 80 wrong answers, 47 used the code column without the right code, 24 never used the role table and 9 used it with no code. So the missing code is the main cause, not the only one.
- On tidied tables "How many policies have agents sold by agent id?" still scores 0% for SQL in every batch, including Opus 5 and GPT-5.6. For GPT-5.6-sol it is the entire gap.
- On raw tables and ordinary questions, plain SQL with a 2026 model **beats** the semantic layer, which cannot answer three questions needing too many joins.
- A one-line note on the codes, or adding the left-out lookup table, would probably close most of the gap that newer models still show. That is my inference; nobody has tested it here.
- Cost per question was about twice as high with the semantic layer (Opus 5: $0.089 against $0.037).
- dbt never re-tested the many-table questions, where SQL scored 0% in 2023.

### 3.3 Does written business context help on other data?

| Study | Independent? | Test | Without | With | What was added |
|---|---|---|---|---|---|
| BIRD 2023, https://arxiv.org/abs/2305.03111 | Yes, academic | GPT-4 | 34.9% | 54.9% | One sentence of evidence per question |
| GSK drug safety 2024, https://arxiv.org/abs/2406.10690 | User, not seller (GSK staff, GSK money) | 60 questions, GPT-4 | 8.3% | 78.3% | **A plain-language document** |
| Cube 2026, https://arxiv.org/abs/2604.25149 | **Seller** | 99 questions, 3 models | 45 to 51% | 68 to 69% | **A 4 KB text note.** Their fuller system with the same knowledge did not beat bare tables |
| LinkedIn 2025, https://arxiv.org/abs/2507.14372 | Own internal tool | 133 questions, one run, AI judge | 9% good | 48% good | Example queries and column descriptions. Adding business jargon did not help (49% without, 48% with) |
| OntologyBench Dec 2026, https://arxiv.org/abs/2612.10226 | Yes, university | 311 questions, 5 models | e.g. 86.5% (Opus 5.5) | 96.5% | **Human-checked ontology: +8.2 to +13.2 points. AI-built: -2.4 to +3.0, none significant** |
| CEUR 2026, https://ceur-ws.org/Vol-4293/paper60.pdf | University + webLyzard | 216 questions, about 300 tables | 77% (Gemma 31B) | 99.5% | Graph supplies the join path. Questions came from the same join list |
| BEAVER v3 2026, https://arxiv.org/abs/2409.02038 | Yes, academic | 812 tables, GPT-5.2 | 10.8% | 30.1% | All correct hints. Real company databases stay hard |
| Spider 2.0, https://arxiv.org/abs/2411.07763 | Yes, academic | o1-preview | 21.4% overall | n/a | No with/without test |
| DAQUV Dec 2026, https://arxiv.org/abs/2606.31041 | **Company system** | 547 Spider 2.0 tasks | n/a | 94.15% | Semantic layer made for each database. Authors: "Nor do we isolate the semantic layer's contribution"; the model is retired, so it cannot be repeated |

### 3.4 Vendor claims

| Claim | Who says so | What they sell | Sample | Can it be checked? |
|---|---|---|---|---|
| 16.7% to 54.2% | data.world (now ServiceNow) | KG data catalogue | 43 questions | Yes, files public. Unequal facts |
| 20% to 92.5% (https://www.atscale.com/wp-content/uploads/2024/08/Enabling-NLP-with-AtScale-Semantic-Layer-and-GenAI.pdf) | AtScale | Semantic layer | 40 questions, 3 runs, Gemini 1.5 Pro | Partly. The layer was built to hold the measures the questions need |
| 91.0% against 45.0% and 58.0% (https://www.databricks.com/blog/genie-genie-ontology-delivers-16-accuracy-less-half-tokens) | Databricks, with Turing | Genie Ontology | Number of questions not given; made-up company | No: rivals unnamed, test not public |
| "Hallucination-free" (https://www.stardog.com/news/stardogs-hallucination-free-answer-engine-brings-ai-insights-to-high-stakes-industries/) | Stardog | KG platform | None | No numbers given |
| "50% fewer hallucinations", "80% more truthful" (https://neo4j.com/llm) | Neo4j | Graph database | 510 questions in a study by the National Innovation Centre for Data, Newcastle (https://neo4j.com/whitepapers/nicd-reducing-hallucinations-graphrag/) | Not from the page: no baseline score, and it does not say who paid |
| LazyGraphRAG won all 96 comparisons (https://www.microsoft.com/en-us/research/blog/benchmarkqed-automated-benchmarking-of-rag-systems/) | Microsoft Research | Cloud and data tools | 200 AI-written questions, 1,397 news articles, AI judge | Partly. AI judges are biased here, see section 4 |
| Over 90% against 51% for GPT-4o | Snowflake | Cortex Analyst | 150 internal questions | NOT CHECKED (page refused access) |
| "60% to over 90%" | Graphwise (Ontotext + Semantic Web Company) | KG platform | Not known | NOT CHECKED |
| 315% return | Forrester, paid by Palantir | Foundry | 4 interviews | NOT CHECKED. I found no Palantir accuracy test with a method |

For ServiceNow itself I found no measurement beyond data.world's papers, and for Microsoft's Fabric ontology no accuracy figure.

## 4. Task C: where a graph or ontology did not help, or hurt

| Study | Independent? | What happened |
|---|---|---|
| OntologyBench 2026, https://arxiv.org/abs/2612.10226 | Yes | AI-built ontologies: no significant gain with any of 5 models, and sometimes misleading |
| SM3-Text-to-Query, NeurIPS 2024, https://arxiv.org/abs/2411.05521 | Yes (ZHAW) | Same data in four databases, no examples: SQL 47.05%, Cypher 34.45%, MongoDB 21.55%, **SPARQL 3.3%**. With 5 examples: 57.5 / 57.1 / 40.4 / 30.5. Older models |
| AWS + Cisco 2026, https://arxiv.org/abs/2606.25656 | Sellers of cloud tools, but the result goes against the fancier option | Medical graph data. **The same relations written as text beat the graph search: 69.7% against 64.2%** first answer right. Graph alone 13.8%. One dataset, about 109 questions (my inference from the scores) |
| Han et al., KDD 2026, https://arxiv.org/abs/2502.11371 | Mixed (universities, Meta, IBM) | Simple facts: plain RAG 64.8, best graph 63.0. Multi-step: 67.0 against 70.3. Building the graph took 41 to 57 times as long. Only 65.8% of answer items made it into the graph |
| Zeng et al. 2026, https://arxiv.org/abs/2506.06331 | Yes | With judging bias removed, LightRAG's reported 66.7% win rate fell to 39.1%. The AI judge gave 90 to 10 between two runs of the same method |
| GraphRAG-Bench, ICLR 2026, https://arxiv.org/abs/2506.05690 | Yes | Simple facts: plain RAG equal or close (60.9 against 60.1 on novels; 64.7 against 66.3 on medicine). Harder reasoning on novels: graph better (53.4 against 42.9) |
| BM25 Wins at Scale 2026, https://arxiv.org/abs/2607.26497 | University + a company | Up to 511,959 company documents. Keyword search 74.7 falling to 50.5; HippoRAG2 66.2 falling to 41.0, and it stopped at 131,876 documents. LightRAG full build estimated by the authors at "four instance-years" |
| Granter.ai 2025, https://arxiv.org/abs/2511.05991 | Own document, 20 questions | Ontology graph without source text 15 to 20%; with text 90%, the same as a graph without an ontology |
| CEUR 2026 (above) | University + webLyzard | Join graph hurt small models: Llama 3.2 3B fell from 32% to 6.5% |
| dbt Aug 2026 (above) | Seller | Semantic layer 5.9 points worse with the smallest model; not distinguishable from zero |

## 5. What a sceptical business reader may safely believe today

| # | Statement | Confidence |
|---|---|---|
| 1 | Writing down business facts (what codes mean, how terms are defined, how tables join) and giving them to the AI clearly improves its answers | High |
| 2 | Whether this needs a formal ontology or graph, rather than a plain data dictionary, has not been shown for business tables | High that it is open |
| 3 | "Three times more accurate" (16% to 54%) should not be expected elsewhere: tiny database, 2023 model, seller's own test, unequal facts | High |
| 4 | Newer models close much of the gap. What remains is mostly facts that are nowhere in the tables | Moderate (11 questions, seller's data) |
| 5 | A human-checked ontology helps even the newest models, by roughly 8 to 13 points in one good test | Moderate (one study) |
| 6 | An ontology drafted by AI and left unchecked does not reliably help | Moderate (one study) |
| 7 | Graph-based text search can help questions that join several facts, does little for simple lookups, and costs far more to build | High |
| 8 | "Hallucination-free" and most vendor percentages are unproven | High |
| 9 | What an ontology costs to build and keep up is almost never measured | High |

**When not to bother, on today's evidence:** few tables, clear names, simple lookups. Start with a page of written definitions and codes.

## 6. Suggestions for the plan

- Arms: (a) nothing; (b) **the same facts as plain text**; (c) small home-made ontology; (d) ready-made ontologies. Arm (b) is what earlier work lacks.
- Before any run, list every fact each arm receives and make the lists match, or report the difference.
- Keep one query language for all arms, or report its effect separately.
- Count uncertainty over questions, not runs. 20 runs of 11 questions is still 11 questions.
- Use enough rows that a wrong query cannot match by luck.
- Log hours and money spent on each ontology.
- Include keyword search and plain RAG if text documents are used.
- Prefer checking answers against known results over an AI judge.

## 7. Could not check

- Runs per question in 2311.07509 (not stated), and which SQL score pairs with which KG score in Figure 7 (columns are sorted separately). My range treats them as unpaired; other pairings give 28 to 47 up to 17 to 57.
- Figure 7 values were read from the image by me.
- Licence of the underlying OMG insurance model; data licences of BEAVER, LinkedIn, GSK and CEUR data. The BEAVER paper is CC BY-NC-ND 4.0 (its PDF); that is the paper, not necessarily the data.
- Licence of OntologyBench: not covered here.
- Snowflake, Graphwise, Forrester/Palantir figures (seen only in search results), and LinkedIn's customer-service graph claim of 28.6% faster resolution (https://arxiv.org/abs/2404.17723, NOT CHECKED).
- Who paid for the Neo4j/NICD study, and its baseline.
- Whether the semantic layer's wrong answers in dbt's data were refusals or wrong numbers.
- Whether Lucy's column descriptions included the role codes, and whether its bare-DDL run used the repaired tables.
- Yi Ai's employer; the study's database files are missing, so it cannot be repeated in full (the paper says so).
- Not finding a "same facts, text against ontology" test on business tables is a search result, not proof that none exists.
