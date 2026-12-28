# Data and results: what exists and where

Checked on December 28, 2026. Checksums are the first 16 characters of SHA-256. "Private storage" is the Hugging Face data set `BrandeisPatrick/review-ontology-private`, which only the owner can open. It also holds other private project files. Its own `MANIFEST.csv` lists every file with its full checksum.

## Our data

| What | Where | Public | Size | Checksum |
|---|---|---|---|---|
| Draft records `records.jsonl`: 13,321 texts, not cleaned. The main set of 2,717 is a part of them | Private storage, `draft_records/` | No | 13.1 MB | `3de5a2b400651416` |
| Which records belong to which size, `size_ids.json` | Same | No | 0.3 MB | `c41c617207cc33e5` |
| Company records `ch_records.json` | Same | No | 0.7 MB | `5cda4d28a2c9567e` |
| Links between firms and records, `links.json` and `linked_numbers.json` | Same | No | 0.2 MB | `622c017557e7235b`, `69ba8ce67e880f39` |
| All input files for the draft records, `draft_inputs.tar.gz`. Officers' names and contact details were taken out | Private storage, `draft_inputs/` | No | 44.6 MB | `443c7a165a621674` |
| Raw search answers from arXiv and OpenAlex, `seen.json` and `oa.json` | Private storage, `raw_search/` | No | 2.6 MB | `766184575840a9f3`, `e4d41d8df23d4f25` |
| 977 titles found by the search | `work/search/frameworks/all_titles.csv` | Yes | 0.2 MB | `3a4cea6f29f0e392` |

**Rebuild tested:** on December 28 the draft records were built again from `draft_inputs.tar.gz` alone, in about one minute. `records.jsonl` came out identical. The commands stand in [plan/DESIGN.md](../plan/DESIGN.md).

## Data from others

| What | Where | Licence | Size | Checksum |
|---|---|---|---|---|
| CorporateBench, the smallest made-up firm (Zenith, 353 documents), for checkpoint 8: `zenith.kb` | https://huggingface.co/datasets/epiq-ai-labs/corporatebench | Apache 2.0 | 0.6 MB | `420763ea2c34c4b5` |
| Its questions: `zenith_integrated_qa.json`, `zenith_kb_qa.json`, `zenith_topic_qa.json` | Same | Apache 2.0 | 0.4 MB | `b0fb16b3ef1fb018`, `896d415484ebcc5f`, `26452df4fe236695` |
| The frameworks' code, at fixed versions | Table "Fixed versions" in [plan/DESIGN.md](../plan/DESIGN.md) | See there | | |

The sources and licences behind our own records stand in [paper/16-data.md](../paper/16-data.md) and [paper/licences-data.md](../paper/licences-data.md).

## Results

No test has run, so there are no results. These files hold calculations and counts, no measurements of a framework.

| What | Where |
|---|---|
| Costs, odds and the smallest gap we can prove | `work/numbers/*.txt`, made by the scripts next to them |
| Counts of the draft records | `build.out` and `measure.out` in `work/scripts/v2_data/` |

## Does not exist yet

The cleaned records, the 60 practice and 200 hidden questions with their answers, graphs, answers and call logs.

## Only on the temporary machine, not saved on purpose

| What | Why not saved |
|---|---|
| Raw notice downloads with public contact names and e-mails | Not needed. The saved package holds them without those fields |
| First installs of the five frameworks | Can be installed again from the fixed versions |
| Downloads for the first question (ontologies, other data sets) and copies of papers | No longer used; all are public |
