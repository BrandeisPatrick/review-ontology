# Data and results: what exists and where

Checked on December 28, 2026. Checksums are the first 16 characters of SHA-256. "Private storage" is the Hugging Face data set `BrandeisPatrick/review-ontology-private`, which only the owner can open. It also holds other private project files. Its own `MANIFEST.csv` lists every file with its full checksum.

## Start here: the curated data set

Private storage, folder `dataset/`, version 1, not frozen. Its `README.md` is the data card: columns, licences, weak spots, what is missing. Not public.

| What | File | Rows | Size | Checksum |
|---|---|---|---|---|
| Main records | `records.jsonl` | 2,717 | 2.8 MB | `19b4d4f740e469b4` |
| Extra records for the update test | `update_records.jsonl` | 190 | 0.1 MB | `b4dea36f184d002b` |
| Made-up e-mails | `emails/documents.jsonl` | 353 | 0.6 MB | `76ed91ddd4013c36` |
| Their questions and answers, from the maker | `emails/questions.jsonl` | 750, 494 usable | 0.2 MB | `e28ca4608ba5a716` |
| Sources, licences, allowed use | `sources.csv` | 9 | 0.0 MB | `6f700b053b6aa72c` |
| Firm links for each record, secret | `keys/record_keys.jsonl` | 2,907 | 0.6 MB | `93c91b8745cb280d` |
| Firms, secret | `keys/companies.jsonl` | 517 | 0.3 MB | `beb7511bd82fc06b` |
| Records that nearly repeat each other | `keys/near_copies.jsonl` | 41 groups | 0.0 MB | `494abc1c56ddfa2c` |
| What was left out, and why | `left_out.csv` | 7 | 0.0 MB | `17ce617dbaa8708f` |

**In short:** real public records about the suppliers of one English council, with contact details, private names and home addresses masked, and the natural mess left in. Eight public sources, mostly under the Open Government Licence, plus made-up e-mails under Apache 2.0.

**Weak spots:** no person has checked the private names; 298 records name a supplier without a trusted company number; the licence version of the UK company records is open.

The folder `keys/` holds the answers to "which records belong to the same firm". Never show it to a system under test. Made by `work/scripts/v2_data/curate_dataset.py`.

## Behind it: drafts and input files

| What | Where | Public | Size | Checksum |
|---|---|---|---|---|
| Draft records `records.jsonl`: 13,321 texts, not cleaned. Needed only to make the curated set again | Private storage, `draft_records/` | No | 13.1 MB | `3de5a2b400651416` |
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

CP1A uses private local storage outside the versioned tree, in the project Git directory under `cp1a.CArVKB5z/private/`. This is temporary storage in the working environment. No private results have been uploaded. Only the literature inventory and cost forecast are in progress. No framework has been measured.

| What | Where |
|---|---|
| CP1A frozen scope | `freeze/scope.json` in private storage, 20,348 bytes, SHA-256 `bdfae3790a9bbd1315c6c645bb52c553da63d0b4ed797d12c4da0e0d201de975` |
| CP1A first estimate, incomplete | Private `reports/initial/manifest.json`, 2,612 bytes, SHA-256 `06554cd2a6bd5ec7d914c74367b23c33d3a38d6507e3a9bb7cc4e04c573d34d4`. Use for recovery only |
| CP1A second estimate, incomplete | Private `reports/reconciled/manifest.json`, 1,150 bytes, SHA-256 `fb536ec3a1ccc374ef165f379d463e6f93551e9652c1f2b33c992911f70ae9cd`. Use for recovery only |
| CP1A program recovery point | Private `reports/before-public-program-close/manifest.json`, 1,875 bytes, SHA-256 `dde9e713ec49bc62bdcb14343c3d443593f86f0d47d98d50654d1aa0bbaabaa5`. Preliminary. See private `CONTINUITY.md` |
| Costs, odds and the smallest gap we can prove | `work/numbers/*.txt`, made by the scripts next to them |
| Counts of the draft records | `build.out` and `measure.out` in `work/scripts/v2_data/` |

## Does not exist yet

The 60 practice and 200 hidden questions with their answers, graphs, answers and call logs. The records are not frozen yet.

## Only on the temporary machine, not saved on purpose

| What | Why not saved |
|---|---|
| Raw notice downloads with public contact names and e-mails | Not needed. The saved package holds them without those fields |
| First installs of the five frameworks | Can be installed again from the fixed versions |
| Downloads for the first question (ontologies, other data sets) and copies of papers | No longer used; all are public |
