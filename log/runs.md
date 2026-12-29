# Runs

One line for each run, failed ones too, newest at the end. Only add, never edit. No AI model has been called by the test so far.

| No. | Date | What ran | Version and settings | Cost | Result | Where the output is |
|---|---|---|---|---|---|---|
| 0 | 2026-12-27 to 28 | Draft records built from public sources, by program, no AI | `work/scripts/v2_data/`, see "Make the draft records again" in `plan/design.md` | $0 | 2,717 records in the main set, 1,242 in the practice set; not cleaned | Private data set, `draft_records/` |
| 1 | 2026-12-28 | Curated data set, version 1, made from the drafts by program, no AI. Two AI readers looked for private names | `work/scripts/v2_data/curate_dataset.py` | $0 | 2,717 main and 190 update records, 353 e-mails; 38 records masked, 24 firm links marked doubtful; not frozen | Private storage, `dataset/` |
| 2 | 2026-12-29 UTC | CP1A scope and original metadata | Locked page at `8cf1f95`, cutoff Dec 28 UTC | $0 | 977 original rows. Both metadata files match their documented hash prefixes | Private `freeze/scope.json` and `raw/prior/` |
| 3 | 2026-12-29 UTC | CP1A search retrieval and edition discovery, first pass | All queries, all official tracks, no topical exclusions | $0 | arXiv returned ten feeds. B1 interrupted after five pages by the free quota. Publisher refusals and missing links recorded for follow-up | Private `logs/http.jsonl`, `freeze/volumes.jsonl` and `raw/` |
| 4 | 2026-12-29 UTC | CP1A publication and program lists | All 12 editions. Venue publications, publisher registries, DBLP, workshop sites | $0 | Crossref and DBLP differ. Preserved each source. Registration walls, publisher refusals and unavailable volumes remain in the log | Private `freeze/volumes.jsonl`, `logs/http.jsonl` and `analysis/` |
| 5 | 2026-12-29 UTC | CP1A prior records and versions | Title crosswalk checked against archived metadata and versioned feeds | $0 | All 977 prior rows linked. The identity of a version remains open where sources disagree. Past screening judgments not used | Private `analysis/original-977.json` and query logs |
| 6 | 2026-12-29 UTC | CP1A missing metadata recovery | Public abstract pages, first pages, author archives and independent index checks | $0 | Recovered text for all ACL and official PVLDB and VLDB workshop records. Initial PDF size failure corrected. Other publisher gaps and rate limits remain | Private `raw/`, `cache/` and `logs/` |
