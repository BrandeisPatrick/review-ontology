# 11 - Tooling and test harness (build side)

Date: 2026-12-27. Machine: 4 CPU cores (Intel Xeon 2.10 GHz), 15 GB memory, no graphics card, 60 GB free disk, Python 3.13.18, Java 21, Docker client but **no Docker daemon**.

How to read this file:
- **Start check** = I installed the tool and ran it on 3 made-up rows to see that it starts. It is not a result and says nothing about quality or speed.
- **Published** = a number from a paper, thesis or results file I opened. Each has a URL.
- **Estimate** = my arithmetic from published numbers. Marked as such.
- No model or paid service was called.

## 0. What changes the plan

1. **Everything needed runs free on this machine.** Compute is minutes; the model calls will be the cost. No rented machine is needed for the build side.
2. **Use 100k to 1M triples per graph, plus at most one 5M scale check.** At 5M the Python checker pySHACL would need about 15 GB (estimate from published figures), which is the whole machine. Apache Jena needs about 3 GB for the same check.
3. **The usual ontology tools see only half of schema.org.** ROBOT opens the file and keeps the class tree (1,042 classes), but recognises **none** of its 1,694 properties as object or data properties (counted after loading). schema.org ties properties to classes with its own `domainIncludes`, which is not OWL. A subset cut with ROBOT would therefore very likely lose the relations (inferred; I did not run the extraction on schema.org). So one plain, fixed routine must cut the subset for *every* ontology, or the comparison is unequal from the first step.
4. **The ontologies differ about 47-fold in size.** Rough tokens (bytes / 4): gist 39,000; schema.org 272,000; FIBO production 1.85 million. FIBO will not fit in a prompt. All need the same search tool and the same token cap.
5. **Add one arm nobody asked for: the ontology as SQL views.** Without it, "graph versus SQL" mixes three things: cleaning, vocabulary and query language. A published test on the same data found SQL at 47% and SPARQL at 3.3% (best model each, schema given, no examples), so the language alone can swamp any ontology effect. Source: https://arxiv.org/abs/2411.05521
6. **Runs cannot be made identical, only repeated.** The Claude Messages API page lists no `seed`, `temperature` or `top_p` (I searched the full text: https://platform.claude.com/docs/en/api/messages/create.md). So: at least 3 repeats, and every raw output saved.

## A. Tools compared, one pick per step

Versions and dates: PyPI JSON (`https://pypi.org/pypi/<name>/json`), git tags, or Maven Central metadata, read today. Licence: the licence file in the repository.

### Step 1. Tables to graph

| Tool | Version, date | Licence | Verdict |
|---|---|---|---|
| **Morph-KGC (PICK)** | 2.11.0, 2026-12-16 | [Apache-2.0](https://raw.githubusercontent.com/morph-kgc/morph-kgc/main/LICENSE) | Reads CSV, Excel, Parquet, JSON, XML, databases. Takes RML and the shorter YARRRML mappings. Writes straight into Oxigraph. [Docs](https://morph-kgc.readthedocs.io/en/stable/documentation/) |
| Ontop | 5.5.0, 2026-02-14 ([releases](https://ontop-vkg.org/guide/releases.html)) | [Apache-2.0](https://raw.githubusercontent.com/ontop/ontop/master/LICENSE.txt) | Leaves data in the database and translates SPARQL to SQL; supports DuckDB. The natural choice for a company that may not copy data. Not picked: one more moving part. |
| SPARQL Anything | 1.3.0, 2026-10-19 | [Apache-2.0](https://raw.githubusercontent.com/SPARQL-Anything/sparql.anything/main/LICENSE) | Good for odd file types. Its Python wrapper fetches a program from GitHub at first use and **failed here** (GitHub API closed to this session). |
| Plain Python | - | - | Fallback only, for what a mapping cannot say. Any use is logged. |

Why a mapping file and not free Python: it can be compared line by line across ontologies, the same program runs it for all, and hidden hand-cleaning cannot slip in. Note: Morph-KGC starts 2 x CPU processes by default; set `number_of_processes: 2` to save memory. DuckDB is not on its source list, so pass Parquet files or data frames.

### Step 2. Storage and query

| Tool | Version, date | Licence | Verdict |
|---|---|---|---|
| **pyoxigraph / Oxigraph (PICK, graph)** | 0.5.14, 2026-12-09 | [MIT](https://raw.githubusercontent.com/oxigraph/oxigraph/main/LICENSE-MIT) or Apache-2.0 | One pip install, no server. Weak spot: its own [README](https://raw.githubusercontent.com/oxigraph/oxigraph/main/README.md) says query evaluation "has not been optimized yet". `Store.query` has **no time-out argument** (checked), so run queries in a separate process that can be stopped. |
| **Apache Jena (PICK, second engine and large SHACL)** | 6.4.0, 2026-12-12 | [Apache-2.0](https://raw.githubusercontent.com/apache/jena/main/LICENSE) | Java, 27 MB. Used to cross-check answers and to check graphs above ~500k triples. |
| QLever | 0.7.0, 2026-12-04 | [Apache-2.0](https://raw.githubusercontent.com/ad-freiburg/qlever/master/LICENSE) | Much the fastest and smallest in the Freiburg tests (its own makers). Needs a system package or Docker. Keep as plan C. Not start-checked. |
| **DuckDB (PICK, no-ontology arm)** | 2.0.1, 2026-11-20 | MIT (PyPI) | Takes 10.6 GB memory by default here; cap it at 4 GB. |
| Neo4j (side note) | 2026.11.0, 2026-12-08 | [GPL-3.0](https://raw.githubusercontent.com/neo4j/neo4j/master/LICENSE.txt) (community code) | Property graph. Reading RDF ontologies needs an add-on, [neosemantics](https://neo4j.com/labs/neosemantics/). It would test another question, so it stays out. |
| Kuzu (side note) | 0.11.3, 2025-10-10 | [MIT](https://raw.githubusercontent.com/kuzudb/kuzu/master/LICENSE) | **Last release and last commit are both 2025-10-10.** Its fork [Ladybug](https://github.com/LadybugDB/ladybug) is at 0.24.1 (2026-12-23), MIT. A useful warning on vendor risk for the report. |

### Step 3. Checking

| Tool | Version, date | Licence | Verdict |
|---|---|---|---|
| **pySHACL (PICK up to ~500k triples)** | 0.40.2, 2026-10-28 | [Apache-2.0](https://raw.githubusercontent.com/RDFLib/pySHACL/master/LICENSE.txt) | Easy, but slow and memory-hungry (section D). |
| **Jena `shacl` (PICK above that)** | 6.4.0 | Apache-2.0 | Same shapes file. |
| maplib | 0.29.0, 2026-12-01 | Apache-2.0 core | Fastest at validation in the paper below, but its [README](https://github.com/DataTreehouse/maplib) now marks SHACL "EE": paid edition. **Out: no paid software.** |
| **ROBOT + ELK (PICK, ontology consistency)** | ROBOT 1.9.11, 2026-10-01; ELK 0.6.0, 2024-05-24 | [BSD-3 style](https://raw.githubusercontent.com/ontodev/robot/master/LICENSE.txt); [Apache-2.0](https://raw.githubusercontent.com/liveontologies/elk-reasoner/main/LICENSE.txt) | Only for the OWL ontologies (gist, FIBO, home-made), once each. |
| HermiT | 1.4.5.519, 2020 on Maven | LGPL-3.0 ([README](https://raw.githubusercontent.com/phillord/hermit-reasoner/master/README.txt)) | Bundled in ROBOT. Old; use only if ELK misses something. |
| owlrl / reasonable | 7.6.2, 2026-07-08 / 0.4.4, 2026-05-28 | [W3C](https://raw.githubusercontent.com/RDFLib/OWL-RL/master/LICENSE.txt) / BSD-3 | Full reasoning over the data is **not** in the main test: owlrl turned 7 toy triples into 136. Add only the "is a kind of" chain with one fixed query, the same for each ontology. |

### Step 4. Duplicate finding

| Tool | Version, date | Licence | Verdict |
|---|---|---|---|
| **Splink (PICK)** | 5.0.0, 2026-09-28 | [MIT](https://raw.githubusercontent.com/moj-analytical-services/splink/main/LICENSE) | UK Ministry of Justice, runs on DuckDB, needs no training data ([README](https://raw.githubusercontent.com/moj-analytical-services/splink/main/README.md)). The makers [claim](https://moj-analytical-services.github.io/splink/) a million records on a laptop in about a minute (untested by us). Version 5 changed the set-up call, so older examples fail. |
| dedupe | 3.0.3, 2024-08-15 | [MIT](https://raw.githubusercontent.com/dedupeio/dedupe/main/LICENSE) | Needs a person to label training pairs ([README](https://raw.githubusercontent.com/dedupeio/dedupe/main/README.md)). |
| recordlinkage | 0.16, 2023-07-20 | [BSD-3](https://raw.githubusercontent.com/J535D165/recordlinkage/master/LICENSE) | No release for over three years. |

### Step 5. Cutting an ontology down

- **PICK: one fixed routine of our own** for all ontologies: chosen classes, their parents, the properties that touch them, labels and definitions. Reason: point 3 above.
- ROBOT `extract` (SLME module, BOT method) starts and works on the toy. Use it only as a cross-check on gist and FIBO.
- schema.org opened in ROBOT in 2.1 s: 1,042 classes, 0 object properties, 0 data properties.

### Step 6. Ontology quality

- **OOPS!** 0.2.0 (2025-06-24), code [Apache-2.0](https://github.com/oeg-upm/OOPS). Web page or local build.
- **FOOPS!** 0.4.0 (2026-05-04), [Apache-2.0](https://raw.githubusercontent.com/oeg-upm/fair_ontologies/main/LICENSE). Scores how findable and documented an ontology is, **not** whether it helps a business.
- **PICK: none in the scored test.** Quote both as a side table. Send only public ontologies to their websites.

### Harness library

- **PICK: Inspect AI** 0.3.298 (2026-12-16), MIT, by the UK AI Security Institute. It already has [limits](https://inspect.aisi.org.uk/setting-limits.html) on tokens, turns, messages, time and dollars, and it writes a full log of each run.

## B. Start checks and the one-time parse

Not results. Time includes loading the library. Rows: 3 made-up customers.

| Tool | Time | Peak memory | Outcome |
|---|---|---|---|
| Morph-KGC 2.11.0 | 2.9 s | 211 MB | 6 triples |
| pyoxigraph 0.5.14 | under 0.1 s | 29 MB | 7 triples, query ran |
| DuckDB 2.0.1 | 0.1 s | 80 MB | query ran |
| pySHACL 0.40.2 | 0.4 s | 51 MB | found the planted error |
| owlrl 7.6.2 / reasonable 0.4.4 | 0.1 s / 0.1 s | 44 / 30 MB | ran |
| Splink 5.0.0 | 1.1 s | 210 MB | 1 candidate pair |
| Ladybug 0.24.1 | 0.1 s | 83 MB | ran |
| rdflib 7.6.0, sqlglot 30.41.0, rapidfuzz 4.0.1 | about 0.1 s each | up to 32 MB | ran |
| ROBOT 1.9.11 (version, ELK, HermiT, extract) | 0.6 to 1.4 s | 144 MB | all four ran |
| Jena 6.4.0 (`arq`, `shacl`) | 1.1 s / 1.0 s | not measured | ran; found the planted error |
| Inspect AI 0.3.298 (offline mock model) | 6.1 s | not measured | success, log written |
| SPARQL Anything 1.3.0 | - | - | **FAILED**: needs a GitHub download that is blocked here |

Install size: 544 MB (Python tools), 80 MB (ROBOT), 27 MB (Jena), 208 MB (Inspect). ROBOT and Jena came from Maven Central because GitHub release downloads are blocked here.

Ontology release files, parsed once each:

| File | Release | Triples | Classes | Properties | pyoxigraph | rdflib |
|---|---|---|---|---|---|---|
| [schema.org current](https://schema.org/version/latest/schemaorg-current-https.ttl) | v30.1, 2026-09-15 | 17,515 | 1,016 (rdfs) | 1,694 | 0.06 s, 35 MB | 0.59 s, 51 MB |
| [gist core](https://w3id.org/semanticarts/ontology/gistCore) | 14.1.0, 2026-04-17 | 2,533 | 96 (owl) | 66 object + 50 data | 0.01 s, 30 MB | 0.25 s, 32 MB |
| [FIBO production](https://spec.edmcouncil.org/fibo/ontology/master/latest/prod.fibo-quickstart.ttl) | "latest"; newest tag master_2026Q3, 2026-10-15 | 116,089 | 2,395 (owl) | 689 object + 180 data | 0.33 s, 75 MB | 4.04 s, 190 MB |
| [FIBO development](https://spec.edmcouncil.org/fibo/ontology/master/latest/dev.fibo-quickstart.ttl) | same | 125,393 | 3,190 (owl) | 1,042 + 266 | 0.37 s, 79 MB | 4.39 s, 201 MB |

All load easily. FIBO counts include the outside vocabularies bundled in the file. The FIBO file says only "latest", not a quarter, so **keep our own copy and its fingerprint** (SHA-256 starts 906795841855cfd9; schema.org 7f15ca89398c4f23; gist 7476f1d2ad7cd711).

Licences: gist [CC BY 4.0](https://raw.githubusercontent.com/semanticarts/gist/main/LICENSE.txt), also stated inside the file. FIBO [MIT](https://raw.githubusercontent.com/edmcouncil/fibo/master/LICENSE). schema.org: vocabulary is [CC BY-SA 3.0](https://schema.org/docs/terms.html) (**ShareAlike flag**), while its [repository](https://raw.githubusercontent.com/schemaorg/schemaorg/main/LICENSE) is Apache-2.0. A changed copy of the schema.org vocabulary may have to carry ShareAlike; I am not giving legal advice on that.

## C. The test harness

### C1. Folders

```
ontology-review/
  GOAL.md  LOG.md  requirements.lock
  config/      limits.yaml  models.yaml  arms.yaml       (frozen by a git tag)
  data/raw/    untouched files + SOURCES.csv (URL, licence, date, SHA-256)
  data/clean/  shared cleaning output + entity_id crosswalk
  ontologies/  <name>/<version>/ original file, licence, subset.ttl, SHA-256
  questions/   dev.jsonl  test.jsonl (sealed)  gold.jsonl
  prompts/     one file per step, numbered, never edited in place
  harness/     fixed code: clean, subset, build, check, tools, score, stats
  tests/       scorer and tool tests
  runs/<run_id>/  manifest.json  mapping.yml  build_log.jsonl  graph.nt.gz
                  shacl.json  answers.jsonl  inspect.eval  scores.csv
  results/     tables made only by code from runs/
```

### C2. Steps: who does what

| # | Step | Done by | Same for all arms? |
|---|---|---|---|
| 1 | Fetch, fingerprint, profile tables | fixed code | yes |
| 2 | Clean and find duplicates (Splink, one setting) | fixed code | **yes: the result goes to SQL too** |
| 3 | Pick relevant classes, then cut the subset | model picks, code cuts | same calls, same token cap |
| 4 | Write the mapping (YARRRML), or the views and data dictionary for the SQL arm | **model** | same budget |
| 5 | Build the graph | fixed code | yes |
| 6 | Check: runs without error, rows covered, SHACL, facts that survived | fixed code | yes |
| 7 | Answer questions with tools | **model** | same limits |
| 8 | Score | fixed code | yes |
| 9 | Tables and uncertainty | fixed code | yes |

### C3. Arms

| Arm | Data | Vocabulary | Query | Why it is there |
|---|---|---|---|---|
| S0 | raw tables | none | SQL | the true "do nothing" case |
| S1 | cleaned tables + entity_id | model-written dictionary and views | SQL | no ontology, but **same preparation effort** |
| G-home | cleaned | small home-made ontology | SPARQL | second baseline |
| G-x | cleaned | each ready-made ontology | SPARQL | the ontologies under test |
| **V-x** | cleaned | best ready-made + home-made | **SQL views named after the ontology** | separates vocabulary from query language |

What each gap tells us: S1 minus S0 = cleaning and documentation. V-x minus S1 = vocabulary. G-x minus V-x = graph and SPARQL. G-x against G-y = choice of ontology.

### C4. "Same effort": how it is enforced

Proposed starting values. **Set them on the dev questions, then freeze them before any scored run.**

| Limit | Mapping step (per data set x arm x repeat) | Question step (per question) |
|---|---|---|
| Tool calls | 30 | 10 |
| Of which builds / queries | 6 builds | 6 queries |
| Tokens (in + out) | one fixed cap, same for all arms | one fixed cap |
| Time | 30 min | 5 min; 60 s per query |
| Result shown | first 50 rows, 4,000 tokens | first 50 rows, 4,000 tokens |
| Human help | 0 minutes | 0 minutes |

- Counting is done in the tool wrapper and by Inspect, never by asking the model to behave.
- The last build that ran without error is used. If none did, the arm scores zero there; it is not dropped.
- Hitting a limit counts as wrong **and** is reported in its own column, so a too-tight limit is visible.
- Each attempt writes a line: time, attempt number, tokens, dollars, error text, SHA-256 of the mapping.
- Any human minute spent on one ontology (reading docs, fixing a file) goes into `effort.csv`. This is the set-up cost the report needs.

### C5. Scoring by a program

- The model ends with `submit_answer`: a typed value (number, date, yes/no, text, list of IDs, table, or "cannot be answered").
- Numbers: match within 0.1% or half a cent. Dates: ISO form. Lists: compare as sets of **true entity IDs**, so two duplicate customer records count as one. Order matters only if the question asks for it.
- Main score: exactly right or not. Second score: F1 (partial credit) on lists.
- Graph addresses are turned back into plain IDs before scoring, so no arm loses on format.
- Include questions with no answer in the data. A made-up answer is counted apart from "I do not know".
- Each question lists its **supporting cells** (table, row, column). Code then checks whether those facts are still in the graph. This splits failures into "lost while mapping" and "wrong query". Both count against the arm.
- No model acts as judge.
- Tests before use: known right and wrong answers per type, plus one deliberately broken arm that must score near zero.
- Two people or two independent methods must agree on each gold answer. Experts found errors in 52.8% of BIRD Mini-Dev and 62.8% of Spider 2.0-Snow, two well-known SQL benchmarks: https://arxiv.org/abs/2601.08778

### C6. Repeatable runs

- `requirements.lock` with exact versions; Jena and ROBOT with fingerprints.
- Exact model ID, never an alias. Date on every run.
- Seeds fixed for data mess, question sampling and bootstrap. The model has no seed: use 3 or more repeats of **mapping and answering together**, because one lucky mapping would otherwise colour all its answers.
- Save every prompt, raw reply, tool call and result. Scores can then be recomputed without paying again.
- Random order of arms, so a model or service change during the night does not hit one arm only.
- Git tag before scored runs. Any later change gets a log line and a rerun of **all** arms.

### C7. Where a simple design would cheat, and the fix

**In favour of SQL**

| Bias | Fix |
|---|---|
| Models know SQL far better. On the same data, best model, schema given, no examples: SQL 47.05%, SPARQL 3.3%. With 5 examples: 57.5% and 30.5%. ([paper](https://arxiv.org/abs/2411.05521), Table 3; 2024 models) | Same number of worked examples for both, on an unrelated toy. Prefixes added automatically. Same retries, and the engine's error text shown. Report syntax errors per arm. Arm V-x. |
| Gold answers produced by SQL on the raw tables inherit its duplicates | Gold comes from the clean master before the mess is added, or from hand checks |
| Questions reuse column names | Write questions from business wording before anyone sees the schema; report word overlap with columns and with ontology labels |
| Oxigraph is slower than DuckDB, so it times out | First check that known-good queries finish in 10 s; else switch all graph arms to Jena or QLever. Report time-outs apart. |
| Long web addresses eat the token cap | Shorten to prefixes; same row and token cap |
| One clean table: nothing for a graph to do | Several sources with overlaps, conflicts and missing keys |

**In favour of the graph**

| Bias | Fix |
|---|---|
| Duplicates are fixed only on the way into the graph | Same cleaned data and entity_id for S1 |
| Graph gets readable names and definitions, SQL gets only cryptic column names. This is how the insurance test (16% to 54%) was set up: SQL prompt = table definitions, graph prompt = ontology. Its three authors are at data.world, which sells a knowledge graph product, and the test ran on that platform. ([paper](https://arxiv.org/abs/2311.07509), section 4.2) | S1 gets a data dictionary with the same token cap |
| The mapping is written after seeing the questions | Lock and fingerprint mappings first; questions stay sealed; separate sessions |
| Hours of preparation for the graph, none for SQL | Same build budget for S1 |
| Totals pre-computed in the graph | Either both may pre-compute, or neither |
| The home-made ontology is written by someone who knows the questions | Same model, same budget, tables only, at most 15 classes |

**Between ontologies**

| Bias | Fix |
|---|---|
| Size: 96 to 2,395 classes | Same search tool, same token cap; report subset size |
| Models may already know schema.org or FIBO by heart | That is a real advantage; keep it, but say so. Use data the model is unlikely to have seen. |
| FIBO on non-financial data looks bad | Score each ontology on data in its field **and** outside it; never average the two silently |

Same schema help for all query arms: `search_schema(words)`, `describe(name)`, `sample(name, 5)`, `run_query(text)`, `submit_answer(value)`. Descriptions list only what is **actually in** the tables or graph, with counts, not the whole ontology.

Time-outs: run every query, SQL or SPARQL, in a separate read-only process with 4 GB memory, and stop it at 60 s. Neither pyoxigraph nor DuckDB showed a built-in time limit setting here, so one shared stop method is also the fair one.

## D. Disk, memory and time for 100k, 1M and 5M triples

### Published figures used

- **Morph-KGC**, [KROWN results](https://zenodo.org/records/10973892) (CC BY 4.0, results.ods, "Tables Paper"), PostgreSQL source, 48 GB machine. 20 columns, so 20 triples per row:

| Rows (triples) | Time | Memory |
|---|---|---|
| 10K (200k) | 4.9 s | 2.1 GB |
| 100K (2M) | 7.7 s | 3.3 GB |
| 1M (20M) | 34.6 s | 12.9 GB |
| 10M (200M) | ran out of memory | - |

- **Stores**, [Freiburg thesis 2025](https://ad-publications.cs.uni-freiburg.de/theses/Master_Tanmay_Garg_2025.pdf) (Tables 2 and 3), 12-core machine, 128 GB, 50M to 55M triples. Same group as QLever, so its lead is not independent.

| Store | Load | Size on disk |
|---|---|---|
| QLever | 72 to 89 s | 1.5 to 1.6 GiB |
| Oxigraph 0.4.11 | 100 to 103 s | 9.9 to 11.0 GiB |
| Jena 5.5.0 | 398 to 411 s | 4.5 to 6.9 GiB |

  Oxigraph failed 57% of the SP2Bench queries and 10% of the Watdiv ones at this size (60 s limit). We use a newer version and 10 to 500 times less data, but this is why the known-good-query check exists.
- **SHACL**, [ERA benchmark](https://www.semantic-web-journal.net/system/files/swj3972.pdf) (Tables 8 to 10), 24 cores, 124 GB. The "1M" set has 1.24M triples and the "10M" set 11.3M. Core = 215 shapes; full = the same plus 60 with embedded queries:

| Engine | 1M: load + check | 1M memory | 10M: load + check | 10M memory |
|---|---|---|---|---|
| pySHACL, core shapes | 99 + 481 s | 3.3 GB | 954 + 2,445 s | 33.7 GB |
| pySHACL, full shapes | 100 + 133,153 s (**37 hours**) | 3.3 GB | timed out after 2 days | - |
| Jena, core shapes | 8.5 + 2.1 s | 1.7 GB | 68 + 21 s | 5.4 GB |
| Jena, full shapes | 8.4 + 15.6 s | 2.6 GB | 69 + 75 s | 6.3 GB |

### Estimates for this machine

Straight-line between the figures above. Times are for the published machines; ours has fewer, slower cores, so allow 3 to 5 times more.

| | 100k | 1M | 5M |
|---|---|---|---|
| Build graph, Morph-KGC | 5 s, 2 GB | 6 s, 2.6 GB | 12 s, 5 GB |
| Load into Oxigraph | under 1 s | 2 s | 10 s |
| Oxigraph on disk (0.17 to 0.24 KB per triple) | 20 MB | 0.2 GB | 0.9 to 1.2 GB |
| Oxigraph held in memory (0.4 KB per triple, from our FIBO load only) | 40 MB | 0.4 GB | 2 GB |
| Jena on disk | 10 to 15 MB | 0.1 to 0.15 GB | 0.45 to 0.75 GB |
| pySHACL, 215 core shapes | under 1 min | 8 min, about 3 GB | **about 15 GB: does not fit safely** |
| Jena SHACL, same shapes | seconds | 9 s, 1.5 GB | under 1 min, about 3 GB |

What follows:
- Example: 3 data sets x 5 graph arms x 3 repeats = 45 graphs. At 1M each: about 9 to 11 GB. At 5M: 40 to 53 GB of 60 GB free, too tight. Keep compressed text files and rebuild when needed.
- Run at most 3 question sessions at once: 4 GB each for queries plus the system would fill 15 GB.
- Keep shapes simple (required, type, allowed values). Adding the 60 shapes with embedded queries is what took pySHACL from 8 minutes to 37 hours.

## E. What a real company needs on top

Our test leaves all of this out, so the report must not present our cost as the full cost.

| Need | Why | In our test? |
|---|---|---|
| Access rights per row and field | A graph joins data that was kept apart; HR or price data can leak through one link. Oxigraph's own [guide](https://raw.githubusercontent.com/oxigraph/oxigraph/main/cli/README.md) puts a separate web server in front just for a password. | no |
| Personal data: legal basis, deletion, retention | A deletion must reach the source, the graph, the backups and the logs | no |
| Connectors to CRM, ERP, files, mail | Log-ins, rate limits, changed fields | no, files only |
| Fresh data | Nightly or live updates, late and deleted rows | no, one load |
| Review of uncertain duplicates | A wrong merge joins two customers; someone must decide | no |
| Monitoring | Failed loads, falling coverage, SHACL errors, answer checks, cost per day | partly, logs only |
| Ontology owner and change process | New releases break mappings: gist 14.0.0 (2025-10-31) deleted or renamed classes such as Obligation and Place; 14.1.0 (2026-04-17) marks more for removal ([notes](https://raw.githubusercontent.com/semanticarts/gist/v14.1.0/docs/ReleaseNotes.md)) | upgrade could be tested |
| Test set of business questions, kept current | Otherwise nobody notices wrong answers | yes, once |
| Backup, recovery, second environment | Normal operations | no |
| Security review of the model service | Data leaves the company with each call | no |
| Training and support | People must trust and use it | no |

Hosting list prices (vendors' own pages, read today; prices, not evidence of value; 730 hours a month):

| Service | List price | About per month |
|---|---|---|
| [Neo4j AuraDB Professional](https://neo4j.com/pricing/) | $0.09 per GB-hour, 1 GB minimum | from $66 |
| [Neo4j AuraDB Business Critical](https://neo4j.com/pricing/) (access roles, single sign-on) | $0.20 per GB-hour, 2 GB minimum | from $292 |
| [Amazon Neptune](https://aws.amazon.com/neptune/pricing/), db.r5.large example, US East | $0.348 per hour + $0.10 per GB-month + $0.20 per million requests | from $254 |

The dearer Neo4j plan is the one that clearly includes access roles and single sign-on, the part our test ignores. Staff time will likely cost more than hosting, but I found no neutral source for it here; use the hours logged in `effort.csv` and say they exclude everything in this section.

## Could not check

- **GitHub API and release downloads** are closed to this session. Versions and dates come from git tags, PyPI and Maven Central instead.
- **QLever and OOPS!/FOOPS!** were not started (no Docker daemon; the last two are not in the scored test). SPARQL Anything did not start.
- **Morph-KGC's own paper** gives time and memory only as charts; I used the KROWN spreadsheet instead. KROWN dates from 2024 and an older Morph-KGC.
- **No published Oxigraph memory figure** found. The 0.4 KB per triple rests on one FIBO load.
- **No published run time for any of these tools on 4 cores.** The "3 to 5 times slower" allowance is my judgement.
- ROBOT extraction on the real ontologies: not run, only the toy.
- The exact quarter of the FIBO "latest" file.
- Prices come from page readings of the vendors' sites; AWS gives db.r5.large as an example, not as its cheapest option.
- What sampling settings other model makers offer (seed, temperature). Check when the second model is chosen.
- Whether the limits in C4 are generous enough. Only the dev questions can show that, after approval.

Start-check scripts and the 48-package lock file are in the temporary folder `work/11-tooling/src/` (will be wiped).
