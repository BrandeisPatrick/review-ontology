# 2 · S2 inspection of the existing records

**December 30, 2026 UTC.** This is the read-only part of the approved [Phase 1 implementation](../plan/DESIGN.md#steps) under [checkpoint 2](02-questions-and-scoring.md), with the existing sample and human review requirements. The rest of #2 stays pending. This inspection adds no performance criterion.

## Question

Does the existing private inventory match its recorded version and what must be resolved before freezing the records?

## Prediction

The curated files should match their checksums and counts. The remaining human judgement about names cannot be replaced by automated filtering.

## Inspection

- Cost $0. Read the project dataset at one fixed revision. Retrieve only the card, manifest, permitted curated inputs, provenance and masking file needed to validate the existing dataset. Use read-only access. Exclude raw drafts, mail samples, test questions and answers. Keep raw material and any name checklist private to this project. Never expose company links, answers, private strings, personal information or access credentials to a system under test. No new questions, no model service, no upload.
- Verify the checksums and byte counts in the full manifest for each inspected input, and the released checksum prefixes listed in [the inventory](../work/DATA.md#start-here-the-curated-data-set). Check the main, practice subset, update set, identifiers, allowed sources, company links, exclusivity of update suppliers and near-copy references. Report missing or uncertain identity links separately from trusted ones. Check alias collisions between sets and report possible overlaps separately from verified identifier overlaps. Inspect the masking inputs privately and scan for remaining contact or identifier patterns. Log unresolved cases rather than assuming all pattern hits are violations.
- A separate checker reports only aggregate outcomes. Record what was inspected and what was not. Retain the source version. A transport or parsing problem may be corrected without changing the version. Report mismatches, failure and access gaps. Stop affected use on a material data problem or privacy uncertainty.

## Decision rule

The documented [S2 freeze prerequisites](../plan/DESIGN.md#steps) still apply. An inventory match cannot establish a human privacy review or supplier truth. Resolve discrepancies and complete human review of potential personal names and required masking before freezing. The owner checks the 20 private examples before question writing. Keep the records unfrozen until the prior conditions are verified. The separate [trial conflict](../plan/PENDING.md#p2-no-record-trials) and all paid checks remain outside this inspection.

<!-- LOCK LINE: fixed scope of the read-only S2 inspection. -->

## Result

**December 30 UTC · $0 · inspection only.** The [aggregate counts](../work/inspection/summary.json) were reproduced in the lead's separate read. The [inspection code](../work/scripts/inspection/records.py) checks only the card, masked main and update files, supplier and record mappings, near-copy index, source list, exclusion list and existing masking inputs at one private revision. All nine matched their full byte counts and digests. The seven tabular files also matched the published prefixes and counts. Raw drafts, mail and answer files were excluded. The checksum establishes file identity only.

- **Structure.** Eight business sources. 1,242 practice records sit within 2,717 main records. The 190 update records are additional. All 2,907 records map to one key row apiece. The 454 main and 63 update firms with linked identifiers have no common number. Exact text, normalized extracted names and linked aliases showed no cross-set matches under the stated normalization. The name check strips common company suffixes. For labels of four or more characters, both directions of the separate comparison of extracted names with the other set’s aliases also gave zero matches. Shorter labels numbered 15 on main and zero on update. Empty strings are excluded. Extraction can miss names, including extra winners in an award. This cannot establish real-world independence for unidentified suppliers.
- **Uncertainty.** Of the main records, 298 have a named supplier but no trusted link, 320 lack a named supplier and 25 have incomplete links for multiple winners. There are 24 with uncertain matches and 28 with at least one name-derived link. Categories may overlap. There were no such flags on update records. The profile covers stored links, without independently validating legal identities. Check individual proof eligibility privately.
- **Duplicates.** The stored 41 near-copy groups cover 96 records. One payment-report pair spans practice and the main-only subset. That may let a withheld fact survive in a second text. Check equivalence before using either member and verify all practice answers at both record sizes. Never let duplicate evidence leak between question splits.
- **Privacy.** No hits from the email, labelled company-number or known masking pattern scans. A broad phone scan matched 145 strings in 143 records. Of these, 141 exactly match the tender identifiers in their source URLs and draft IDs. One is embedded in a Contracts Finder reference. Three strings occur in one payment record and need private inspection. This does not establish that they are phone numbers. Inspect the reference as well. The screen for unlinked suppliers found 209 distinct spellings across 298 records. This candidate list is broader than the planning estimate of roughly 160. Include partially linked awards and variant spellings in the manual check. These counts are flags, without any assertion that these names are people.
- **Limits.** No question writing, use of hidden answers, data edits, upload, API inference or freeze. The [reuse check](../paper/licences-data.md#companies-house-follow-up-on-december-30-2026) leaves a version and third-party rights issue before sharing. The owner requested realistic conversations and indicated no exclusions from the 20 examples. The one-pass test remains fixed. The [conversation pilot](../plan/conversations.md) is a proposal only.

**Reproduction.** Run `python3 -I -B work/scripts/inspection/test_records.py` on artificial cases. With project authorization and private access, `python3 -I -B work/scripts/inspection/records.py --inspect` returns aggregates only. The first inspection and the lead check agreed on their common measures. Eleven artificial tests passed, including separate short-label and cross-alias checks. The expanded inspection reproduced all earlier counts. No model costs or data writes. Keep the human checks outstanding and the records unfrozen.

**December 31 UTC · candidate list coverage.** Including all extracted winners on 25 partially linked awards adds 112 distinct spellings. The combined list has 321 unique spellings, including all extracted names with a doubtful link. Some entries are clearly companies and some may refer to the same firm. This is an inspection list, not a count of people. Keep names and decisions private. No human privacy result yet.
