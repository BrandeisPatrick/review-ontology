# 03. Building knowledge graphs with language models, guided by an ontology

Date: 2026-12-27. Helper note, reading only. No model was run, no benchmark was run.
Numbers come from the opened papers unless marked NOT CHECKED. "Vendor" means the authors sell something related.

## 0. What matters most for our plan

1. **I found no study that puts several ready-made business ontologies (schema.org, FIBO, GoodRelations, gist and so on) on the same data with the same model and then scores business questions.** This is a gap in what my searches found, not proof that nothing exists.
2. **There is a good, old template for our test: RODI.** It maps the same databases to different ontologies, keeps one pool of 56 questions, and scores by comparing query results with the right answer from SQL. Framework licence MIT. https://www.semantic-web-journal.net/system/files/swj1439.pdf , https://github.com/chrpin/rodi
3. **"The choice hardly matters" is a realistic outcome, as long as the ontology covers the needed data.** Several studies find small or mixed differences between ontologies, and larger differences from other things: whether definitions are given, whether raw text is kept, how the query agent uses the ontology, and how duplicates are merged (section 3).
4. **Small tests cannot show it.** About 100 paired questions can only detect gaps of about 15 points or more (my calculation, section 6).
5. **The mapping itself is a lucky draw.** One mapping per ontology is a sample of one. Build at least three per ontology.

## 1. Task A. The survey (arXiv 2510.20345), read in full

https://arxiv.org/abs/2510.20345 , version 1, 23 October 2025, one author (H. Bian, Xidian University). arXiv non-exclusive licence, so quote briefly, do not reuse figures.

**What it says, in plain words**

| Way of building | What it means | What the survey says for it | What it says against it |
|---|---|---|---|
| Ontology first ("schema-based") | Decide the list of things and relations first, then let the model fill it | Precise, consistent, easy to explain | Hard to scale, hard to carry to another field |
| Schema-free | Let the model take whatever facts it sees, tidy up later | Wide coverage, finds new things | Less regular, needs heavy clean-up |
| In between | The list grows from the data and is revised | The survey sees the field moving here | Newer and less settled |

It splits the work into three steps: make the ontology, extract the facts, merge duplicates and conflicts.

**What evidence it cites.** Descriptions of single systems (for example Text2KGBench-style prompting, KARMA, ODKE+, AutoSchemaKG, KGGen, EDC, GraphRAG). It repeats their claims, such as machine-drafted ontologies being "comparable to junior human modelers".

**What it does not measure.** No results table and no head-to-head numbers for ontology-first against schema-free. No cost, tokens or hours. No business data. No tables-to-graph mapping. No comparison of ready-made ontologies. No questions answered at the end. No search protocol or rules for which papers were included. Use it as a map of the field, not as evidence that one way is better.

## 2. Task B. The most useful papers

### 2a. Same data, different ontology or schema (closest to our test)

| Work | Date | What was compared | Main numbers | Limits | Who |
|---|---|---|---|---|---|
| **RODI**, https://www.semantic-web-journal.net/system/files/swj1439.pdf | Semantic Web journal, 2017/18 | Seven pre-LLM mapping tools; conference, geography, oil and gas data; includes "cross-matching", where a database made for one ontology is mapped to another | Easiest conference cases up to 0.86; no cross-matching score above 0.57 (average F per query) | Old tools. Not customer or sales data | First author at fluid Operations AG (vendor) with several universities |
| **Yadav, Klinger, Peters**, https://ceur-ws.org/Vol-4335/paper4.pdf | Published 19 Nov 2026 | Purpose-made ontology against a generic one (ORIONT) on safety data sheets; ontology in the prompt against matching afterwards | F1 0.355 (purpose-made) against 0.156 (generic); matching afterwards only 0.016 to 0.089 | **One PDF, one model, one annotator. The answer key differs per ontology (308 against 176 facts), so the scores are not on the same scale** | German Aerospace Center, Univ. Bamberg |
| **Jaldi et al.**, https://arxiv.org/abs/2507.09389 | 12 Jul 2025 | Full against simplified ontologies, 2 knowledge graphs, 24 questions each, GPT-4o | First graph: 0.38 (full) against 0.83 (light) on a scale from -1 to 1. Second graph: mixed | Scored by hand, queries not executed | Wright State Univ., NSF money |
| **Norouzi et al.**, https://arxiv.org/abs/2411.01612 | 3 Nov 2024 | Two schemas for the same people, text to facts, GPT-4 and Llama 3 | GPT-4 average coverage 82.3% against 77.1% in one set-up, 81.2% against 82.6% in another: the order flips | Loose text matching at 80%; long relation chains were shortened by hand | Kansas State, Wright State |
| **da Cruz et al.**, https://arxiv.org/abs/2511.05991 | 8 Nov 2025 | Ontology made from text against one made from the database, same everything else | With raw text kept in the graph: 90% and 90%. Without it: 15% and 20%. Plain text search: 60% | One document, 20 questions, manual scoring | **Vendor** (Granter.ai, own document) |
| **Kondo et al.**, https://ceur-ws.org/Vol-4085/paper41.pdf | Nov 2025 | 12 ways to describe the same 11 fields on 19 financial notices; schema.org extended and aligned to FIBO | Plain words 66.2%; plain words plus rules 78.9%; ontology 78.6%; ontology plus rules 81.4% | One small model (gemma3n:e4b), extraction only, not a FIBO against schema.org test | Univ. of Tokyo and Trust Co. (**vendor**) |

How to read this table: a purpose-made or simpler ontology sometimes wins, sometimes the order flips, and the strongest gaps come from the weakest tests.

### 2b. Tables to an ontology, with a language model

| Work | Date | Method and data | Main numbers | Limits |
|---|---|---|---|---|
| **BLINKG**, https://arxiv.org/abs/2605.19518 | 19 May 2026 | 6 models, 3 runs each, 5 to 10 sample rows per table; toy, transport, and Spanish procurement data to the EU procurement ontology | Good when names match (over 0.90 on classes). In the procurement case no task averages above 0.53 and joins are close to 0 | Similarity scoring; authors warn that public data may be in the models' memory |
| **LAMP**, https://ceur-ws.org/Vol-4245/paper9.pdf | 2026 | First table to class, then column to property; the model fills a form, code writes the mapping file; Gemini 2.5 Flash on BLINKG | Class F1 1.00 / 1.00 / 0.80, property F1 0.97 / 0.99 / 0.48 over the three scenarios | One model, one run, authors edited the third ontology |
| **Thombre et al.**, https://arxiv.org/abs/2609.13776 | 12 Sep 2026 | Small steps with rules plus self-made examples, Gemini 2.0 Flash, 3 RODI cases | One big prompt 0.10; full method 0.56; no examples 0.38; hand-made examples 0.53; fixed code templates instead of model-written SQL 0.44 | TCS Research and IIT Bombay. Baseline numbers partly copied from other papers with other models |
| **LLM4VKG**, https://www.ijcai.org/proceedings/2025/0525.pdf (parts read) | IJCAI 2025 | Retrieve, match, name; GPT-4o on RODI | Average F1 0.65 against 0.48 for the best older tool; still 0.46 with a quarter of the ontology words removed | Directly generated mappings of the plain-model baselines were repaired by hand |
| **Hofer, Frey, Rahm**, https://ceur-ws.org/Vol-3718/paper6.pdf | 2024 | Model writes the RML mapping file itself; 40 runs per model | Only 26 of 40 (Claude 3 Opus) and 13 of 40 (GPT-4 Turbo) mappings gave any facts at all | Old models, one film record |
| **Trajanoska et al.**, https://arxiv.org/abs/2511.06455 | 9 Nov 2025 | Databases to schema.org, GPT-4o-mini agents | 78.7% (retail) to 93.5% (apartments) judged right | No other ontology, no baseline, authors judged their own output |

### 2c. Text to facts, guided by an ontology

| Work | Date | Main point and numbers | Limits |
|---|---|---|---|
| **Loconte et al. (OAK+MEND)**, https://arxiv.org/abs/2605.29168 | v2, 6 Sep 2026 | Extract freely, then map to the ontology, then repair. Question answering F1 on HotpotQA with GPT-OSS-120B: ontology in the prompt 41.8, no ontology 48.5, mapped afterwards 57.8, **plain text search 72.9**. With Qwen3-30B the ontology in the prompt did help: 55.6 against 48.7 with none | Wikidata only, multi-hop trivia, Samsung AI. Paper CC BY-NC-SA 4.0 |
| **Wikontic**, https://arxiv.org/abs/2512.00590 (ablation read) | v2 2026 | MuSiQue F1: full 55.9; no ontology 48.8; no ontology and no merging of duplicates 36.9; no context details 39.4 | One data set for the ablation |
| **Feng et al.**, https://arxiv.org/abs/2412.20942 | Dec 2024 | With target schema against without: 0.66 / 0.60, 0.73 / 0.58, 0.74 / 0.68 | Authors say the answer key itself uses the target schema, which favours it |
| **Text2KGBench-LettrIA**, https://ceur-ws.org/Vol-4041/paper3.pdf | 2025 | Found flaws in the original Text2KGBench ontologies and labels; re-labelled 4,860 sentences; strong models rarely invent terms outside the ontology (mostly under 2%) | **Vendor** (Lettria) with EURECOM |
| **OSKGC**, https://ceur-ws.org/Vol-4041/paper1.pdf | 2025 | 10,183 texts, 57 categories; best micro F1 0.781; typical errors: relation not in the ontology, direction swapped | Encyclopedia text, not business |
| **OntoGPT / SPIRES**, https://arxiv.org/abs/2304.02711 (parts read) | v2 Dec 2023 | The schema drives the prompts; identifiers are assigned by a separate tool, far better than by the model | Biomedical |

### 2d. Asking questions of the finished graph

| Work | Date | Main numbers | Limits |
|---|---|---|---|
| **Fitch and Kurtz (NLKGQ)**, https://arxiv.org/abs/2607.18029 | v2, 10 Sep 2026 | The same ontology written in 8 ways. Best score: full text with comments 100%, without comments 81%, compact 62%, meaningless codes 5% to 19%. The full version used 17.6K tokens, the compact one 1.7K | 21 questions that grew together with the ontology; best set-up reported; the paper says 5% in a table and 10% in the text for one case |
| **Rumiantsau and Fokeev**, https://arxiv.org/abs/2604.25149 | 2026 | One 4 KB plain page of business rules added 17 to 23 points for three models (about 46-51% to 68-69%), 99 retail questions | **Vendor** (Cube). A model was the judge. No equal-length control text |
| **AgentOnto**, https://arxiv.org/abs/2610.23317 | 16 Oct 2026 | Between two complete ontologies the result moved by about 2 points; ontologies lacking the links to the data, or lacking the business terms, fell to 14.5-22%. Changing how the agent uses the same ontology moved it from 51.4% to 95.9%. Schema only: 23.3%; documents only: 40.1% | Co-author is a **vendor** (Omaha AIGC); own benchmark, reference answers made with a sister model |
| **Tuan (FAOS)**, https://arxiv.org/abs/2604.00555 | Apr 2026 | No help .58, plain text .83, ontology .77, ontology plus process .80; ontology against plain text not significant | Author's own platform; model as judge; author says an equal-token test is future work |
| **Lunyakin (KDAF)**, https://arxiv.org/abs/2608.20661 (parts read) | 2026 | Ontology graph against keyword search on 145 finance questions: difference -0.007 (95% interval -0.021 to 0.000). Better at tracing sources: +0.052 | Low scores overall (10 to 12%); 144 of 145 questions were ties, so it could not have shown a difference; the author says so; benchmark has no clear licence, says the paper |
| **Allemang and Sequeda**, https://arxiv.org/abs/2405.11706 | 20 May 2024 | A checker that uses ontology rules plus repair: 42.9% to 72.6% | **Vendor** (data.world) |
| **Sankarakumar and Kurteva**, https://ceur-ws.org/Vol-4292/SAGE-paper6-short.pdf | Published 12 Oct 2026 | Same facts, two graph styles: the plain graph wins on simple questions (recall 0.85 against 0.28), the ontology graph on analytical ones (0.76 against 0.59) | 50 questions, no intervals, model as judge, storage engine and search also differ |
| **dltHub blog**, https://dlthub.com/blog/ontology-benchmark | 8 Jun 2026 | Made-up company data: 3 of 10 without rules, 10 of 10 with rules. Public drug data: 8 of 10 even with no rules, because the model already knew it | **Vendor**, 10 questions, rules written to contradict common sense. Useful only as a warning about memory |

### 2e. Memory of public data and ontologies

- Models remember well-known public graphs better than obscure ones, and this helps them write queries. https://arxiv.org/abs/2505.15501 , https://arxiv.org/abs/2401.14931 (second one: abstract and introduction only)
- **LuthorSQL**, https://arxiv.org/abs/2611.17780 (Nov 2026, memory sections read): renamed all tables and columns to other meaningful names with another maker's model, checked by code that the right answers stayed the same, and accuracy did not move (72.88% against 72.32%). A method we can copy.

### 2f. Matching duplicates, and side topics

- Entity matching: no single best prompt, results move with wording. https://arxiv.org/abs/2310.11244 (parts read)
- OpenSanctions Pairs, https://arxiv.org/abs/2603.11051 : fixed rules 85.8% F1, best model 98.1%. Data is **CC BY-NC 4.0** and gated. A co-author founded OpenSanctions, which sells data.
- SemTab 2025, https://ceur-ws.org/Vol-4144/om2025-SemTab-paper0.pdf : links table cells to Wikidata, best F1 0.758. Low fit: it does not map columns to a business ontology.
- LLMs4OL 2025, https://www.tib-op.org/ojs/index.php/ocp/article/view/2913 (abstract and introduction read): about making ontologies, not choosing one. Low fit.
- ODKE+, https://arxiv.org/abs/2509.04696 : gives the model only the ontology part for that entity type. 98.8% precision is **Apple's own claim**.

### 2g. Licences seen today

| Resource | Licence as written | Where | Flag |
|---|---|---|---|
| RODI | MIT for the framework; "some of the data in the benchmark scenarios apply separate license terms" | https://github.com/chrpin/rodi/blob/master/LICENSE | Check each data set before use |
| BLINKG | Apache License 2.0 | https://github.com/citiususc/blinkg/blob/main/LICENSE | Upstream transport and procurement data not checked |
| Insurance benchmark (data.world) | Apache License 2.0 | https://github.com/datadotworld/cwd-benchmark-data/blob/main/LICENSE.txt | The insurance schema comes from a standards body: check upstream |
| Text2KGBench | Code Apache 2.0. Data text contradicts itself: "Attribution-ShareAlike 4.0 International (CC BY 4.0)", and is derived from WebNLG, which it lists as CC BY-NC-SA 4.0 | https://github.com/cenguix/Text2KGBench | **Treat as NonCommercial. Avoid** |
| OSKGC | Code MIT, data `cc-by-nc-sa-4.0` | https://zenodo.org/records/15297020 | **NonCommercial. Avoid** |
| Cube benchmark | README says "MIT." | https://github.com/cubedevinc/semantic-layer-benchmark | Underlying Kaggle data not checked |
| OAK+MEND, Wikontic, LAMP, da Cruz code | MIT licence texts | the four GitHub repositories, LICENSE files | Code only |
| OntoGPT | BSD-style text | https://github.com/monarch-initiative/ontogpt/blob/main/LICENSE | Fine |
| Paderborn ontology-aware code | GPL version 3 | https://github.com/dice-group/ontology-aware-kg-construction | Copyleft: do not mix in |

## 3. What this evidence adds up to

- **Words beat formal structure.** Readable names and comments carry most of the effect (NLKGQ). Plain rules do about as well as an ontology (Kondo, FAOS). So "ontology" must be tested against a plain page of definitions, or we will credit the wrong thing.
- **Fit beats fame.** Purpose-made or trimmed lists do at least as well as big generic ones in most of the small tests (Yadav, Jaldi). Joins and far-away vocabularies are where models fail (BLINKG).
- **Other steps are as big or bigger.** Merging duplicates (Wikontic), keeping raw text (da Cruz), the agent (AgentOnto).
- **An ontology in the prompt can hurt.** One model extracted fewer facts and answered worse with it (OAK+MEND), while Yadav found the prompt better than matching afterwards. Unsettled, and model dependent.
- **Gains may lie elsewhere than accuracy.** Tracing an answer to its source improved where accuracy did not (KDAF). Worth recording, as a second result.

## 4. Task C. The simplest defensible pipeline

**Idea:** everything is frozen except one file, the ontology.

| Step | Who does it | What is fixed for all arms |
|---|---|---|
| 1. Questions and right answers | Code computes answers from the clean source, before any ontology is opened | Everyday business wording, not the words of any one ontology |
| 2. Make or take the messy data | Code | Same mess, same seed |
| 3. Read tables | Code: types, share of empty cells, same sample rows (others use 5 to 10), declared keys | Same for all |
| 4. Merge duplicate customers, products and so on | Once, before any ontology, result shared by all arms | Same for all |
| 5. Pack the ontology | Code turns every ontology into the same plain list: name, label, comment, parent, from-to | Same selection rule, same maximum tokens |
| 6. Map tables | **Model**, in two steps: table to class, then column to property or link. It fills a form (JSON). "No match" is allowed. | Same model, prompt, effort setting, number of calls, maximum 2 repairs |
| 7. Read free text | **Model**, same form, only listed terms, only what the text says | Same pieces of text |
| 8. Build the graph | Code: checks that terms exist, makes identifiers, dates, units, joins, facts, source link | Same code |
| 9. Store | One engine for all graph arms | Same |
| 10. Answer questions | **Model**: one query agent, sees only the terms used in that graph, in the same format | Same tools, turns, tokens, and the same simple error messages |
| 11. Score | Code compares result sets. "Don't know" is counted apart from "wrong" | Same |

**Steps that should be code, not a model:** 1, 2, 3, 5, 8, 9, 11, and 4 if rules are good enough. If a model is used for 4, run it once and share the result.

**One honest trade-off.** Code-only joins and filters cost accuracy in one study (0.56 down to 0.44, Thombre et al.), but model-written mapping files often break (Hofer et al.). Middle way: the model picks a join path, a filter and a conversion from a short closed list, and code runs them.

**Two ways to treat columns that fit nowhere.** Mapping cost is shared, only the questions run twice.
- *Main, realistic:* unmapped columns stay in the graph under their raw names, as a firm would do.
- *Second, strict:* they are dropped. The difference is the price of poor coverage.

**Raw text in the query step:** off in the main test. With it on, it covered up the ontology difference completely (da Cruz: 90% and 90%).

**Arms**

| Arm | Why |
|---|---|
| Raw tables, same agent, SQL | Does a graph help at all? |
| Graph by fixed rule: table becomes class, column becomes property | The true "no ontology" graph |
| Same graph plus a plain page of definitions, same token limit | Is it the ontology, or just the words? |
| Small home-made ontology, time-limited, written before seeing the questions | Required baseline |
| A few ready-made ontologies | The question itself |

**Extra copies of one ready-made ontology, to explain a difference (second stage)**

| Copy | What it tests |
|---|---|
| Names replaced by other meaningful names | Memory: does the model only do well because it knows schema.org? |
| Names replaced by codes, comments removed | Do words carry the effect? |
| Same words, no parents and no from-to rules | Does structure add anything? |

**How others keep "effort" equal:** same prompt, model and runs (BLINKG: 3 runs; Hofer: 40 runs, 2 repairs); same harness and "medium" effort setting (Cube); same documents and search (da Cruz); trimming the larger ontology to the part both cover (Jaldi). **In what I read, nobody counted human set-up hours.** We should, since cost is one of the questions.

## 5. What could fool us, and the control

| Trap | Evidence | Control |
|---|---|---|
| A longer ontology means more prompt | NLKGQ: 1.7K to 17.6K tokens. FAOS admits unequal tokens | Same token limit; report tokens used; plain-page arm of equal length. I found no paper that did a full equal-token test |
| The model knows schema.org from training | 2505.15501; dltHub warning | Ask the model about each ontology first, without data; renamed copy; made-up company data |
| Names, not structure, do the work | NLKGQ: 100% down to 5-19% | The code-name copy and the flat copy |
| Number of classes and coverage | Jaldi trims to the common part | One selection rule fixed in advance; report how many needed columns each ontology covers |
| Hand-trimming favours one ontology | Norouzi and LAMP both edited ontologies by hand | Selection by code, same number of candidates per table; log any manual edit |
| Ontology tuned to the questions | NLKGQ says they grew together | Freeze questions first; the author of the home-made ontology does not see them |
| Answer key written in one ontology's words | Feng; Yadav (308 against 176 facts) | Score business answers, never facts |
| Rule checker helps the richer ontology | Allemang and Sequeda | Same simple checker for all; rule-based checking only as an extra test |
| Lucky mapping | Hofer: 13 to 26 of 40 worked | At least 3 separate mappings per ontology |
| One lucky data set | Trajanoska: 78.7% to 93.5% by domain | Several data sets; more data sets before more questions |
| A model as judge | Cube, FAOS | Program scoring |
| Questions too hard or too easy to tell arms apart | KDAF: 144 of 145 ties | Tune difficulty on a separate set with baselines only, then freeze |

**A cheap check without any model:** for each question, list the source columns the right answer needs, and count how many reached the graph. This separates "the mapping lost it" from "the agent could not find it".

## 6. How many questions (my own calculation, normal approximation, 80% power, 5% two-sided, paired yes/no)

"Differ" = share of questions where the two arms do not both succeed or both fail.

| Real gap | 20% differ | 30% differ |
|---|---|---|
| 20 points | 37 | 57 |
| 15 points | 68 | 103 |
| 10 points | 155 | 234 |
| 5 points | 626 | 940 |

- To claim "no gap bigger than 10 points" when the truth is no gap: about 172 (20% differ) or 257 (30% differ). For 15 points: about 115 (30% differ).
- These are minimums. Questions on one data set are not independent, and comparing many arms needs a correction.
- A non-significant result is not proof of "hardly matters". The margin must be set beforehand.
- Questions must be neither hopeless nor trivial. KDAF had 144 ties in 145 because almost everything failed. Check question difficulty on a separate small set first, using the baselines only, then freeze.

## 7. Ranked design choices, with evidence

1. **Score business answers by program, against answers computed from the source.** RODI does this across ontologies; Feng and Yadav show how fact scoring tilts the result.
2. **Freeze questions, answers and the pass margin before opening any ontology.** NLKGQ shows the opposite.
3. **One query agent, one set of tools, one budget.** AgentOnto: the agent moved results by 44 points, the choice between two complete ontologies by 2 (incomplete ones collapsed).
4. **Merge duplicates once, before the ontology, and share it.** Wikontic: removing this step as well cost another 12 F1 points.
5. **Add a plain page of definitions as an arm.** Cube +17 to +23 points; Kondo 78.9% against 78.6%; FAOS no significant difference.
6. **Keep raw text away from the query agent in the main test.** da Cruz: 15-20% becomes 90%.
7. **The model fills a form, code writes the graph.** Hofer; LAMP; identifiers by code in SPIRES.
8. **Two-step mapping, not one big prompt.** Thombre: 0.10 for one prompt; LAMP.
9. **At least 3 mappings per ontology, and more than one data set.** Hofer; BLINKG; Trajanoska.
10. **Same plain format and token limit, terms chosen by code.** NLKGQ: the way the same ontology is written moves results from 48% to 100% while real names are kept.
11. **Report needed-column coverage for each ontology.** Jaldi; BLINKG; LLM4VKG still reached 0.46 with a quarter of the words gone.
12. **Run realistic and strict versions of unmapped columns.** My proposal. I found no direct evidence for it.
13. **Test memory with a renamed copy made by another maker's model.** LuthorSQL.
14. **Test words against structure with a code-name copy and a flat copy.** NLKGQ; Kondo.
15. **Tables first, free text as a small second test.** My judgement: text extraction adds noise that can hide the ontology effect.
16. **Log tokens, calls, time and human hours for each ontology.** In what I read, human hours were not measured.

If money is short, drop 14, then 15, then 13. Do not drop 1 to 9.

## 8. Could not check

- Whether a direct test of ready-made business ontologies exists behind a paywall, in vendor reports, or in other languages. My searches were in English, mostly arXiv, CEUR and open web.
- SSW260009 at the publisher (HTTP 403). I skimmed the authors' copy with the same topic: https://papers.dice-research.org/2026/SEMANTiCs_Ontology_Aware_KGC/public.pdf
- LLM4Schema.org (doi 10.1177/22104968251382172): search snippet only, said 40 to 50% of GPT markup was invalid. NOT CHECKED.
- RIGOR's own evaluation, dbt Labs 2026 rerun, Bayer study, Vejvar and Fujimoto: seen only as citations. NOT CHECKED.
- LogMap-LLM and ontology matching results 2025 (https://ceur-ws.org/Vol-4144/om2025-oaei-paper11.pdf): downloaded, not read.
- The original Text2KGBench paper (https://arxiv.org/abs/2308.02357): not read in full.
- Licence of the LettrIA data, the Yadav code and data (https://doi.org/10.5281/zenodo.21511935), the Spider databases, the Cube Kaggle data, and the data inside RODI and BLINKG.
- Which model holds the best OSKGC score: the table did not parse cleanly, so no model is named.
- No code or result from any paper was rerun.
