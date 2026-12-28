# Runs

One line for each run, failed ones too, newest at the end. Only add, never edit. No AI model has been called by the test so far.

| No. | Date | What ran | Version and settings | Cost | Result | Where the output is |
|---|---|---|---|---|---|---|
| 0 | 2026-12-27 to 28 | Draft records built from public sources, by program, no AI | `work/scripts/v2_data/`, see "Make the draft records again" in `plan/design.md` | $0 | 2,717 records in the main set, 1,242 in the practice set; not cleaned | Private data set, `draft_records/` |
| 1 | 2026-12-28 | Curated data set, version 1, made from the drafts by program, no AI. Two AI readers looked for private names | `work/scripts/v2_data/curate_dataset.py` | $0 | 2,717 main and 190 update records, 353 e-mails; 38 records masked, 24 firm links marked doubtful; not frozen | Private storage, `dataset/` |
