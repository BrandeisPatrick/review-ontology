# Design: how the test is built

For the agent who builds it. **Nothing on this page has been built, except the scripts that make the records.** Why we do it this way stands in [PLAN.md](PLAN.md). How answers are scored stands in [scoring.md](scoring.md).

## The whole test in one picture

```mermaid
flowchart TD
  R["2,717 records<br/>one text each"] --> F["Five frameworks<br/>and our own"]
  R --> O["Opponents: keyword, combined,<br/>database, no records,<br/>right records handed over"]
  Q["200 hidden questions<br/>private"] --> F
  Q --> O
  G["One gateway:<br/>counts every AI call"] --- F
  G --- O
  F --> A["Answers and exported graphs"]
  O --> A
  K["Answer key<br/>private"] --> S["One scoring program"]
  A --> S
  S --> V["Verdicts, costs, hops,<br/>same answer"]
  V --> P["Report"]
```

## Steps

These are the chores behind the [checkpoints](../checkpoints/README.md). "For" names the checkpoint that needs them. A step is done only when its last column is true.

| Step | What | For | Goes in | Comes out | Done when |
|---|---|---|---|---|---|
| S1 (CP1A) | [Inventory and cost](../checkpoints/01-question-open.md#cp1a) | 1 | Existing titles, search record and proceedings | Dated source counts, duplicate and version links, gaps, unique count and revised forecast | CP1A coverage and cost requirements are met with $0 spent and no model calls |
| S1 (CP1B) | [Screen the literature](../checkpoints/01-question-open.md#cp1b) | 1 | Frozen CP1A inventory, approved price, two providers and call counter | Private decisions, full-text evidence, call log and safe summary | Apply the [decision rules](../checkpoints/01-question-open.md#pass-rule) after separate authorization. Only a pass allows checkpoint 2 to be considered |
| S2 | Check and freeze the records. The cleaning is done (curated version 1) | 2 | Curated records | `records.jsonl`, frozen, with a checksum | Leftover e-mail addresses and phone numbers gone; about 160 names checked for private persons, and a name that is one replaced by a neutral label, so that the number of records stays the same; sister firms (other companies of the same group, which no question uses) left out; about 190 extra records set aside for the update in S8, taken from suppliers outside the main set |
| S3 | Questions and key, written by a separate agent who neither tunes a system nor designs our own framework | 2 | Records, official company numbers; the made-up e-mails | 60 practice and 200 hidden questions with proofs; 60 of the hidden ones in two other wordings; 100 questions on the e-mails (all private) | A helper who has not seen the key answers all 200; at most 2% wrong; the owner checks 20, after checkpoint 3 has passed |
| S4 | Complete the scoring program and gateway checks. Metering must work before the first CP1B call | 2, 3 | `scoring.md` | Code and 30 hand-made cases | All 30 cases score as expected |
| S5 | One adapter for each system, ours included (idea in PLAN.md, section 4) | 3, 4 | Framework code, fixed versions | Same four commands for all (below) | The mini company of checkpoint 4 (200 made-up texts) is written; each runs on it, on 30 records and 10 questions; real cost and speed known |
| S6 | Practice round | 3, 5 | 1,242 records for all, then the full 2,717 for the opponents only; 60 questions; at most 10 tuning tries for each system | First picture, measured noise, forecast | At most $50 spent; stop rules checked; first two critics have read it |
| S7 | Freeze | 6 | All settings, our own framework | A tagged commit | Nothing changes after this |
| S8 | Main test | 6, 7 | 2,717 records, 200 hidden questions, 60 reworded | Answers, graphs, costs | 3 builds each, Wikontic probably 1; 3 tries for each build; one update with the 190 extra records |
| S9 | Cross-checks | 8 | DeepSeek; 353 made-up e-mails | "Confirmed" or "not confirmed" | Both are scored |
| S10 | AI agent extra (approved) | 9 | Finished graphs; 80 hidden questions with an answer, 30 without, 10 more without; 3 tries each | Two pages | Main test is done; at most $16 spent |
| S11 | Report | 10 | All results | Text for business readers | Two critics back it, then the owner says yes |

PLAN.md, section 6, groups these steps into three **stages** with a budget each: practice (S1 to S6), main test (S7 and S8), cross-checks (S9). Before S8, the forecast with a reserve of 15% must fit under $250. The cuts, if it does not, stand in PLAN.md, section 6.

## One adapter for each system

Every framework and every opponent gets a small wrapper with the same four commands, so that the test treats all alike.

| Command | Does |
|---|---|
| `build(records, out)` | Makes the graph or index |
| `add(records, out)` | Adds new records (for the update cost) |
| `ask(question, out)` | One pass, one answer. Returns the answer and the material that the AI was given |
| `export(out)` | Writes the graph as things and links, each with the records it came from. Not for opponents |

## Files

The [current hold and privacy rules](../HANDOFF.md#access-and-data) apply to every stage, including CP1A and CP1B. Historical approval labels grant no permission to run. Keep raw evidence private after testing too. Timing in this table grants no permission to release files.

| File | One line holds | Where |
|---|---|---|
| `records.jsonl`, `update_records.jsonl` | `id`, `source`, `set`, `period`, `text`, `tokens`, `cleaned`. A system gets only `id` and `text` | Private storage, `dataset/` |
| `record_keys.jsonl`, `companies.jsonl` | Official company numbers, and the names and records of each firm. **Never shown to any system** | Private storage, `dataset/keys/` |
| `questions.jsonl` | `id`, `kind`, `text`, `start` (the thing meant), `needed_records`, `needed_values`, `answer`, `accepted`, `proof` | Private only |
| `answers.jsonl` | `system`, `build` (A, B, C), `try` (1, 2, 3), `question`, `answer`, `evidence` | Private, including after the test |
| `graph_things.jsonl`, `graph_links.jsonl` | Name, type, `records` | Private |
| `calls.jsonl` | `system`, `step`, `model`, tokens in and out, seconds, failed or not | Private |

## Fixed versions

| System | Version | Licence |
|---|---|---|
| GraphRAG | 3.3.0, installed as the package `graphrag` | MIT |
| HippoRAG 2 | github.com/OSU-NLP-Group/HippoRAG at `d5c8329` | MIT |
| LinearRAG | github.com/DEEP-PolyU/LinearRAG at `bcc94e6` | GPL-3.0 |
| Wikontic | github.com/screemix/Wikontic at `6c72b69` | MIT |
| Lightfoot | github.com/udayallu-ml/Lightfoot-GraphRAG at `fbba969` | MIT |
| First reserve: LightRAG | Package version to be fixed at S5 | MIT |
| Second reserve (first for Wikontic): RAGU | github.com/RaguTeam/RAGU at `abd3f29` | MIT |
| Model for meaning search, and the one that sorts the best hits again | **Not chosen yet.** Choose both in S4: open licence, runs without a graphics card, works with all systems that let you choose. Write it here | |

Main AI model: Claude Haiku 5.5. Second maker: DeepSeek. Machine: 4 processor cores, 15 GB of memory, no graphics card.

## Make the records again

**Curated data set from the drafts:** `python work/scripts/v2_data/curate_dataset.py <private storage> <folder with the CorporateBench files>`. It needs only tiktoken, calls no AI, takes a few seconds and gives the same files each time.

### Make the draft records again

Scripts are in `work/scripts/v2_data/`; what each source is and its licence stands in `paper/16-data.md`. Order: `pull_cf_details.py` and `pull_fts_trafford.py` (notices), `build_corpus.py`, which also writes the list of company numbers, then `pull_company_records.py` and `pull_gleif_parents.py`, which need that list, then `measure_corpus.py` and `count_supply.py`. The first lines of each script say how to run it. `measure_corpus.py` makes three sizes: S (1,242, the practice set), M (3,358) and L (11,745). The main set of 2,717 is size M without the part `slavery_sister`, the sister firms. The finished draft is saved too, so there is no need to download everything again (see [work/DATA.md](../work/DATA.md)).

**The short way**, tested on December 28 in about one minute with Python 3.13, pandas 3.1.2, pyarrow 27.0.0, rapidfuzz 4.0.1 and tiktoken 0.14.0. Unpack `draft_inputs.tar.gz` from the private storage into an empty folder `in/`, then:

```
python -I work/scripts/v2_data/build_corpus.py in/dl in/data in/names
python -I work/scripts/v2_data/measure_corpus.py in/dl in/data work/scripts/v2_data
```

The records are then in `in/data/corpus/`. **From the sources again:** `build_corpus.py` also needs these files. `make_uk_names.py` runs before it.

| File | Where it comes from |
|---|---|
| `search.json`, the input of `pull_cf_details.py` | Answer of Contracts Finder to a search for "Trafford": send `{"searchCriteria":{"keyword":"Trafford"},"size":1000}` as JSON to https://www.contractsfinder.service.gov.uk/api/rest/2/search_notices/json |
| `tr/cr/*.csv` | Trafford contracts register, 8 quarters: https://www.trafford.gov.uk/council-data-and-democracy/transparency-and-accountability/contracts-register |
| `tr/x/*.csv` | Trafford supplier payments, 3 years: https://www.data.gov.uk/dataset/expenditure-exceeding-500-gbp-supplier-spend |
| `pp/pp.csv` | Payment reports, first 105 MB: https://check-payment-practices.service.gov.uk/export/csv/ |
| `msr/m2025.csv` | Slavery register 2025: https://modern-slavery-statement-registry.service.gov.uk/download |
| `gpg/gpg25.csv` | Gender pay gap 2025/26, for company names only: https://gender-pay-gap.service.gov.uk/viewing/download |
| `ch_part1_names.csv` | Number and name of each firm (columns `no`, `nm`) in part 1 of 7 of the company register: https://download.companieshouse.gov.uk/en_output.html |
| `uk_names.parquet` | Made by `make_uk_names.py` from the files above and award notices, which `harvest_notices.py` collects |
