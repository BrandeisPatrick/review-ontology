# 13. Does the ontology question still earn a place in the framework comparison?

*First proposal. The side test that is still open uses Wikontic: with its fixed list, with none, and with our own (section 8 of `plan/PLAN.md`).*

*Notes 01 to 11 belong to the first question and were removed on December 28, 2026. They stand in the history, last in commit `7a943b6`.*

Date: 2026-12-27. Reading only: no framework run, no model called, no account opened.
Numbers come from papers and files opened today unless marked NOT CHECKED. "My calculation" = worked out here.
"Makers' claim" = the people who built or sell the thing report it. Notes 01, 02 and 03 are not repeated, only pointed to.

Words used. **Framework** = software that uses a language model to build a knowledge graph and then answers from it. **Schema** = the list of allowed kinds of things and links. **Ontology** = a schema with definitions and rules, often a shared file. **Supplied** = we hand it over. **Induced** = the model drafts it from the data. **Frozen** = it no longer changes during the build. **Chunks** = the pieces of original text kept beside the graph.

## 1. Verdict

1. **Not as a headline question. Yes as one small side test inside one framework.** If money or time is short, drop it before cutting questions, baselines or repeated builds.
2. **Right answers:** evidence is mixed and thin. Same-framework tests run from about -7 to +9 points, mostly on Wikipedia-style trivia and mostly reported by the makers. The only outside test I found of a supplied schema in a popular framework (Microsoft GraphRAG) has 15 questions and no clear gain in correct answers.
3. **Cost:** I found no test that reports the money or tokens of the same framework with and without a supplied ontology. An open gap.
4. **Consistency between two builds:** I found no direct test. The closest work shows that **a fixed schema does not make builds repeatable**: with document, schema, prompt and model all fixed, two builds shared only about half their links.
5. **On tables, a supplied schema can do serious harm** if it does not match how the rows are written out: correct facts fell from 18.7% to 0.7% in one test. Shown well, the same schema gave 100%.
6. **Normal question scores hide all this.** In that same test the framework's standard answer modes differed by at most 1 point, because the answer was still in the text chunks. If we include the ontology test we must also count facts in the graph by program.

## 2. Frameworks where an ontology or schema enters

### 2a. Main list

| Framework | Paper, date | Makers, what they sell | How the ontology enters | How questions are answered | Code licence (file opened) | Tables or JSON as well as text? |
|---|---|---|---|---|---|---|
| **KAG / OpenSPG** | https://arxiv.org/abs/2409.13731 , Sep 2024 | Ant Group with Zhejiang University; Ant uses it in its own services | Supplied domain schema, or free extraction, or both on the same type | The model plans steps, then combines graph reasoning and text search | Apache 2.0, https://github.com/OpenSPG/KAG | README says structured and unstructured |
| **OG-RAG** | https://arxiv.org/abs/2412.15235 , Dec 2024 | Microsoft Research | Ontology is required; text is mapped onto it as a JSON-LD file | Picks a small set of fact clusters, no extra model call to search | MIT, https://github.com/microsoft/ograg2 | Paper uses text. Tables NOT CHECKED |
| **AutoSchemaKG** | https://arxiv.org/abs/2505.23628 , May 2025 | HKUST with Huawei's Theory Lab | Induced **after** extraction, as concept labels; nothing supplied | Passed to other search methods (HippoRAG, HippoRAG2, Think-on-Graph) | MIT, https://github.com/HKUST-KnowComp/AutoSchemaKG | NOT CHECKED |
| **Youtu-GraphRAG** | https://arxiv.org/abs/2508.19855 , Aug 2025 | Tencent (cloud services) | Small supplied "seed" schema that **grows** by default | Agent splits the question using the schema | **Licence file: "only for academic purposes", no commercial use. The README badge says MIT. They conflict; the file is the stricter one**, https://github.com/TencentCloudADP/Youtu-GraphRAG | NOT CHECKED |
| **Graphiti** | https://arxiv.org/abs/2501.13956 (Zep), Jan 2025 | Zep AI, sells hosted agent memory | "Prescribed" types written as Python classes, or "learned" types | Search over links, things and groups | Apache 2.0, https://github.com/getzep/graphiti | **Yes: text, messages, JSON** |
| **neo4j-graphrag** | Docs, https://neo4j.com/docs/neo4j-graphrag-python/current/user_guide_kg_builder.html | Neo4j, sells the database | **Three official modes: FREE, EXTRACTED (drafted once, can be saved and reused; this is the default), or supplied.** Extra types are kept unless switched off | Several, including model-written graph queries | Apache 2.0 (parts under Python licence), https://github.com/neo4j/neo4j-graphrag-python | Builder page covers text, PDF, Markdown. Rows must be written out as text or loaded by own code |
| **Cognee** | https://docs.cognee.ai/core-concepts/further-concepts/ontologies | Cognee, sells a hosted version (NOT CHECKED today) | Ontology **file** (OWL, Turtle and others). Names are matched by spelling, 0.8 cut-off. Default only **tags** matches; "strict" mode removes the rest | Graph plus text search | Apache 2.0, https://github.com/topoteretes/cognee | NOT CHECKED |
| **LlamaIndex property graph** | Docs in https://github.com/run-llama/llama_index | LlamaIndex (paid cloud: NOT CHECKED today) | `SchemaLLMPathExtractor` with allowed types and links; `strict=True` or `False`. Schema-free extractor also offered | Several, including model-written graph queries | MIT | NOT CHECKED for the graph part |
| **TrustGraph** | https://docs.trustgraph.ai/guides/ontology-rag/ | TrustGraph | OWL file in Turtle guides extraction; a schema-free mode is offered beside it | Finds start points by similarity, walks the graph | Apache 2.0, https://github.com/trustgraph-ai/trustgraph | README lists CSV, XLSX and structured data |
| **Microsoft GraphRAG** | Schema test: https://doi.org/10.4230/TGDK.3.2.3 | Microsoft, cloud | A list of type **names** only (`entity_types`); can be auto-drafted | Local or global search | MIT, https://github.com/microsoft/graphrag | CSV and JSON load, but **one text column per row** is read |
| **LightRAG** | https://arxiv.org/abs/2410.05779 (paper NOT CHECKED today) | University group (HKUDS) | Optional file guiding entity types (`ENTITY_TYPE_PROMPT_FILE`) | Local, global, plain modes | MIT, https://github.com/HKUDS/LightRAG | NOT CHECKED |

Neo4j, Cognee, TrustGraph and Graphiti pages give **no measured gain** from supplying an ontology. Zep's help pages say custom types often do better than defaults (seen in search results only, NOT CHECKED).

### 2b. Newer research systems

| Work | Date, makers | Ontology role | Relevance |
|---|---|---|---|
| **Executable Schema Contracts**, https://arxiv.org/abs/2606.05415 | Jun 2026, Intuit (sells finance software) | Induced from tables, documents and JSON, then used as a contract for building **and** answering | Closest to business records. Code promised "upon acceptance" |
| **OMD-GraphRAG**, https://arxiv.org/abs/2603.25152 | Mar 2026, China Unicom (telecom) | Supplied templates; other types thrown away afterwards | See 3a: its test does not isolate the ontology |
| **HCG-RAG**, https://arxiv.org/abs/2607.22592 (parts read) | Jul 2026, Boston Consulting Group | Only cause-and-effect links allowed | Claims 3 to 20 times fewer nodes and 8 to 135 times fewer build calls than rivals (makers' claim, **different systems**, not with/without) |
| **OntoRAG**, https://arxiv.org/abs/2506.00664 (parts read) | May 2025 | Induced | 125 machine-written questions, one corpus, win rates. No with/without test found in the parts read |
| **Ontology-RAG**, https://arxiv.org/abs/2612.05414 (opening read) | 14 Dec 2026 (v2), Zhang, single author | Fixed 12-part document ontology, **no model used to build** | Outside our definition: no language model builds the graph |
| **Drift contracts / GraphGuard**, https://www.vldb.org/pvldb/vol20/p594-wang.pdf | VLDB 2026, Renmin University, public money | Fixed schema throughout | **Best evidence on repeatability**, see 3c. No licence file found in the code folder |

**Text-to-SPARQL and text-to-Cypher over mapped tables** (data.world, OntologyBench and others) are in notes 01 and 02. There, a person or a mapping file builds the graph, not a language model, so they do not fit "framework" as now defined.

## 3. Measured evidence: same framework, with and without

### 3a. Right answers

| Study | What was switched | Data, size, model | With | Without | Who paid, how far to trust |
|---|---|---|---|---|---|
| **Scaffidi et al.**, https://doi.org/10.4230/TGDK.3.2.3 , Oct 2025, read | Four schemas in **Microsoft GraphRAG**: expert 5 types, expert 8 types, auto-drafted, none | 15 mining reports, **15 questions**, GPT-4o-mini, two human raters | Local search, answers with all or some of the right content: 11.0 / 10.0 / 11.0 of 15. With an invented statement: 2.0 / 2.5 / 3.0 | None: 9.0 right content, 3.5 invented. Plain text search: 9.5 and 3.5 | University of Western Australia; one author on a grant from the mining institute that supplied reports and questions. **Best match to our question, but gaps are 1 to 2 answers.** One build each. The paper's own text says all schemas have "similar levels of relevance" |
| **Youtu-GraphRAG** ablation, Table 3 | Supplied seed schema removed | Six sets, DeepSeek-V3 | 81.2 / 77.6 / 47.5 / 86.5 / 42.9 / 43.3 | 77.1 / 73.4 / 45.6 / 83.5 / 35.6 / 40.3 | **Makers' own.** Gains of 1.9 to 7.3 points. No intervals. Largest on their own anonymised Chinese set |
| **Executable Schema Contracts**, Table 2 | Schema no longer guides the **answering** step; graph still built | Four public sets with tables and text, GPT-4.1; 445 questions in BlendQA | Exact match 29.3 / 58.3 / 74.3 / 74.5 | 20.0 / 55.6 / 72.2 / 67.2 | **Makers' own** (Intuit). Gains 9.3 / 2.7 / 2.1 / 7.3. The value came from using the schema to **steer the question**, not only to build |
| **AutoSchemaKG**, Table 5 | Induced concept layer added | 1,000 questions per set, Llama 3.1 8B, HippoRAG2 search | F1 47.3 / 73.9 / 78.3 | 47.3 / 73.7 / 77.0 | Makers' own. **Practically nothing**; with other search methods it is sometimes slightly worse |
| **Wikontic**, **OAK+MEND** | See note 03, section 2c | Public trivia | 55.9; 41.8 and 55.6 | 48.8; 48.5 and 48.7 | Makers' own. The second shows the sign **flipping with the model** (-6.7 and +6.9) |
| **OMD-GraphRAG**, Table 2 | "Ontology extraction" added to plain text search | MultiHop-RAG, Qwen3-235B | 78.8 | 75.6 | Makers' own. **Not a fair test:** the other arm has no graph at all |
| **KAG**, Table 12 | Labelled "ablation", but compares with plain text search | 492 government questions | Precision 91.6 | 66.5 | Makers' own. **Says nothing about the schema** |
| **da Cruz et al.** | See notes 02 and 03 | 20 questions | 90% with text kept | 90% (graph without ontology) | Vendor. Keeping text hides any difference |

**Reading.** Not zero, not reliable. I found no independent test on business records, and none with enough questions *and* a supplied schema *and* an outside team. Differences of 2 to 7 points are far below what a small study can see (note 03, section 6: a 10-point gap needs about 155 to 234 paired questions).

### 3b. Tables: a schema can help a lot or wreck the graph

**Qi, Ye, Feng**, https://arxiv.org/abs/2605.21974 , 21 May 2026, South China University of Technology, main body read. No funder seen in what I read. Runs mainly on **LightRAG**, repeated on Microsoft GraphRAG. Models: Claude Haiku mainly, GPT-5-mini and Gemini as checks. Measures the share of known facts that land in the graph correctly.

| World Bank population table | No schema | Schema supplied |
|---|---|---|
| Rows fed in raw (as most users would) | 18.7% | **0.7%** |
| Rows rewritten as "column name: value" | 0% | **100%** |

- The schema made raw tables worse on 4 of 6 data sets. The model turned numbers into thousands of loose "things", or returned nothing.
- The schema must use the **same column names** as the text the model sees.
- **Standard LightRAG answer modes differed by at most 1 point on 100 questions**; reading the graph directly showed gaps up to 47.6 points.
- Plain code read 5 of 7 tables at 96% or better with no model at all. For clean tables a model is the wrong tool.
- Limits: country-by-year number tables, not customer or invoice records; the schema was machine-drafted; on six fresh data sets the method won 2, lost 1 and both failed on 3.

### 3c. Consistency between two builds

| Study | What it shows | What it does not show |
|---|---|---|
| **Wang and Liang (GraphGuard)**, VLDB 2026, main parts read. Four public text sets, 100 to 300 documents each | **Schema fixed in every run.** Same everything, only the random draw changed (temperature 0.3): average overlap of links 0.57 on the main set (0.49 after name clean-up). Changing only the **order** of the schema also broke stability. In the **Neo4j GraphRAG** component, repeat builds differed by 0.43 on average, in LangChain by 0.59 (0 = same, 1 = nothing shared). Answers to fixed graph queries differed as well | No arm without a schema. So it cannot say whether a schema helps |
| Same paper, medical set with only two link types | Overlap 0.83 against 0.46 to 0.49 elsewhere | A **hint** that a very short schema is steadier. Texts and number of links also differ |
| **Scaffidi et al.** | About 3% of 218,000 things got a type outside the supplied list, at temperature 0 | One build per schema |
| **Montenegro**, https://ceur-ws.org/Vol-4348/paper22.pdf (results read), Berger-Levrault (software seller) and Inria | iText2KG on 100 French legal articles: 271 kinds of things without schema, 41 and 56 with | Tidier, not shown to be steadier or more accurate. One build each |
| **Amirmoshiri et al.**, Sanofi, https://arxiv.org/abs/2609.11493 (parts read) | Two runs on one document at temperature 0 gave 83 and 86 things | One document |
| **Ilves et al.**, https://aclanthology.org/2026.kallm-1.21/ | Announces a repeat-run test under a fixed schema, 10 documents | I found no run-to-run numbers in the text, and there is no schema-free arm |

### 3d. Cost

- **No same-framework test reports tokens or money with and without a supplied ontology.** Scaffidi et al. report graph size only: 218,274 things with the 5-type schema, 195,930 with none (+11%), but 59,087 links against 67,791 (-13%). No clear saving.
- A mismatched schema on raw tables made 3.47 times as many things as the matched version (Qi et al.), so it can raise cost.
- Sending a full ontology with each call cost 2.1 to 3.2 times the input tokens in one study outside these frameworks (note 01, 2.5).
- Nobody I read counted the **human hours** to write the schema.

## 4. What this means for the study

**Why it does not deserve the headline**
- My judgement: the frameworks differ more in search, chunk use and duplicate handling than in whether an ontology was supplied (note 03, section 3).
- A supplied ontology is not one treatment. It is a list of names in Microsoft GraphRAG, spelling matches in Cognee, Python classes in Graphiti, a strict filter in LlamaIndex. Switching it on across all five would compare five different things.
- Expected gains are too small for our likely number of questions.

**Why a small test is still worth it**
- Business readers will ask "do we have to write our definitions down first?"
- Two of the three answers (cost, repeatability) are missing in what I found, and both are cheap to measure without many questions.
- We need repeated builds anyway, so one more arm adds little.

**Smallest fair version: one framework, two arms, three builds each (6 builds)**

| Item | Choice |
|---|---|
| Framework | One of the five that has an official switch. **neo4j-graphrag is the cleanest** (free / drafted once and saved / supplied). If it is not among the five, **Graphiti** (takes JSON) comes next. Avoid Cognee's default mode, which only tags |
| Arm A | The framework as it comes. State what that is: Neo4j's default already **drafts** a schema, so this is "drafted by the model", not "none" |
| Arm B | A short supplied schema, 8 to 15 kinds of things with one-line definitions, written before anyone sees the questions, hours logged, extra types switched off |
| Same in both | Model, rows written out as "column: value", column names, chunks, search settings, questions. **Give the answering model the same one-page definitions in both arms**; otherwise we measure extra facts, not the schema (note 02, section 1) |
| Measure | (1) right answers, by program; (2) build and question tokens, money, hours; (3) overlap of facts between the three builds; (4) **share of known facts that reached the graph correctly** |
| Say beforehand | (2), (3) and (4) are the main results of this side test. On (1) we report the gap with its range and claim nothing below about 10 points |
| Optional third arm | FREE mode, only if the budget allows (3 more builds) |

Three builds give a rough picture of repeatability, not a precise one. The result holds for that framework, that model and that data only.

**Do not** revive the comparison of ready-made ontologies inside this study: it multiplies builds and expected differences are 0 to 3 points (note 01, section 4).

**Rule for the main comparison.** Run every framework as its makers recommend, and list for each whether a schema was absent, drafted or supplied. Some (KAG, Youtu-GraphRAG) are built around a schema; if one arm gets hand-written business knowledge and another does not, that must be visible or removed.

**Licence warning.** Youtu-GraphRAG's licence file bars commercial use. Ask before using it in a business report.

## 5. Not checked or uncertain

- LightRAG paper; Cognee's own paper (https://arxiv.org/abs/2505.24478 , downloaded, not read); Zep's test tool and help-page claim; ORACLE (https://arxiv.org/abs/2508.01424); KG-type studies of ESWC/ISWC 2026 beyond those listed; Lettria and Graphwise marketing claims.
- Only parts read: Youtu-GraphRAG, KAG, OG-RAG, AutoSchemaKG, OMD-GraphRAG, HCG-RAG, Executable Schema Contracts (tables, ablations, licences and method sections used here).
- OG-RAG reports large gains (answer correctness 0.48 against 0.26 for Microsoft GraphRAG on one farm set, GPT-4o) but always against **other systems**, on questions a machine wrote, by its makers. It has no with/without-ontology test in what I read.
- Which paid services sit behind LlamaIndex, Cognee and TrustGraph today.
- No repository was installed or run; "accepts JSON" means the maker's own file says so.
- Searches: about ten web searches in English. "I found no test" is a search result, not proof.
