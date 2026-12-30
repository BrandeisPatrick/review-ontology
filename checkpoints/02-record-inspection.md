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

Pending.
