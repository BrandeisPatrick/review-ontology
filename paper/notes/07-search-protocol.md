# Search plan for the systematic review, with a trial run

Date: 2026-12-27. Screener and author of this note: Claude Opus 5.6 (an AI model). No human has checked any decision below.
Scripts: `search/run_search.py`, `search/dedup_gold.py`, `search/sample.py`, `search/reviews.py`, `search/external_recall.py`, `search/outside_review_names.py`. Strings: `search/strings.json`.
Raw results, with the full address of every request: `search/trial/*_hits.csv`.

## 1. Main points

1. **The language-model part of the question was reviewed two months ago.** A PRISMA review dated 2026-10-23 covers 174 studies where an ontology guides a language model (data CC BY 4.0). In 130 of them the effect of the ontology was tested against the same set-up without it. We should build on it, not repeat it.
2. **It does not answer our question.** Only 7 of the 174 are in "Finance & Business". Its extraction sheet names the ontology used: FIBO appears in 1 study, schema.org in 6, and GoodRelations, gist, BFO, GS1 and REA never (`trial/outside_review_ontology_names.txt`). The sheet has no field for cost, upkeep or who paid. I found no review that compares ready-made ontologies on cost and results for a business reader.
3. **The search is feasible for an AI first screener, not for a human alone.** The proposed string gives 2,196 records after removing duplicates, a little over the 500-2,000 target. About 190 (rough range 90-360) should pass title and abstract as direct evidence.
4. **None of the 7 direct-evidence papers in the sample compares two ready-made ontologies,** as far as the abstracts show. With 0 in 100 records, the true share could still be up to about 3%.
5. **The search misses business papers that use other words.** It found 5 of 6 test papers from my own web searches, but only 3 of 7 business papers from the outside review. So we must also import that review's list and follow citations.

## 2. Has our review already been done?

"Opened" says what I read. Counts come from that source.

| Review | Date | Covers | Studies | Opened | What a business reader still lacks |
|---|---|---|---|---|---|
| Alzahrani, Saleh, Bedewi, "Integrating Ontologies with LLMs..." https://zenodo.org/records/23599268 | 2026-10-23 | Ontology that guides or checks a language model; 7 databases, 2023 to Aug 2026 | 174 (from 4,048 records) | Data package, protocol, extraction sheet in part; not the article | Which ontology to pick, cost, upkeep, vendor interest (none of its ten quality questions asks). Preprints excluded, so OntologyBench-type work is absent. 7 business studies |
| Li, Garijo, Poveda-Villalon, "LLMs for Ontology Engineering" https://doi.org/10.1177/22104968261465514 | 2026 | Building ontologies with language models | 36 papers (30 in the 2025 manuscript) | Abstract; manuscript in part | Whether the ontology then helps a business |
| Rihter (thesis), "Knowledge Graphs' Enterprise Benefits, Adoption Barriers..." https://doria.fi/handle/10024/195125 | 2026 | Benefits and barriers, academic and commercial sources | Not checked | Abstract only (site blocks scripts) | Closest in spirit. By its abstract, it could not separate the effect of graphs from that of ontologies |
| "Ontology-driven Business Intelligence Components" https://doi.org/10.34190/ejkm.24.1.4277 | 2026 | Ontologies in reporting systems, 2011-2024 | 27 | Abstract | Named ontologies, cost |
| Mohammad et al., knowledge management with knowledge graphs https://ideas.repec.org/a/igg/jkm000/v21y2025i1p1-29.html | 2025 | Knowledge management systems, 2005-2024 | 73 (from 18,900) | Abstract | Measured effect, cost |
| "RAG and ontologies" review https://ceur-ws.org/Vol-4176/ontollm-2.pdf | 2025 | Ontologies and graphs with retrieval | 20 (from 4,641) | Count passage only | Business data, cost |
| Bian, "LLM-empowered knowledge graph construction" https://arxiv.org/abs/2510.20345 | 2025 | Building graphs with language models | No count found | First page | Ontology choice, cost |
| Rajabi, Rahnamafard, "Conceptual model of Enterprise ontology" https://arxiv.org/abs/2501.10847 | 2025 | Compares enterprise ontology models by criteria | Not found | First pages | Comparison is on paper, not on data |
| Wilson et al., "ontology quality assessment" https://doi.org/10.3233/SW-233393 | 2023 | Quality measures for ontologies | 30 core papers | Text in part | Whether higher quality gives better business results |
| Bernabe et al., foundational ontologies in biomedicine https://doi.org/10.1186/s13326-023-00300-z | 2023 | Very general ("upper") ontologies | 79 | Abstract | Biomedical only. Only 1 paper tested the claims by experiment |
| "A survey on supply chain ontologies" https://doi.org/10.4995/ijpme.2023.18702 | 2023 | Supply chain | 22 models | Abstract | Measured effect, cost |
| "Ontologies in Data Warehouse/BI Systems" https://doi.org/10.1016/j.jjimei.2022.100131 | 2022 | Data warehouses | Not found | Abstract | Measured effect, cost |
| Buchgeher et al., graphs in manufacturing https://arxiv.org/abs/2012.09049 | 2021 | Manufacturing | 24 primary studies | Text in part | Says empirical work is largely missing |
| "A Survey of Top-Level Ontologies" https://doi.org/10.17863/cam.58311 | 2020 | Upper ontologies, for the UK digital twin programme | Not checked | Abstract | Design choices, not results |
| Leinweber et al., "Enterprise Ontologies" https://www.scitepress.org/Papers/2014/50811/50811.pdf | 2014 (before the window) | Enterprise ontologies 2007-2013 | 40 (from 135) | Text in part | Old; lists topics, not effects |

Search for a review on ontology cost: 6 hits, none on what an ontology costs to build and keep. Full list: `trial/reviews_candidates.csv`.

**Verdict:** not done, but the gap is narrower than the brief assumed. The open part is: ready-made ontologies side by side, on business data, with cost, upkeep and vendor interest.
**Suggested change to the plan:** import the 174 studies with credit, take the business and manufacturing ones to full text, and spend our own search on cost, upkeep, data integration, preprints and pre-2023 work.

## 3. Rules followed

| Guide | What we take from it |
|---|---|
| PRISMA 2020, https://pmc.ncbi.nlm.nih.gov/articles/PMC8005924/ (CC BY 4.0) | Item 7: full search strategy for every source. Item 8: how many screeners, whether independent, and details of automation tools |
| PRISMA-S, https://pmc.ncbi.nlm.nih.gov/articles/PMC7839230/ (CC BY 4.0) | Items 8, 9, 13, 15, 16: strings exactly as run, limits, dates, totals per source, how duplicates were removed. It also says to remove abstracts before sharing files publicly, so abstracts are not in this repository |
| Kitchenham and Charters, https://legacyfileshare.elsevier.com/promis_misc/525444systematicreviewsguide.pdf | Section 6.2.3: report Cohen's kappa; a single researcher should re-screen a random sample |
| Garousi, Felderer, Mantyla, https://arxiv.org/abs/1707.02553 | Guideline 8, stopping rules for web sources: nothing new appears, top N hits only, or all evidence. Its checklist asks "Is there vested interest?" |

The last two are used because business evidence sits in reports, product pages and code, not only in papers.

## 4. The two searches

**S1, inventory of ready-made ontologies.** Purpose: a list of names, not a list of papers.
Keep an ontology if all five hold: covers a business topic or is an upper ontology used in business; a file can be downloaded; licence is stated (or marked "none stated"); an update in the last 3 years or a formal standard; English documentation.

| S1 source | Result today | State |
|---|---|---|
| Linked Open Vocabularies (LOV) https://lov.linkeddata.es/dataset/lov/vocabs | 1,874 vocabularies | Page readable through the web reader; its API dropped the connection |
| OBO Foundry https://obofoundry.org/registry/ontologies.jsonld | 269 entries, 214 not obsolete | OK, mostly biomedical |
| W3C https://api.w3.org/specifications | 67 of 1,726 titles contain "ontology" or "vocabulary" | OK; most are about the OWL language itself |
| OMG https://www.omg.org/spec/ | List page opens | To be read by hand |
| GitHub search | 644 (topics ontology + owl), 68, 76, 21, 0 | OK for searching; single repositories were blocked here |
| OpenAlex / DBLP / Zenodo | 309 / 1,530 / 45 (25 taken) | OK |
| BARTOC, DBpedia Archivo, ISO open data, IOF repository | none | Not reachable today |

S1 gives 1,802 unique records and finds 3 of 4 known papers (GoodRelations and two on FIBO). The miss is "The Enterprise Ontology" (1998), older than the 2005 limit. We use the papers only to find names.

**S2, measured evidence.** 2005-2026, title and abstract. The six groups of the improved string (exact text in `strings.json`):

| Group | OpenAlex string | OpenAlex | Semantic Scholar | arXiv |
|---|---|---|---|---|
| a | (ontology OR "semantic layer") AND ("text-to-SQL" OR "natural language interface" OR "question answering" OR "retrieval-augmented generation" OR GraphRAG OR "LLM agents") AND (enterprise OR business OR corporate OR industrial OR financial OR "relational database") | 336 | 249 | 40 |
| b | "knowledge graph" AND ("text-to-SQL" OR "question answering" OR "retrieval-augmented generation" OR GraphRAG) AND (enterprise OR business OR corporate OR "customer service") | 434 | 260 | 54 |
| c | ontology AND ("cost estimation" OR "development effort" OR "engineering effort" OR "maintenance cost" OR "maintenance effort" OR "return on investment" OR "reuse cost") | 446 | 358 | 11 |
| d | title: (ontology OR ontologies OR "ontology-driven"); plus ("controlled experiment" OR "empirical study" OR "empirical assessment" OR "empirical evaluation" OR "laboratory experiment" OR "feasibility study") AND (enterprise OR business OR "conceptual modeling" OR "conceptual schema" OR "foundational ontologies" OR reuse OR reusing) | 104 | 298 | 3 |
| e | ("ontology-based data access" OR "ontology-based data integration" OR OBDA) AND (benchmark OR industrial OR enterprise OR company OR deployment) | 143 | failed (rate limit) | 11 |
| f | title: ("ontology quality" OR "quality of ontologies" OR "ontology evaluation"); plus (metrics OR model OR framework) | 134 | not run | 3 |

Other sources in round 2: DBLP 104 + 199 + 16 (titles only). Crossref cannot do AND, so its hit counts (370,000 to 7.4 million) mean nothing; we took the first 100 for each of 4 strings. GitHub 6, 13, 64 (50 taken). Zenodo 13.
Web search: 7 queries logged in `trial/grey_web_log.csv`. The tool gives no hit count and no repeatable address. The return-on-investment figures it surfaced come mostly from vendors or studies they paid for.
Scopus and Web of Science need a licence and were not searched.

## 5. Trial results

| | Round 1 | Round 2 (improved once) | Proposed final string |
|---|---|---|---|
| Change | One broad string | Six groups | Round 2 plus two small groups, minus Crossref, GitHub, Zenodo |
| Records | 1,659 | 3,685 | 3,343 |
| After removing duplicates | 1,168 | 2,533 | **2,196** |
| Known papers found, tuning list (13) | 6 | 11 | 12 |
| Known papers found, web-search list (6) | 1 | 5 | 5 |

- The tuning list was used to improve the string, so its score flatters us. The two small groups were added after seeing which papers round 2 missed; that is not a test.
- The web-search list was not used for tuning, but I had seen it before writing round 2.
- Fairer outside test: the 174 studies of the 2026 review. The final string finds 16 of 174 overall, 3 of 7 in Finance & Business, 9 of 19 in Manufacturing. Low overall is expected, since most are medical, building or education. 3 of 7 for business is weak.
- Still missed: the REA modelling experiment (https://doi.org/10.1145/2060329.2060367) and OMD-GraphRAG (https://arxiv.org/abs/2603.25152).
- One source alone is not enough. "Increasing the LLM Accuracy...", 2405.11706, was found by arXiv and Semantic Scholar but not by OpenAlex or DBLP.
- Crossref, GitHub and Zenodo are dropped from automatic screening because the 18 sample records found only there gave no paper to include (1 unclear). GitHub and Zenodo stay as hand-checked web sources.

Which source found which known paper: `trial/S2_R1_gold.csv`, `S2_R2_gold.csv`, `S2_FROZEN_gold.csv`.

## 6. Reading a random sample of 100

Drawn from the 2,533 round 2 records with fixed seed 20261227. All decisions with reasons: `trial/S2_R2_sample100_screened.csv`. 24 records had no abstract.

**Include** if all four hold:
1. It uses an ontology, a semantic layer, or a knowledge graph with a defined schema.
2. The data or task belongs to running an organisation, or it is a general study of ontology cost, effort or reuse.
3. It reports a measurement: accuracy, coverage, hours, money, speed, upkeep.
4. Full text is available, 2005-2026.

Two classes: **direct** (the ontology, semantic layer or its cost is what is studied) and **side** (graph on business data, but the ontology's own share cannot be seen).

| Result | Count of 100 |
|---|---|
| In, direct | 7 |
| In, side | 10 |
| Unclear, needs full text | 6 |
| E1 off topic, or "ontology" in another meaning | 25 |
| E2 not business data and not general cost | 21 |
| E3 no measurement | 18 |
| E4 ontology or graph is not what was tested | 9 |
| E5 wrong type (review, proceedings, data record) | 4 |

Projection to the final string, using the 82 sample records found in the sources we keep:

| | Share | Expected records | Rough 95% range |
|---|---|---|---|
| Direct | 7 of 82 (8.5%) | 187 | 92-364 |
| Direct + side | 17 of 82 (20.7%) | 455 | 294-675 |

These are numbers after title and abstract, before full text. In the outside review 174 of 391 (45%) survived full text. At that rate we would keep roughly 40-160 direct studies; this is a guess, not a measurement.
Of the 7 direct papers, I marked 2 as weak sources because the abstracts claim large gains with little detail.

**So the review must be cut to fit:** only direct studies are read in full and extracted. Side studies are counted in a one-page map.

## 7. Screening protocol

1. **Freeze** strings, rules and codes in the repository before the real run. Rerun all sources on one day.
2. **First screen:** two AI models from different makers, same written rules, "when in doubt, include". Both say no: out. Anything else: next step. This needs about 0.9 million input tokens per model (my estimate: 2,200 records at 400 tokens) and the owner's approval, because it is a paid model run. Fallback: Claude twice in fresh sessions, reported as one screener, not two.
3. **Third look:** a fresh session settles disagreements with a written reason.
4. **Human check (the owner, about 1.5-2 hours, my estimate):** 50 random exclusions and 25 random inclusions without seeing the AI decision, then 8-10 extraction forms against the papers.
   - No wrong exclusion in 50 means at most about 6% are wrong, with 95% confidence. That is a loose guarantee, and the report must say so.
   - If 2 or more of the 50 are wrong, rewrite the rule and screen again.
5. **Agreement:** Cohen's kappa between the two models and between AI and human, plus plain percent agreement, because kappa behaves badly when few records are included. The outside review got 0.62-0.68 between models. Set the pass mark before the run (proposal: 0.60).
6. **Add by hand:** the 174 studies, and references and citations of every direct study.
7. **Web and vendor sources:** first 30 hits per query, then stop. Always a separate table, never mixed with independent studies.
8. **Disclosure text:** "Titles and abstracts were screened by AI models [names, versions, dates]. One human checked a random sample of [n]. Claude also wrote parts of this review."

**Extraction form:** ID and link; year; type; who wrote it, employer, who paid, what they sell; ontology name, version, licence, size; ready-made, home-made or AI-built; business task; data set, size, licence, messiness; model used; comparison (none, no ontology, other ontology); same effort on both sides (yes/no); result with and without; number of questions or cases; set-up hours; money; running cost; upkeep; negative findings; quote and page for each number.

**Trust checklist (yes / partly / no / not said):**
1. Compared with the same set-up without the ontology?
2. Same model, data and effort on both sides?
3. Real or realistically messy data?
4. Enough cases, with a range or test?
5. Answers checked by people or against a fixed key?
6. Test questions independent of the ontology's authors?
7. Data and code open?
8. Do the authors or funders sell the thing tested?
9. Failures and costs reported?

Question 8 sets a ceiling: if yes, the study cannot rate above C on its own.

**Evidence grades for managers:**

| Grade | Meaning | Plain words |
|---|---|---|
| A | Two or more independent fair comparisons on business data agree | Safe to plan on |
| B | One independent fair comparison | Likely; run a pilot |
| C | Only vendor-linked tests, or weak comparisons | A claim, not proof |
| D | Opinion or a single story | Do not budget on it |

## 8. PRISMA flow, filled with trial numbers

```
IDENTIFIED (round 2, 2026-12-27)                      OTHER ROUTES (not yet run)
 OpenAlex 1,597 | Semantic Scholar 1,165               174 studies of the 2026 review
 Crossref 400 | DBLP 319 | arXiv 122                   citation chasing
 GitHub 69 | Zenodo 13        total 3,685              web and vendor sources
            |
 duplicates removed 1,152
            |
SCREENED ON TITLE/ABSTRACT   2,533 available -> 100 random (trial)
            |                    excluded 77: E1 25, E2 21, E3 18, E4 9, E5 4
            |
FULL TEXT WANTED             23 (7 direct, 10 side, 6 unclear)
            |
FULL TEXT READ               0 (not part of the trial)
            |
INCLUDED                     not known yet
```

## 9. Repeating this

- Run `python3 search/run_search.py S2 R2 <folder>`, then `R2x`, then `dedup_gold.py`. Runs took 13 to 74 seconds.
- OpenAlex charges searches against a daily allowance ($0.001 per request here). Its documents give $0.10 a day without a key and $1 with a free key (https://developers.openalex.org/how-to-use-the-api/rate-limits-and-authentication). Replies here showed a $500 daily allowance although the script sends no key; I do not know whose allowance that is. No prepaid credit was shown.
- Semantic Scholar without a key refused many requests (error 429) and needed retries. A free key needs an account, so the owner's yes.
- DBLP's normal search page now blocks scripts; its public query service (https://sparql.dblp.org/sparql) works.
- Round 2 combined two Semantic Scholar pulls. The repeated 509 records are not counted in 3,685 but add 2 unique records to the 2,533.

## 10. Could not check

- Group e in Semantic Scholar: refused on every try. Group f was not sent there.
- BARTOC, Archivo, ISO open data and the IOF repository: not reachable from here.
- Whether any of the 174 studies compares two ontologies: a keyword search of the extraction sheet found none, but I did not read all rows.
- The article behind the 174-study data package: not opened; I do not know if or where it is published.
- The Rihter thesis: site blocks scripts, abstract only. It should be read by a person before the plan is final.
- "Using Ontologies with LLMs: A Survey" (https://doi.org/10.1007/978-3-032-23021-8_20) and "Application of Ontologies in the Enterprise" (https://doi.org/10.1007/978-981-19-2065-3_68): no abstract available, not opened.
- My 100 decisions were made once, by one AI model, from titles and abstracts. No agreement figure exists yet.
- The web sources in `grey_web_log.csv` were not opened, except the papers named in this note.
- Token and hour figures in section 7 are estimates.
