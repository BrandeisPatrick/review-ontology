# 01 Closest work: OntologyBench, and has anyone compared ready-made ontologies?

Date: 2026-12-27. Reading and searching only; no model was called and no experiment was run.
"Read" says how much of each source was opened. Anything marked NOT CHECKED was not opened.
Intervals marked "my estimate" were worked out here and are not in the paper.

## Verdict first

**Is "ready-made ontologies compared on the same messy business data, same model, same effort" already done?**
Not in anything I found. I found no study that puts two or more of schema.org, FIBO, gist, BFO/CCO, DOLCE or GoodRelations on the same business data with a language model and measures the result. gist did not appear in any measured study. A search cannot prove absence; the gaps in my search are in the last section.

**What exists in pieces**

| Piece | Study | Why it does not settle our question |
|---|---|---|
| None vs purpose-built vs AI-built, business-like data | OntologyBench | No ready-made ontology; the good ontology was written with the questions in view |
| Publisher's ontology vs data-derived vs AI-written, same graph, same models | Orzechowski et al. (Oct 2026) | Protein data; one curated ontology per graph; clean graph already built on that ontology |
| One ready-made vs one home-made, same model | Yadav et al. (2026) | One PDF |
| One ready-made vs AI-made vs none, same model | Baldwin and Ghanavati (Apr 2026) | Three policy documents, 42 questions |
| Two published schemas of the same content, same model | Jaldi et al. (Jul 2025) | Not business; answers never executed |
| Four ready-made data models, same records | Garza et al. (2016) | Healthcare; coverage only; before language models |

**What is open, precisely**
1. Two or more *ready-made business* ontologies on the *same* records.
2. Records that are messy the way businesses are: duplicates, conflicts between systems, free text.
3. The same model and the same mapping effort for each, with "no ontology" and "small home-made" beside them.
4. One answer key that does not depend on any ontology.
5. Set-up hours, full cost (input tokens too) and coverage reported. None of the studies below reports all of these.

**Is "the choice hardly matters" a live result?** Yes. Several independent studies found small or no gains, three of them with claims fixed in advance (end of section 3). The plan should be able to detect it, not just hope to reject it.

---

## 1. OntologyBench (Task A)

Paper: https://arxiv.org/abs/2612.10226 (v1, 7 Dec 2026; read in full). Code: https://github.com/HKUST-KnowComp/OntologyBench . Data: https://huggingface.co/datasets/Eason-nuo/OntologyBench .
Authors: HKUST and Hong Kong Baptist University. Some of them also wrote OGDA, one of the four builders tested, so they have a stake in one contestant. I found no funding or conflict statement.

### What "ontology" means there
A file written for one data set, in Apache Ossie / Open Semantic Interchange YAML, with three layers: meaning of tables and metrics, mapping to the physical data, and concepts with their relations. In business terms it is a **semantic layer for one data set**, not a shared public vocabulary.

### Ready-made ontologies compared: none
A text search of the paper for schema.org, FIBO, gist, BFO, DOLCE, GoodRelations, SUMO, FOAF, OWL and RDF gave no real hit. The comparison is: none / checked "gold" / built by the same system / built by another system.

### Size
- 109 data units, 2,748 raw files, 311 questions kept out of 331.
- BI-Bench 83 units / 94 questions; FDABench 10 / 118; RelBench 10 / 0 (building only); KramaBench 6 / 99. Questions cover 94 units.
- Each of 5 solvers answered all 311 questions per condition: 31 set-ups, 9,641 attempts; plus 1,308 building runs.
- One run per set-up as far as the paper states. Its own rerun noise band is +/-4.4 points on 193 held-out questions.

### Effect of the gold ontology (accuracy, %)

| Solver | None | Gold | Gain | McNemar p | 95% interval, my estimate |
|---|---|---|---|---|---|
| Codex + GLM-5.3-Flash | 74.5 | 87.6 | +13.2 | 4.5e-7 | 8.2 to 18.1 |
| Codex + DeepSeek-V4.1-Flash | 80.0 | 90.7 | +10.6 | 2.0e-6 | 6.4 to 14.9 |
| Claude Code + DeepSeek-V4.1-Flash | 78.1 | 88.4 | +10.3 | 5.6e-6 | 6.0 to 14.6 |
| Codex + GPT-6.1-sol | 86.9 | 95.2 | +8.2 | 1.1e-5 | 4.5 to 11.5 |
| Claude Code + Opus 5.5 | 86.5 | 96.5 | +10.0 | 4.7e-10 | 6.9 to 13.7 |

- Tests: two-sided paired permutation (10,000 draws, all p = 0.0001) and exact McNemar (Tables 8 and 24). No correction for multiple tests is mentioned.
- **The paper gives no intervals.** Mine are back-solved from the gain and the McNemar p, and treat every question as right/wrong, although KramaBench is scored 0 to 1. Rough only.

### Effect of an ontology the AI built itself
+3.0 (p .155), -0.3 (.908), +2.2 (.233), -2.4 (.166), +1.5 (.404): **none is significant**. The best built ontology recovers 3% to 43% of the gold gain (median 31%). Over a third of the shortfall is answers *misled* by the ontology.
- Wrong joins do harm: accuracy falls when join precision is below 0.80 and rises (+1.08) above it.
- Good meaning and parsing layers go with gains; a high score on the concept-hierarchy layer goes with -2.58. This is grouping after the fact, not a controlled test.

### Why +8 to +13 is a best case, not evidence for ready-made ontologies
The gold files were drafted by Claude Code (Opus 5.5) **with access to the test questions**, then repaired until they reproduced 311 of 311 answers. That measures a layer built for exactly these questions.

### Cost
- Building: a log-scale chart only, about $0.03 to $5 per unit, "around $0.50 per unit" for open-weight coding agents. 2.4 to 54.8 minutes and 10k to 430k output tokens per unit.
- Answering: 25.9 to 59.2 s and 1.2k to 5.8k output tokens per question. Gold vs none: time -17.1% to +11.2%, output tokens -21.1% to +16.4% (Table 11).
- **Missing:** input tokens and dollars per question, so the "negligible overhead" claim is not fully shown; and **the human hours to write and check the gold ontologies**.

### How messy is it?
Messy *layout*: wide and transposed CSV, multi-sheet Excel, fixed-width text, HTML tables, undocumented joins, sentinel values. Part of it is made by hiding schema and keys. FDABench and RelBench are clean tables with the descriptions removed. KramaBench is science and public data (archaeology, astronomy, biomedical, environment, legal, wildfire), not company data.
**Not covered:** the same customer in several systems, conflicting records, duplicates, contracts or other free text.

### How questions were checked
- Seven reviewers audited 2,105 of 12,902 draft ontology items: 1,383 accepted (65.7%), 722 changed or rejected. 337 errors were found; 22,368 automatic checks pass.
- They inspected 258 questions. **124 had wrong reference answers in the source benchmarks** (113 FDABench, 11 KramaBench, 0 BI-Bench); 45 had unclear wording. 47 were repaired in the final pool and 20 of 331 dropped. The paper does not reconcile 113 flagged with 47 repaired.
- Lesson: do not trust a public benchmark's answer key without checking it.

### Limits the authors state
No "Limitations" section. They acknowledge a possible bias from drafting with Claude (checked in Appendix D) and rerun noise. Future work: physical grounding, calibrated confidence, transferable repair.

### Licences, from the files and cards

| Item | Licence | Where written | Flag |
|---|---|---|---|
| OntologyBench code | Apache License 2.0 | `LICENSE`, README in the repo | none |
| OntologyBench data | CC BY-NC-SA 4.0 | https://huggingface.co/datasets/Eason-nuo/OntologyBench | **NonCommercial, ShareAlike** |
| BI-Bench | **no licence stated** (pinned commit 1e9bee2 and HEAD) | https://github.com/Hu-Chuxuan/bi-agent | no reuse permission; Power BI files crawled from public URLs |
| FDABench | MIT | https://github.com/fdabench/FDAbench `LICENSE` | its databases come from BIRD, next row |
| BIRD databases | CC BY-SA 4.0 | https://bird-bench.github.io/ | **ShareAlike** |
| KramaBench | no licence file in the repo; card says only "cc" | https://github.com/mitdbg/KramaBench ; HF card eugenie-y/KramaBench | unclear variant |
| RelBench | differs per database, below | `STATS/databases.parquet` at https://huggingface.co/datasets/stanford-star/relbench-v1 | mixed |

RelBench v1 databases, from that file: rel-amazon "No explicit license"; rel-avito and rel-event Kaggle rules, "competition use only, no redistribution"; rel-hm "non-commercial and academic research only, no redistribution"; rel-f1 CC BY-NC-SA 3.0; rel-stack CC BY-SA 4.0 (older posts 2.5/3.0); rel-trial ClinicalTrials.gov terms, attribution required. The newer relbench-v2-extra card lists rel-salt (SAP SALT, enterprise B2B sales) as CC BY-NC-SA 4.0.

**What this means for a business report (my reading, not legal advice).** We can cite the paper's findings and numbers in our own words. We should not copy or adapt its YAML ontologies, corrected answers or question files into a report that may be used commercially. BI-Bench gives no reuse permission at all. Safest: cite the results, test on other data.

---

## 2. Studies closest to "does the choice of ontology matter?" (Task B)

### 2.1 Orzechowski et al., "What Does an Ontology Catch?" (body read in full, appendix in part)
https://arxiv.org/abs/2610.37809 , 27 Oct 2026. ACK Cyfronet AGH, AGH University, Sano Centre (Krakow). Polish public funding. No product interest seen.
**The best-designed comparison found.** Three sources of ontology (published by the graph's owner, mined from the data, written by Claude Opus 5.5), 7 models, 210 UniProt test questions, 3 attempts each, claims fixed in advance, Holm correction.

- As *context*, published minus data-derived: **-2.1 points (95% CI -3.4 to -0.9)**. It did not repeat on a second graph (Rhea).
- As a *checker*, the published ontology raised more false alarms: +8.6 points (6.0 to 11.2) vs data-derived. On real answers its flags were hardly better than random ones.
- Accuracy by ontology in the prompt (%, Table 9):

| Model | None | Published | Data-derived | AI-written |
|---|---|---|---|---|
| Claude Sonnet 5.5 | 95.6 | 95.2 | 96.0 | 97.5 |
| Claude Haiku 5.5 | 95.7 | 93.8 | 93.0 | not run |
| Qwen3.8-27B | 80.8 | 79.7 | 80.8 | 81.9 |
| GLM-5.3-Flash | 82.4 | 86.5 | 87.1 | not run |
| DeepSeek-V4-Flash | 82.2 | 84.8 | 86.2 | not run |
| Gemma-4-31B | 15.7 | 44.4 | 52.7 | not run |
| Qwen3-Coder-30B | 1.6 | 5.9 | 9.0 | not run |

  Reading: weak models gain a lot, strong ones little or nothing. The "none" column is not one of the registered tests.
- Cost: each AI-written ontology under $1. Aligning 115 terms of a private ontology to its data took an expert three hours, and the checker then flagged *more* correct answers.
- Hiding the names dropped Sonnet from 96.0% to 68.3% on Rhea: models lean on familiar names.
- Leaves open: business data, messy records, two published ontologies side by side, mapping effort.

### 2.2 Yadav, Klinger, Peters, "Where, How, and What to Ground" (body read)
https://ceur-ws.org/Vol-4335/paper4.pdf , 2026. German Aerospace Center (DLR), University of Bamberg. No funding text seen in what I read.
Home-made ontology (95 classes) vs one ready-made (ORIONT, 49 classes), same model (Qwen3.6-35B-A3B). F1 with early grounding: **0.355 vs 0.156**; late: 0.074/0.089 vs 0.022/0.016.
Weak points: one PDF, one annotator, a *different answer key per ontology* (308 vs 176 facts), so the F1s are not strictly comparable. No question answering, no cost.

### 2.3 Baldwin and Ghanavati (read)
https://arxiv.org/abs/2604.27713 , Apr 2026. University of Maine.
Ready-made AIRO ontology (cut to 7 classes, 6 relations) vs a schema the AI made up vs no graph; 3 AI-policy documents, 42 questions, 5 runs. AI-judge score, 1 to 5:

| Model | None | AIRO | AI-made |
|---|---|---|---|
| gpt-5-mini | 4.38 | 4.56 | 4.68 |
| gpt-4.1-mini | 3.90 | 4.19 | 4.23 |
| gpt-oss:20b | 3.79 | 4.25 | 4.34 |
| nemotron:30b | 4.29 | 4.49 | 4.45 |
| granite | 3.29 | 3.56 | 3.48 |

Any graph beats none; which schema makes little difference. The pipeline also passes source text along, which may hide differences.

### 2.4 Jaldi et al. (read)
https://arxiv.org/abs/2507.09389 , Jul 2025. Wright State University.
Two public schemas each for two public graphs, GPT-4o, 24 questions, hand scores from -1 to 1. KnowWhereGraph full vs Lite: 0.38 vs 0.83 (triples form), -0.79 vs 0.50 (axioms). Enslaved.org: mixed (-0.50 vs -0.67; -0.25 vs 0.00). The simpler schema is usually, not always, better. Queries were never run to get answers.

### 2.5 Pulici et al., "Form, Definitions, Structure" (read)
https://arxiv.org/abs/2612.34915 , 21 Dec 2026. Bosch Center for AI, LMU Munich and others. No funding statement found.
Real shop-floor logs, 5 small open models, claims fixed in advance. Names of the terms only vs the full ontology: **none of the three claims held**. Only adding plain-line definitions helped, and only in one prompting style. The full ontology used 2.14 to 3.24 times the input tokens. A keyword rule scored 0.911 on the real rows.
Weak points: 30 rows (23 distinct texts), one ontology written for the data set, models up to 10B parameters.

### 2.6 Festa and Cugliari, "The Ontology Bound" (read)
https://arxiv.org/abs/2612.40776 , 22 Dec 2026. OPIT Malta, University of Pavia. Declares no external funding and no competing interests.
Made-up company with conflicting CRM and ERP records; 299 probes, 5 models, 3 runs, fixed in advance. **Registered result: no relevant benefit** (+4.7, +2.0, 0, 0, -4.0 points). After a scoring fault was found, a re-score *not planned in advance* gave +16.4, +13.4, +11.4 (significant), +6.4, +4.3 (not).
Closest to our kind of mess, but made-up data and one ontology. Its tool is open: https://github.com/rinaldofesta/evalogy (Apache License 2.0, `LICENSE`).

### 2.7 Kondo et al. (read)
https://ceur-ws.org/Vol-4085/paper41.pdf , 2025. University of Tokyo, Canon Institute, and Trust Co., Ltd., which lists a related product; JST, KAKENHI and UTEC-UTokyo funding.
19 investment notices, one small model, 5 runs. Accuracy: plain wording 66.2%, plain wording + rules **78.9%**, ontology **78.6%**, ontology + rules 81.4%. Plain-language rules gave about the same gain as the ontology. The ontology is one mix of schema.org and FIBO, **not** schema.org against FIBO.

### 2.8 Fitch and Kurtz (read)
https://arxiv.org/abs/2607.18029 , Jul 2026. Max Planck Institute for Biological Cybernetics.
One ontology shown in 8 ways, 21 questions. Best set-up: 100% with full text, 81% without comments and labels, 48% with the raw graph, 19% or lower with abstract names. Questions and ontology were developed together, and only best set-ups are reported. Readable names and descriptions matter.

### 2.9 Schema-shape studies (tables, not ontologies)
- Kanchinadam et al., https://arxiv.org/abs/2605.25838 (University of Maryland; read): 10 equivalent schemas of the same made-up data. Answers agreed between schemas only 33.85% to 88.7% of the time, by model and domain. Agreement, not correctness.
- Fürst et al., FootballDB, https://arxiv.org/abs/2402.08349 (Zurich University of Applied Sciences; EU Horizon funding; results tables read): three data models, real user questions, 100 test questions. GPT-3.5 with 30 examples: 37.0%, 37.5%, 37.0%, so **no difference**. A small trained model: 20%, 20%, 25%.

### 2.10 Older and side evidence
- Garza et al. 2016, https://doi.org/10.1016/j.jbi.2016.10.016 (Duke, NIH grants; abstract read): four ready-made clinical data models on the same registry; share of data each could hold: OMOP 76%, SDTM 55%, PCORnet 48%, Sentinel 37%. **The best model for our coverage test.**
- Bhattacharya et al., ESWC 2026, https://dspace.library.uu.nl/handle/1874/485770 (Utrecht University, TNO; method and part of results read): three ontologies, four models, but each ontology with its own items and topic, so it is not a same-data comparison. Size and depth of the ontology did not explain accuracy.
- SemTab 2021, https://openaccess.city.ac.uk/28056/1/SemTab2021_results.pdf (relevant part read): 1,101 real messy tables labelled against both DBpedia and schema.org, but with different columns labelled in each.
- da Cruz et al., https://arxiv.org/abs/2511.05991 (Granter.ai, a vendor testing its own document; read): one document, 20 questions. Plain search 60%; graph search and both ontology-guided graphs 90%; the ontology-guided graphs without the source text 15% and 20%.
- EURECOM proposal, https://www.eurecom.fr/publication/7944/download/data-publi-7944.pdf (read): plans a benchmark that includes FIBO; no results.
- Sourati et al., https://arxiv.org/abs/2610.20959 (Oracle AI, USC, UPenn; opening read only): 7 models, 1,514 tasks; says no context technique raises accuracy for agents that already investigate the data.

---

## 3. Who gains from the claim? Vendor evidence kept apart

| Claim | Who | Sells | Weak points |
|---|---|---|---|
| 16% to 54%, then 72% with ontology checks; https://arxiv.org/abs/2405.11706 (opening, results and closing parts read) | data.world | The product used in the test | Authors say the work was done with their customers. Orzechowski et al. ran the printed rules: all eight flagged 90.2% of *correct* answers |
| +17 to +23 points from a 4 KB plain document; https://arxiv.org/abs/2604.25149 (method, results and limits read) | Cube | A semantic layer | 99 questions, one sample retail data set, AI judge. The author had seen the data. They also say an agent version did **not** beat the plain schema |
| 3/10 to 10/10; https://dlthub.com/blog/ontology-benchmark (read) | dltHub | Data pipelines | 10 questions, one model, rules written to contradict common sense. On public FDA data: 8, 9 and 10 out of 10 |
| Large effects, 1,800 runs; https://arxiv.org/abs/2604.00555 (abstract and method in part) | FAOS authors, one at Novartis | Their own agent platform | Tests their own ontology and platform |

None of these compares ready-made ontologies. They are claims, not findings.

**Independent results pointing to "small or no effect":** 2.1 (strong models), 2.3 (which schema), 2.5, 2.6 (registered result), 2.7 (rules do as well), 2.9 (FootballDB). **Pointing to "it matters":** OntologyBench gold, 2.2, 2.4, 2.8, weak models in 2.1.

---

## 4. What this changes in the plan

1. **Write questions and answers before, and apart from, any ontology.** The person or model doing the mapping must not see the questions. OntologyBench's gold files break this rule.
2. **One answer key for all arms.** Yadav et al. show what goes wrong otherwise.
3. **Add a third baseline: plain-language rules with no ontology.** It matched the ontology in Kondo et al., and Cube's gain came from a plain document. A data-derived summary is a fourth candidate (2.1).
4. **Keep hints out of the "no ontology" arm.** Schema notes leaked the rules in the dltHub test.
5. **Test a strong and a weaker model.** The gain depends on it (2.1), and one model alone could give either answer.
6. **Give every ontology labels and definitions of similar quality**, or report the difference. Otherwise we measure wording, not the ontology (2.5, 2.8).
7. **Avoid data the model may know by heart**, or disguise names and report both (2.1).
8. **Size.** OntologyBench needed 311 questions to see gains of 8 to 13 points; its rerun noise was +/-4.4 points. Differences *between* ontologies may be 0 to 3 points, too small for a cheap test. Fix in advance the smallest difference that would matter to a business, and test for "no difference larger than that".
9. **Measure coverage and mapping hours**, as Garza et al. did for coverage. These may separate the ontologies more clearly than accuracy, and they are what a buyer pays for.
10. **Report wrong-join and misled-answer rates.** A bad mapping hurt more than no ontology in OntologyBench.
11. **Hand-check any public answer key** before using it.

---

## 5. Could not check

- **Search limits.** arXiv, OpenAlex, CEUR and general web searches only. Semantic Scholar refused requests (rate limit). No subscription databases, theses or non-English sources. An unpublished or oddly named comparison could exist.
- OntologyBench: per-question results are not in the public package, so my intervals could not be confirmed. Build costs were read off a chart. Funding unknown.
- KramaBench: which Creative Commons licence "cc" means.
- Hepp, Leukel, Schmitz 2007, https://doi.org/10.1007/s10115-006-0054-2 , on eCl@ss, UNSPSC, eOTD and RNTD: NOT CHECKED. Likely the best older comparison of ready-made *product* standards; worth getting.
- SemTab 2021: exact scores are only in charts.
- Garza et al.: abstract only, not the method.
- Fürst et al. and Bhattacharya et al.: not read end to end.
- Seen in search results but NOT CHECKED: arXiv 2606.31041, 2606.03145, 2610.23317, 2609.27257, 2609.15779, 2611.12114, 2605.19518, 2603.10700, 2608.20661, 2604.12025, 2602.00029, and an Atlan vendor post. Abstract only: 2602.11886; Bjarsch et al., https://doi.org/10.1002/adem.202503152 .
- No independent test of Palantir, Microsoft Fabric IQ and dbt on the same data turned up in one search; that search was not exhaustive.
