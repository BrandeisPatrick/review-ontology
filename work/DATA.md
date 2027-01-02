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

The CP1A run directory is inside this project's Git directory at `cp1a.CArVKB5z/`. All private CP1A paths here are relative to its `private/` directory, outside the versioned tree. Storage is local and temporary. No private results were uploaded. Preserve this directory. A clone alone cannot reproduce the receipts. No framework has been measured.

The December 30 snapshot is closed for audit. CP1A paused. The [report](search/cp1a/README.md) and [cost worksheet](numbers/cp1a.py) use aggregate counts only. The private file ledger lists every stored path, size and SHA-256, including the source evidence, request log, exclusion reasons, input manifests, programs, version links and run scripts. Hashes cover stored bytes including compression. Decoded responses were separately verified against `logs/http.jsonl`. Use `python3 -B private/code/seal.py verify` from the run directory. Rebuild only on a separate copy with the same evidence, using `bash private/code/compile.sh NEW_LABEL final` with a fresh label and the matching draft export in `source/`.

**Rights and tools.** Public bibliographic sources and the owner's earlier search metadata were used only for this inventory. OpenAlex, DBLP and DataCite provide open metadata under CC0. Crossref bibliographic facts are open. Abstracts, workshop programs, author manuscripts, conference materials and publisher content have separate rights. Access through arXiv or a catalog grants no general right to redistribute full text. Keep the receipts private and check item permissions before any further use. Local tools included CPython 3.12.14 under the PSF licence, lxml 6.1.1 under BSD-3-Clause, Poppler pdftotext 25.03.0 under GPL-2.0-or-later and Git 2.56.1 under GPL-2.0.

| What | Where |
|---|---|
| CP1A sealed file ledger, 11,107 files | Private `reports/final/ledger.jsonl.gz`, 532,834 bytes, SHA-256 `2e287f62754d7997b8bf7c60f5a1648f51847b93b0aaf14dfbcefc4f61cbc812` |
| CP1A receipt audit | Private `reports/final/summary.json`, 1,229 bytes, SHA-256 `a8b923c55525c371c2f5a1a7c9ce5beb1765e0ddf6c6b430f476af2ab68547f9` |
| CP1A inventory counts | Private `analysis/inventory-counts.json`, 10,517 bytes, SHA-256 `5403fa6b5b5c3351517b0aeb60052f1018ed43a6a3b7a8fb07420fe97a314f24` |
| CP1A edition and workshop coverage | Private `analysis/edition-coverage.json`, 14,842 bytes, SHA-256 `776ea1b824537ad5ed710a0105c1e8a13792f34cf5da9998eb5708cdcc69a393` |
| CP1A source mapping | Private `analysis/source-map.jsonl.gz`, 848,066 bytes, SHA-256 `d4b2274b0590510a72152574b9a9013e1c02f8c839394b1625bea027679d92c0` |
| CP1A screening units awaiting review | Private `analysis/screening-units.jsonl.gz`, 28,328,430 bytes, SHA-256 `c53e4cda45007493ee36173bcae5362824095a813b7c847e2fd005be14aa08e3` |
| CP1A duplicate groups | Private `analysis/exact-duplicates.jsonl.gz`, 36,600 bytes, SHA-256 `8a74802bffe5fff3b0b8163a06f4db25486d155d3d596465ed57878cb4b5088a` |
| CP1A exclusions | Private `analysis/exclusions.jsonl.gz`, 154,879 bytes, SHA-256 `f11b1205c7c6e50f76d17ec0fe6c42fc34d3b1180f9e67eb0f759387da189df7` |
| CP1A outstanding checks | Private `analysis/unresolved.jsonl.gz`, 587,451 bytes, SHA-256 `508ee2fd23a50145888e8f5e7d1fcfd283adfd674cd4cc04f736a334da2bac1d` |
| CP1A independent count and cost audit | Private `analysis/accounting-checks.json`, 1,379 bytes, SHA-256 `b6291d28fe6b42ddf9e3e220d3292488b7e4001f446580f3539041ff89e45e0a` |
| CP1A unrounded projections | Private `analysis/price.json`, 28,933 bytes, SHA-256 `51665ae1616d6c50e0f491893a2ca07be78d7defb2f39375c8e69d61b0b248af` |
| CP1A aggregate report | Draft `work/search/cp1a/README.md`, 15,379 bytes, SHA-256 `5d77b93272d634ef84e9230381dea9e9edde83d95f0b6063ebaf66ac82515c92` |
| CP1A offline worksheet | Draft `work/numbers/cp1a.py`, 5,488 bytes, SHA-256 `e9d4caf02c14b5ecf2a1e7bd72c77a35873fc41a5f451ee2e9110b3fa4c4402b` |
| CP1A frozen scope | `freeze/scope.json` in private storage, 20,348 bytes, SHA-256 `bdfae3790a9bbd1315c6c645bb52c553da63d0b4ed797d12c4da0e0d201de975` |
| CP1A first estimate, incomplete | Private `reports/initial/manifest.json`, 2,612 bytes, SHA-256 `06554cd2a6bd5ec7d914c74367b23c33d3a38d6507e3a9bb7cc4e04c573d34d4`. Use for recovery only |
| CP1A second estimate, incomplete | Private `reports/reconciled/manifest.json`, 1,150 bytes, SHA-256 `fb536ec3a1ccc374ef165f379d463e6f93551e9652c1f2b33c992911f70ae9cd`. Use for recovery only |
| CP1A program recovery point | Private `reports/before-public-program-close/manifest.json`, 1,875 bytes, SHA-256 `dde9e713ec49bc62bdcb14343c3d443593f86f0d47d98d50654d1aa0bbaabaa5`. Preliminary. See private `CONTINUITY.md` |
| Costs, odds and the smallest gap we can prove | `work/numbers/*.txt`, made by the scripts next to them |
| Counts of the draft records | `build.out` and `measure.out` in `work/scripts/v2_data/` |

### Targeted checkpoint 1, version 2

Use the [seven-source manifest](search/targeted/sources.json), [price and control record](search/targeted/README.md) and [run identity reference](search/targeted/dispatch.json). Official URLs, fingerprints, licences and commit IDs identify public evidence. Public web pages, PDF snapshots, private receipts, launch identity and the append-only usage log stay outside the versioned tree in the project Git directory under `targeted-20261230/`. No private receipts were uploaded. This local location is temporary and absent from a fresh clone. A missing ledger is a reason to halt, never a reason to send a duplicate.

The [public comparison](search/targeted/evidence.md) at the first 1B pause is 13,667 bytes, SHA-256 `0b39b6768b148fe98617301843fc493d2afe9479803ab8329c77b1e223444c73`. The [31-path audit record](search/targeted/code.json) is 4,713 bytes, SHA-256 `5fd2bf791a2beeab5bd3a0fee9c1d98f0d0467fb5d75d6d732454bb2a55e895f`. Resolve against the same commit as this entry.

The initial private dispatch ledger was 5,524 bytes with 19 events, SHA-256 `21fa53b26a806f9c916caf6c48c017bbc4f32afd97f1a4d01d8f1f60062eb1e7`. Each of the nine private receipts is registered by checksum in that ledger. The [read-only receipt check](scripts/targeted/audit_first.py) verifies the paused state. Neither the digest nor a successful offline check authorizes a repeat.

The closed 1B ledger has 31 events and 9,298 bytes, SHA-256 `c1a94783b92a5568c8b96f0886fda4ad740fc85e20c6807c1fa1069b2444b1cd`. Its initial 19 events are unchanged. [Final totals](search/targeted/continuation.json) and [receipt accounting](search/targeted/README.md#closed-receipts) omit provider identifiers and private content. Use the [continuation verifier](scripts/targeted/continue_screen.py) offline. Do not rerun.

The final [seven-paper reconciliation](search/targeted/evidence.md) is 15,942 bytes, SHA-256 `57a1d6c3069b1b192b0a796a98491724f228834f3dba0c92871bb8aa454e407a` at the #1B pass. The [closed audit](scripts/targeted/verify_closed.py) verifies both the private ledger and the public totals offline.

### S2 inspection

The [aggregate file](inspection/summary.json) contains 1,316 bytes, SHA-256 `00948d11e024535b86c1600478ebe27ed2617efcc73fd114bc57a0974bf6d30e`. The [read-only script](scripts/inspection/records.py) fixes the private source revision, digest of the manifest and permitted paths. No private checklist, source records, supplier mapping or answers are in Git. See the [historical result](../checkpoints/02-record-inspection.md#result) for limits. The [later local S2 freeze](../checkpoints/02-local-privacy.md#decision) applies to the corrected derivative only.

### Private owner checklist

Recreate the [restricted local file](../checkpoints/02-record-inspection.md#owner-checklist) only with project authorization. Initial file size 125,342 bytes. The file identifies the ordered rows with a private SHA-256 prefix and the source revision. The preparer checks the entire local file byte for byte. Keep the generated HTML, digest, replies and correspondence with the entries private. No owner decisions have been entered by the program. The [template](scripts/inspection/review-template.html) contains no source data.

### Business illustration

The [fictional walkthrough](illustrations/buyer-conversation.html) is 13,487 bytes, SHA-256 `a159e7f2ae6d6bb2356fb181b4c26424f7323b0cfc13eb7eb68395c32fe5dabe`. It is self-contained original explanatory material. Keep it out of study inputs and every evaluation.

### Interim engineering manuscript

[Source, PDF, readable edition, aggregate figure values and instructions](https://github.com/BrandeisPatrick/manuscripts/tree/9e437901de28862b27fc78b7a1883e594d689a7f/review-ontology) at `9e437901de28862b27fc78b7a1883e594d689a7f` in the manuscripts repository. Parent `c2cbc6a44df6d6c39601561155dae0317a056c12`. The aggregate inputs come from this research repository at `cf730b9aa740f1d9536eb4791d28d98c352c22a6`. The public PDF is 130,057 bytes, SHA-256 `1f52020d5bfd5bd3c47cda33c4348f4277952241b037324f926aa304f2d3d49c`. Run `make` in that project folder. All six outputs matched a clean rebuild byte for byte. The two-page PDF, sources, 16 project files in total and the appended reading index were verified remotely. No private inputs are needed to redraw the chart. The underlying supplier calculation requires authorized records. This working draft describes engineering only.

## Does not exist yet

The 60 practice and 200 hidden questions with their answers, graphs, answers and call logs. The original store is unchanged. The local S2 derivative is frozen for integrity only.

## Only on the temporary machine, not saved on purpose

| What | Why not saved |
|---|---|
| Raw notice downloads with public contact names and e-mails | Not needed. The saved package holds them without those fields |
| First installs of the five frameworks | Can be installed again from the fixed versions |
| Downloads for the first question (ontologies, other data sets) and copies of papers | No longer used; all are public |

## Private S2 workspace

The project Git administration directory contains `s2-20261231/source/`, a local owner-only mirror of the nine approved inspection inputs and the full manifest, with nested separators encoded as double hyphens. Recover exactly those paths from the authorized private project dataset at the [pinned revision](scripts/inspection/records.py). For each file the original pinned manifest gives exact bytes and SHA-256. No raw drafts or study questions are in this mirror. The local tools and public tokenizer vocabulary under the same administrative folder are replaceable. See [reproduction](../checkpoints/02-local-privacy.md#reproduce-locally). Keep this directory and all derived private work outside commits and the public report.

The local S2 review directory is `s2-20261231/candidate-<manifest digest>/` under the project Git administration directory. This is same-machine only. It is reproducible with the pinned inputs and exact script version in the [review procedure](../checkpoints/02-local-privacy.md#reproduce-locally). Its private manifest gives bytes and SHA-256 for both proposed JSONL files, observation and edit histories, the two scan traces, the mapping of resolved flags and the comparison report. Its own SHA-256 names the directory. The comparison contains the revised source counts and token totals. The original source table is unchanged. Never expose this directory to a study system or a public repository. Files are owner-only and checked without overwriting prior copies.

The owner-only local marker `s2-20261231/s2-local-v1.json` binds the digests and sizes of the two revised files to the private review manifest and locked goal and rule. The [seal verifier](scripts/inspection/seal_local.py) requires that exact manifest, complete files, protected permissions and the same verification scripts. No private copy, checksum marker or raw evidence is carried by a public clone. Keep the original store, review history and sealed derivative distinct. No private transfer or release is authorized by this marker.

## Checkpoint 2(d) local audit

The [protocol](../plan/scorer-check.md) and [format](scripts/scoring/audit-format.md) are public at f1fbc367c92257c0183d7f58fbbb06563eb48b58. The controller reserves the owner-only directory `scorer-20270101` within this project's Git administration directory. Keep the authored synthetic cases, unlabeled inputs, independent key, pin, key seal and detailed attempt ledger out of the checkout. The pin lists sizes and SHA-256 for the controlling code and documents. The schedule is fully determined by the recorded seeds. A complete local archive includes byte counts and SHA-256 for every input and attempt file. A public clone alone cannot reconstruct the independent answers. Do not create another inventory to replace missing evidence. Check the [handoff](../HANDOFF.md#next-step) for the actual attempt status.

The [pinned controller](scripts/scoring/checkpoint2d.py) uses revision 3d9313ade25073bbf258cd6ca542e9f75547bd29. The two keys are sealed and the synthetic case result and start marker exist locally. The private seal binds the exact case inventory and inputs. Preserve the score and its original receipts. Never generate another answer key as a recovery method.

Both original simulation conditions finished. The private index `archive.json` lists sizes and digests for 12 files. Its own size is 1,273 bytes and SHA-256 is `1ee720179d9e4892aa56857d62d9476645ee8f5c28f3ef024aa879b7c40a5651`. The tested scoring sheet is 6,969 bytes with SHA-256 `9b6cb13b1a8c6f4c8f12950267195d1fe30c67eac2a7c3a1ef21b6c31e3cd34e`. For local recovery compare the index and use only `python3 -I -B work/scripts/scoring/checkpoint2d.py verify 3d9313ade25073bbf258cd6ca542e9f75547bd29`. No draws are generated. This verifies the [reported results](../checkpoints/02-questions-and-scoring.md#result) from saved receipts. Stop and report any missing evidence or mismatch.

## S3 preparation

The prospective [visible evidence check](../plan/visible-evidence.md) binds the [sealed S2 copy](#private-s2-workspace), reference keys, locked rules, source code and environment. The one local attempt reserves `.git/visible-20270102/` with mode 0700. Keep only the start receipt, aggregate report or failure marker with mode 0600 there. No per-item assignment, record content or solver witness is retained. This directory is private to the original machine. Never recreate a missing attempt to fill an audit gap.

**Completed once at dfbe3b45bffbbc71255b97d2a4e7215a907cbbe3.** The original local receipt pair, aggregate report and all 34 file hashes matched. Do not rerun. These files are outside Git and the remote dataset.

| Local receipt under `.git/visible-20270102/` | Bytes | SHA-256 |
|---|---:|---|
| started.json | 3782 | 619607729115eb24bd0e2376017e5cc5ce4e8417641c736f167c5b11c46d8534 |
| aggregate.json | 1902 | f6b1300a08a05938e98a39023e562aed41535a3fdfcf2f512c766641f93ea1ea |

### Private proposal preparation

The [new local preparation](../plan/local-drafts.md) uses only the existing S2 marker, masked rows and restricted references. The role-specific code and invented tests for writing are kept under `.git/proof-drafting-v1/writer/` in the private project directory because a writing program can reveal the test language. No real studies, answers or receipts in this initial development step. [Public role interface](scripts/proposals/interface.md). A public clone cannot recover the private writing program.

**Local roles bound before the attempt.** Read [the versioned fingerprints](scripts/proposals/roles.json). The protected writer code is 40,461 bytes, the associated invented tests 16,001 bytes. Both have file mode 0600. Preserve the directory `.git/proof-drafting-v1/attempt/` on first use. Receipt files bind the S2 revision, row projection and reference hashes, proposed requests, returned decisions and aggregate record. The only approved recovery check is the read-only [index procedure](scripts/proposals/README.md). Never expose the evidence itself to a remote agent or service.

**Completed once on January 2, 2027 UTC at a4bf3c5adc8f95f6e7302bd815f180407c9acd9e.** Local-only history. No supplier allocation saved. The original four files and 40 pinned source and procedure files verified with the read-only index.

| Under `.git/proof-drafting-v1/attempt/` | Bytes | SHA-256 |
|---|---:|---|
| started.json | 4575 | a610861b53db1f10f2577cd86b6d8e5a1611a1ce592674951fcc82c4bbcc9d28 |
| drafts.json | 2047483 | 12427e2314ba94da414855811613ec1466e0b478bdabf9b2b5bc980c6d866e72 |
| validation.json | 467090 | ebcf7ba424b9356a29ed16d0143cbb6197f119fa9100535f1d934e3b3b3f610e |
| report.json | 1821 | 2891d7b7767564e5f35269371a830c5d59368be4065e0cd9a1675ac07689b009 |

### Supplementary local evidence

The [additive drafting check](../plan/additional-evidence.md) uses the verified prior attempt by reference. Preserve its 3,036 drafts and the four original receipts. The controller may derive only the required bindings and earlier contribution indices in memory. No new submission or new role receives old proposals or evaluation evidence. The [additional role fingerprints](scripts/supplement/versions.json) bind the private writer, invented tests and topic list stored under `.git/proof-supplement-v1/author/` and `.git/proof-supplement-v1/terms/`. Only the original machine holds these. The [controller](scripts/supplement/dispatch.py) exclusively reserves `.git/proof-supplement-v1/attempt/` before any real data access, with protected start, draft, verification and count files. No source rows, request wording or allocation in Git.

**Completed once at 89309e99c6b52f47ece7261ac02f50f836c18c38.** Read-only verification covered all four protected files and 45 public bindings. No allocation persisted. Local only.

| Under `.git/proof-supplement-v1/attempt/` | Bytes | SHA-256 |
|---|---:|---|
| started.json | 5324 | beca0b59d219bc4f991a5942dd2daf9bf8f6d8fcfe95650e1deb0f5b746d89be |
| drafts.json | 676242 | d80383b0f5b3b49d04dcc84d8d51e92dae8358bf6e2386284a88d842b0f54ec0 |
| validation.json | 96049 | a59786c7062e28eaae43f2a1e43bed849f41dc1c5c7f7994cc4d29c2028884ab |
| report.json | 2045 | 8998e3142eb5c45b5d9990ae7c0c9575e60709c65b459babc07791ba88c5a8c0 |

## Additional notice records

The [notice evidence procedure](../plan/notice-coverage.md) relies on both private preparation attempts above. Keep the original receipts and the same masks, projections, text checks and topic list. The [new software](scripts/notices/README.md) uses a private author and synthetic checks under `.git/proof-notices-v1/author/`, with [role fingerprints](scripts/notices/versions.json). The operator reserves `.git/proof-notices-v1/attempt/` exclusively. All local files and drafts are machine-specific. Neither an assignment nor an answer or request may leave that environment.

**Completed once at 760b8801d662edd7cd8892e79905c921e062a661.** Confirmed all four local files and 57 original public bindings. No allocation retained. Local evidence only.

| Under `.git/proof-notices-v1/attempt/` | Bytes | SHA-256 |
|---|---:|---|
| started.json | 6586 | 685606fdf778fe40720233bbc97e9043a52802646b785482fd007904c0118e1d |
| drafts.json | 46861 | aa89f885d45dd02fc4d690f6ca270d081fed9be061a14dc32e9084667878189d |
| validation.json | 7942 | d8cecfc15f29b7275e4852b8ae728500012be4f866cb3022016583118b68a7fa |
| report.json | 3748 | b75b4dfb215269c5aea791914ff8786cefdd24a6dfb19be976d4adb9d1b084df |

## Title-free options

[Local controller and dependencies](scripts/descriptions/README.md) with [private author and code bindings](scripts/descriptions/versions.json). Protected software under `.git/proof-descriptions-v1/author/`. The exclusive `.git/proof-descriptions-v1/attempt/` contains the local-only record for the [balance check](../plan/descriptions.md). Verify the three earlier indices without rerunning any role. Preserve failures. No system input, allocation or transfer.

**Completed once at 8f321c276eb1e0566264f582b859b9e2601700a4.** Confirmed all four local files and 67 original public bindings. No allocation retained. Local evidence only.

| Under `.git/proof-descriptions-v1/attempt/` | Bytes | SHA-256 |
|---|---:|---|
| started.json | 7772 | 606b433cb4ab958ad4cd28a9a741845cb337b363c6da93b04243c406d42d2771 |
| drafts.json | 309068 | f0a7ead955a34f559b3165bde6fde636ba5611b33c163362199384e7c6df517a |
| validation.json | 1242883 | f9cfd06ec08116626b9b440fc775352a2352db4a85fbaae1727aa55bd1feba28 |
| report.json | 3248 | da0272d6fe8e458fad062fe58ba3c812e01d050aac992ef7df8cc6290c997858 |

## Supplier and payment check

The [source check](../plan/ledger-audit.md) uses [pinned readers](scripts/ledger_audit/versions.json) and a [local controller](scripts/ledger_audit/README.md). Protected one-use directory `.git/proof-ledger-v1/attempt/`. The four standard receipt names separate the start, the agreed independent field readings, controller-only comparisons and aggregate result. No new drafts in this step. The earlier wording and evidence remain unchanged. Only the original machine can verify the private record. Never use a second checkout to retry.

**Completed once at a7764c6dd2b21118324d64e5c1c633d2c57af311.** Confirmed all four local files and 78 original public bindings. No allocation retained. Local evidence only.

| Under `.git/proof-ledger-v1/attempt/` | Bytes | SHA-256 |
|---|---:|---|
| started.json | 8813 | 2b87197910e9c6aad55c6ddd8598d33733c1ffa3246a94e3ced16826fdf73e05 |
| drafts.json | 542988 | c91ba38ee27bc87abbd3c998160eac4ad8e81eac7aa8541d556515cf63fdeae7 |
| validation.json | 405016 | f847c17355fb966562864cf4d8f733c3c76ab0d96f6e6f9797da668e5a265c05 |
| report.json | 3113 | e6ff5e907b7df129dbf14830ce7bd7b3bbffe92e25945830c8cbe7368edc5580 |

## Service and period preparation

[Public procedure](../plan/service-scope.md) and [local instructions](scripts/service_scope/README.md). The [software and author bindings](scripts/service_scope/versions.json) cover the two public matchers, plus `topics.json` and `templates.json` in original-machine-only `.git/proof-service-v1/author/`. One protected `.git/proof-service-v1/attempt/` for the start, complete matching options and frozen choice of clue per source before answer binding, private scope and wording comparisons, and aggregate result. Do not repeat any preparation or turn a choice of clues into a choice of questions. Preserve all previous receipts.

**Completed once at 15fbdf4898bf8ac1a118ceb48b76e479f3f451e7.** Confirmed all four local files and 92 original public bindings. No allocation retained. Local evidence only.

| Under `.git/proof-service-v1/attempt/` | Bytes | SHA-256 |
|---|---:|---|
| started.json | 10618 | 0d4c344ba50d6d5b59090c9f448f8b2e3189ab9c0b7444ff54dd9b4fbea5d8c4 |
| drafts.json | 80651 | 9d1ce2a90447d996d14e65223416dd20ea3425032e17a0930793dd9b90e4a9bc |
| validation.json | 7787942 | 37e4686195f01e24852702517de2a2a3881456fa1aedeaaf870161a027fa6e61 |
| report.json | 4333 | 0ca238e8567c7a75693e3d68ea9fa7fbe6085a5798b8bb818e385b6e581f9104 |

## Register date preparation

[Scope and question](../plan/register-dates.md) · [local commands](scripts/register_dates/README.md). The [bindings](scripts/register_dates/versions.json) cover the two public readers, the private forms under `.git/proof-dates-v1/author/questions.json` (1,087 bytes, SHA-256 `29b8f1d92e91064a7e9ed847dafb57235469c688599d2f033262369c3ee0e459`) and the earlier unchanged template and topic files. Only the protected original machine holds these bindings and any real inputs and outputs. One `.git/proof-dates-v1/attempt/` for the start, observations, validation and totals. A reservation or incomplete receipt blocks any new attempt. Do not share, replay a previous role or use these unallocated drafts as trial data.

**Completed once at 37c9138de9e5b6f01f45f9caa6569559beb16b6a.** Confirmed all four local files and 107 original public bindings. No allocation retained. Local evidence only.

| Under `.git/proof-dates-v1/attempt/` | Bytes | SHA-256 |
|---|---:|---|
| started.json | 12422 | a90d6ba60605ec9a5991789c0caf23b451837a7099f68c91892087952c88893a |
| drafts.json | 56020 | 40f66c53db3b05359dae464e1ab3b5abc437a524332122edf27cd5b6ef0d1fe3 |
| validation.json | 76801 | 0aeba52b3074e44a0ef0bbf50633293bf441da902197b266f034f0f7368fb003 |
| report.json | 3173 | a5ceb6074ee2ce292c122e283a162fb917c7c47e6ee5a9def3212d6804b94733 |

## Independent reading preparation

[Review purpose](../plan/independent-reading.md) · [instructions](scripts/reading/README.md). The [review records](scripts/reading/reading.py) have public, artificial [test cases](scripts/reading/test_reading.py) only. No reader enrollment, personal details, held-out questions, real review receipts, new copy of the data or proposed assignment. No live input or decision file created. The [local recovery aid](scripts/reading/history_index.py) compares the seven preceding four-file tables, as ordered in the code. The combined expected digest of the index list in compact sorted-key JSON is `b8a59c31beca53c26e0c89833e3ef0c7f3145a908b97bb281bfdf2e14d5540d5`. This is a check on inventory metadata, not a backup. Existing protected histories are available only on the original machine. The broader S2, #2(d), visible-source and earlier screening receipts have separate verification procedures.

**Read-only recovery on January 2, 2027, 06:55 UTC.** Original machine only. Verified the 28 protected file entries in seven [indices](scripts/reading/history_index.py) against the public tables at d6de38f, including the original code bindings. Also verified the S2 checksum seal, the original 12-file #2(d) archive with the unchanged 1,273-byte index digest and the eight closed targeted-screening receipts. No repeat of any attempt, new file or evidence transfer. No complete backup of this protected history exists in the public project. A public clone cannot stand in for the local machine.
