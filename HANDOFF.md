# Handoff

**Research branch · December 30, 2026 UTC.** Resume on `draft/ontology-researcher-guide-20261228`. The base is `main` at `693c7c558c033b1352fe7d20324b63d73bcc7d4b`. Keep main and project untouched. Save safe changes and records together to the draft branch after substantive updates. Check privacy before pushing and verify the remote commit and handoff afterward. No PR, merge or public release.

## Where we are

**Phases 1 and 2 approved. The owner authorized [targeted checkpoint 1](checkpoints/01-targeted-review.md) and its start on December 30.** The previous [1A pause](checkpoints/01-question-open.md#result) stays in the record. Its 53,436 entries had incomplete coverage and a $59.99 projected practice cost before reserve. Neither the old 1A nor its unstarted 1B passed. The [current goal](plan/GOAL.md) replaces the broad novelty search with seven public papers and five code checks. The [original goal](plan/GOAL-v1.md) and plan remain intact.

**Budget.** $0.0005517 in API usage at list prices to date. Two accepted calls. $0.0494483 remains inside the $0.05 screening ceiling. The owner authorized $50 for #1–5, $200 for #6–8 and a separate $16 for #9. Within practice, at most $0.05 for all seven public abstracts together on Claude Haiku 5.5. No budget transfers, credit purchases, training or rentals. Practice is projected at up to $41.82 in the middle case if this review uses all five cents, or $48.09 including 15% reserve. This uses unrounded inputs from the [inventory worksheet](work/numbers/cp1a.py) and is an estimate, before measured pilot costs and any extra repairs.

An initial literature search, framework shortlist, curated data v1, scoring design and cost calculations exist. The [December 30 inventory](work/search/cp1a/README.md) is frozen for audit. Coverage remains incomplete. The business records are unfrozen. Earlier installations lacked some required libraries and did not establish that any system runs. See [what exists](work/DATA.md#results), [the experiment index](checkpoints/README.md) and [open issues](plan/PENDING.md).

## Research priorities

The owner confirmed this order for the benchmark and proposed method on December 29, 2026. See the [decision log](log/decisions.md).

1. **Primary.** Compare the five frameworks on accuracy, cost, evidence access and repeatability. Allow an inconclusive result.
2. **Primary.** Test whether [our own design](plan/PLAN.md#4-our-own-framework) can beat all five. The existing idea matches company names, reads structured fields with rules, uses AI selectively and combines search with graph links. The [locked goal](plan/GOAL.md) still limits the claim to a promising result pending outside validation.
3. **Supporting.** Measure when a graph earns its cost against search and SQL. Both controls remain in the comparison.
4. **Supporting.** Check whether an ontology improves performance. The [separate ontology study](plan/PENDING.md#separate-ontology-study) still needs a design and a funding decision after checkpoint 5.

**Standard RAG stays as a control.** The existing graph-free setup retrieves passages, then answers once. Keep both keyword retrieval and the combined keyword and semantic search with reranking, as specified in the [scoring sheet](plan/scoring.md#settings-the-same-for-all). Keep SQL as a separate control. A separate vector-only test would need a design decision.

**Model preference.** Haiku 5.5 is the starting model. The planned independent provider check with DeepSeek remains deferred. Once the framework is well established, the owner wants a comparison across Claude Haiku, Sonnet and Opus through the Anthropic API. Before adding those runs, clarify the readiness criterion, which frameworks and tasks to include, model versions, cost and how the comparison fits the locked evaluation. Preserve the hidden test and the current limits. No additional calls or spending are authorized.

The priority order and model preference guide planning. They do not change the locked texts, checkpoint tests, verdict rules or budget. Review any necessary amendments with the owner before changing the design.

Use the [Research skill](.claude/skills/research/SKILL.md#run-a-long-research-session) for long sessions. Save verified progress and resume from the next permitted step. Start with [low-cost checks](.claude/skills/research/SKILL.md#start-with-the-lowest-cost-valid-method). The hold below still applies.

## Next step

1. **v2 1A passed. 1B continuation authorized under the [limited exception](checkpoints/01-truncation.md).** The [run status](work/search/targeted/dispatch.json) and [results](checkpoints/01-targeted-review.md#result) record seven free counts, two accepted calls and one complete response. HippoRAG 2 hit the output cap. Its cost was reconciled against the receipt. No response is in transit. Only an explicitly confirmed cutoff may be retried once. Keep the original runner closed. Verify the continuation meter before dispatch. Keep all original receipts. The [offline audit](work/search/targeted/README.md#offline-receipt-audit) verifies the original dispatch while paused. It cannot send requests. The other five papers have no paid requests yet. The [independent reading](work/search/targeted/evidence.md) now covers seven full papers and five static audits. It does not replace the missing model screens. Two independent reviews and a separate drift check support retaining the pause. The owner approved that specific retry and the remaining papers. The [continuation controls](work/search/targeted/README.md#supervised-continuation) passed offline checks and the protocol received independent review. Verify the live ledger, armed ticket and current permissions. Each dispatch requires a separate private response check before proceeding. The $20 funding allowance for current Claude work is ample. The stricter five-cent screening limit remains in force. No change to phase budgets.
2. **Recovery.** Read [decisions](log/decisions.md), [inventory](work/DATA.md#results) and the [index](checkpoints/README.md). Verify authority in the original conversation. A clone contains public summaries and estimates, not the sealed local receipts. Stop on a missing ledger after dispatch or an unresolved delivery. Never repeat a complete response. Apply the [exception](checkpoints/01-truncation.md) only to a verified truncation.
3. **Automatic progression.** The owner authorized normal steps within the approved scope of phases 1 and 2. Keep every fixed threshold, page lock, dependency, independent review, separate drift check, human sample and answer audit, and mandatory stop. Return material changes, unresolved choices and budget risks to the owner. See [PENDING](plan/PENDING.md). Keep DeepSeek deferred. No framework or question work until the active #1 passes. Phase 3 (#10) and the extra ontology and frontier model experiments remain outside the current authorization.

Keep credentials, private decisions, checks, answers, raw evidence and reviewer notes outside Git. No external communication, publishing, account creation, acceptance of terms or irreversible changes.

## Access and data

- **Private storage.** [Inventory](work/DATA.md) identifies the private Hugging Face dataset. The migration verified authenticated dataset metadata. Only the previous bibliographic files are used in CP1A. The curated records, checksums in `MANIFEST.csv` and private masking inputs still need separate verification. Do not infer verification from the public inventory. With authorized access, compare these privately before relying on the data. Keep all private material outside this checkout.
- **Data checks for 2.** Human name review and the checksum freeze are pending. Resolve the UK company-record licence version before sharing any records. Keep systems blind to supplier links and keys. [Data preparation](plan/DESIGN.md#steps) and [licences](paper/licences-data.md) describe the checks.
- **Model access.** A December 30 read-only Anthropic model list returned HTTP 200 and included `claude-haiku-5-5`. This establishes availability only. The owner previously confirmed a $50 Anthropic workspace cap. Remaining credit, actual usage and effective limits are unverified. The targeted meter covers every send including errors. Its scope is seven abstracts. Reconcile this ledger before extending the counter to any benchmark calls.
- **Storage and release.** Run the authentic private `tools/privacy_check.py` from the project's private dataset against the checkout and its history with both private reference sets loaded. The checker was available on December 30. Keep the checker and examples outside version control. Only the safe draft branch may receive continuity commits. Preserve the original logs and protected text.

## Owner decisions

[Timing, cost and owner checks](checkpoints/README.md#what-we-need-from-the-owner) apply to every page. [Open decisions](plan/PENDING.md) distinguish the revised first page from the five other proposals. In particular, the extra stop rule needs a decision before page 5 can be locked. The ontology question is a supporting priority. Its separate experiment remains outside the ten checkpoints, with a decision on execution after 5.

## Traps

| Trap | What to do |
|---|---|
| Saved AI replies make every repeat look perfectly consistent | Clear or switch off each framework's reply cache before a repeat |
| Claude Haiku 5.5 refuses a randomness setting ("temperature"); LinearRAG's code sends 0 | The gateway, a program that all AI calls will pass through (not built yet), takes it out for all |
| Claude Haiku 5.5 costs five times more above 100,000 word pieces | Cap Wikontic at 90,000 per question |
| Lightfoot's code calls one AI service directly | Point it to the gateway |
| Wikontic's advised database needs Docker, which does not run here | Use its built-in memory mode |
| Wikontic may need over 8 hours for one build | Build in parts and join them; call it "modified Wikontic" |
| Trafford Council renamed its columns in some quarters | `build_corpus.py` matches names whatever their spelling. Check every quarter |
| A wide phone filter once wiped money amounts | Only UK phone numbers are removed. Test the filter after each change |
| "Trafford Council" links everything to everything | Things found in over 2% of all records do not count as a way through |
| Nobody knows yet if the five finish on these records, or what Wikontic costs | Checkpoint 4 finds out. Do not promise dates before |
| All odds rest on guessed noise | "Cannot tell" is a likely answer. Say so |
| Folder `keys/` of the curated data set holds the firm links that the systems must find themselves | Give a system only `id` and `text` |
| The curated records are cleaned by program and AI. No person has checked them for private names, and they are not frozen | Keep them private. Freeze them in checkpoint 2, after the owner's yes |
| The licence version of the UK company records is still open | Settle it before any record is shared |
| About half of the suppliers in the newest register have no company number | Linked questions leave them out. The report must say so |

## What still runs

Nothing. All CP1A collection and verification commands ended. The hourly check ended on December 28, 2026, at 10 AM New York time and was removed. No machine is rented and no scheduled job is running.
