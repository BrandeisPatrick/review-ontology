# Handoff

**Research branch · January 1, 2027 UTC.** Resume on `draft/ontology-researcher-guide-20261228`. The base is `main` at `693c7c558c033b1352fe7d20324b63d73bcc7d4b`. Keep main and project untouched. Save safe changes and records together to the draft branch after substantive updates. Check privacy before pushing and verify the remote commit and handoff afterward. No PR, merge or public release.

## Where we are

**Phases 1 and 2 approved. The owner authorized [targeted checkpoint 1](checkpoints/01-targeted-review.md) and its start on December 30.** The previous [1A pause](checkpoints/01-question-open.md#result) stays in the record. Its 53,436 entries had incomplete coverage and a $59.99 projected practice cost before reserve. Neither the old 1A nor its unstarted 1B passed. The [current goal](plan/GOAL.md) replaces the broad novelty search with seven public papers and five code checks. The [original goal](plan/GOAL-v1.md) and plan remain intact.

**Budget.** $0.0020239 in API usage at list prices to date. Eight accepted calls including the cutoff. The $0.05 screening allowance is closed. The owner authorized $50 for #1–5, $200 for #6–8 and a separate $16 for #9. Within practice, at most $0.05 for all seven public abstracts together on Claude Haiku 5.5. No budget transfers, credit purchases, training or rentals. Substituting the receipt total in the middle estimate gives $41.77 for practice or $48.03 including 15% reserve. This uses unrounded inputs from the [inventory worksheet](work/numbers/cp1a.py) and is an estimate, before measured pilot costs and any extra repairs.

An initial literature search, framework shortlist, curated data v1, scoring design and cost calculations exist. The [December 30 inventory](work/search/cp1a/README.md) is frozen for audit. Coverage remains incomplete. The [local S2 checksum freeze](checkpoints/02-local-privacy.md#decision) covers the reviewed private copy only. The private source revision remains unchanged. Earlier installations lacked some required libraries and did not establish that any system runs. See [what exists](work/DATA.md#results), [the experiment index](checkpoints/README.md) and [open issues](plan/PENDING.md).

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

1. **Targeted #1A and #1B passed.** All seven [screens and full papers](work/search/targeted/evidence.md) and five pinned implementations were checked. The [closed receipts](work/search/targeted/README.md#closed-receipts) and [final status](work/search/targeted/continuation.json) supersede the [first pause](work/search/targeted/dispatch.json). The $20 funding allowance in the context of this review required no increase in screening or phase limits. No further screening. No benchmark run yet.
2. **#2 is open.** The owner approved [both interpretations](plan/PENDING.md#checkpoint-2-evidence-and-repeatability) on January 1. They are implemented. Review the full [checkpoint](checkpoints/02-questions-and-scoring.md) and [proof procedure](plan/proof-checks.md#sequence-and-open-choices) before lock. Keep the writer and independent validator separate from designers and tuners. Current work is offline. No question writing, private transfer, system run or new spending. See [readiness](#checkpoint-2-readiness) below.
3. **Recovery.** Read [decisions](log/decisions.md), [inventory](work/DATA.md#results) and the [index](checkpoints/README.md). Verify authority in the original conversation. A clone contains public summaries and estimates, not the sealed local receipts. Stop on a missing ledger after dispatch or an unresolved delivery. Never repeat a complete response. The sole confirmed cutoff already used its permitted retry.
4. **Automatic progression.** The owner authorized normal steps within the approved scope of phases 1 and 2. Keep every fixed threshold, page lock, dependency, independent review, separate drift check, human sample and answer audit, and mandatory stop. Return material changes, unresolved choices and budget risks to the owner. See [PENDING](plan/PENDING.md). Keep DeepSeek deferred. The later 20-answer audit is still required after #3. Keep hidden question work separate from design and tuning. Phase 3 (#10) and the extra ontology and frontier model experiments remain outside the current authorization.

Keep credentials, private decisions, checks, answers, raw evidence and reviewer notes outside Git. No external communication, publishing, account creation, acceptance of terms or irreversible changes.

## Checkpoint 2 readiness

| Area | Evidence and remaining work |
|---|---|
| Owner review | No exclusions from the 20 examples. Use realistic self-contained requests in the fixed one-pass test. The [conversation pilot](plan/conversations.md) is a proposal. Exclude the [fictional walkthrough](work/illustrations/buyer-conversation.html) from all study inputs. [P2](plan/PENDING.md#p2-no-record-trials) was approved December 31. Three fresh no-record tries per answerable item, replace at two correct. Keep the later 20-answer audit separate. |
| Local integrity | The [inspection](checkpoints/02-record-inspection.md#result) verified all nine inputs. The approved [local scan and independent verification](checkpoints/02-local-privacy.md#decision) replaced manual name checking. All 24 original concerns accounted for. Twenty masks across nine rows with no records removed. The revised nine private files reproduced. Verify the local seal. See [recovery instructions](checkpoints/02-local-privacy.md#reproduce-locally) and [inventory](work/DATA.md#private-s2-workspace). |
| Evidence | The [capacity diagnostic](checkpoints/02-source-capacity.md#follow-up-result) reached 258 of 260 under single use. Two firms each serving two hidden slots on distinct records covered all 260 slots with 258 anchors. No spare firm in the 157-firm bottleneck. No approved allocation or verified question. Preserve both findings. |
| Development | All 117 [offline scoring tests](work/scripts/scoring/README.md) passed on invented inputs. These cover [fixed controls](work/scripts/scoring/README.md#accuracy-against-a-fixed-control), [proof metadata](work/scripts/scoring/README.md#proof-metadata), [source omissions](work/scripts/scoring/README.md#searches-after-removing-one-record) [receipt accounting](work/scripts/scoring/README.md#first-round-request-and-receipt-checks), [graph distance](work/scripts/scoring/README.md#graph-distance) and [delivered values](work/scripts/scoring/README.md#values-delivered-on-each-attempt). Verify source contents and the independent meter separately. No formal 30-case check or 1,000-draw simulation yet. |
| Constraints | The [helper worksheet](plan/proof-checks.md#what-the-checks-could-cost) gives $48.73 to $50.81 for practice with a planning reserve under three unmeasured scenarios. Before affected work, verify access isolation, [source rights and provider handling](paper/licences-data.md#provider-handling-before-any-use-of-study-records), role-specific permission, complete metering, reviewed tests, page lock and costs. No partial result grants permission. |

**January 1 recovery.** The eight receipts and S2 seal reverified on this machine. No new charge, open dispatch, experiment, framework comparison or private transfer. See [runs 84–90](log/runs.md) for the engineering checks. A shortest available path can be unused. A visible value can be unrelated. Keep both diagnostics separate from answer accuracy and cost.

**Next permitted step.** The pending scoring interpretations are resolved. Check the revised full page and code independently before locking. Verify the fixed scoring and grouped simulation procedure before testing. Confirm native navigation and source attribution, the independently fixed item mappings, comparison sampling and extraction from final delivered bytes before affected tests. No official audit, simulation or Phase 2 measurement has run. Check private access, authoring, validation, handling and meter permissions independently. The two decisions grant no new provider access, spending or transfer.

**Proposed layout only.** The current paths remain authoritative. A future `research/README.md` would index the project and checkpoint overview. Map this handoff to `research/HANDOFF.md`, the plans and method notes to `research/components/`, and keep IDs #1A/B, #2, #3–4 and #5 under `research/phases/phase-1/checkpoints/`. The corresponding later groups are #6–9 and #10. Map `log/` to `research/records/`, inventory pointers from `work/DATA.md` to `research/artifacts/` and paper references to `research/paper/`. Preserve existing links, scripts, locks, historical files and the separate manuscript draft. No migration authorized or performed.

## Access and data

- **Private storage.** [Inventory](work/DATA.md) identifies the private Hugging Face dataset. The migration verified authenticated dataset metadata. Only the previous bibliographic files are used in CP1A. On December 30 the card, source list and 20-example file matched the private manifest. The masking input was listed. The [S2 aggregate inventory](work/inspection/summary.json) covers curated record bytes, key consistency, existing masks and automated flags. A matching checksum cannot verify a real identity or establish privacy. Keep private material outside the versioned tree. Only the explicitly authorized private project administration directory holds local checks and evidence.
- **Data checks for 2.** The [private check](checkpoints/02-local-privacy.md#revised-private-copy) covers 321 historical spellings, additional aliases, the residual numbers and award prefixes. The [overlapping report pair](checkpoints/02-record-inspection.md#payment-report-overlap) shares two fields and has 17 extra fields in main-only. Check alternate proofs before either can be used. Verify the local seal before further authorized processing. Do not use unmasked originals as study text. Keep these checks distinct from example feedback and from the post-#3 audit. The authorized private sample file is `questions/sample-questions.md` on the project dataset. Review [company data rights](paper/licences-data.md#two-companies-house-products) before disclosure or provider use. Keep systems blind to supplier links and keys. [Data preparation](plan/DESIGN.md#steps) and [licences](paper/licences-data.md) describe the checks.
- **Model access.** A December 30 read-only Anthropic model list returned HTTP 200 and included `claude-haiku-5-5`. This establishes availability only. The owner previously confirmed a $50 Anthropic workspace cap. Remaining credit, actual usage and effective limits are unverified. The targeted meter covers every send including errors. Its scope is seven abstracts. The first ledger is reconciled. Carry the full spend, including the cutoff, into any later approved calls.
- **Storage and release.** Run the authentic private `tools/privacy_check.py` from the project's private dataset against the checkout and its history with both private reference sets loaded. The checker was available on December 30. Keep the checker and examples outside version control. Only the safe draft branch may receive continuity commits. Preserve the original logs and protected text.

## Manuscript follow-up

**Working draft saved, 03:59 UTC.** The owner authorized an interim engineering manuscript in the shared repository. [Review Ontology at 9e43790](https://github.com/BrandeisPatrick/manuscripts/tree/9e437901de28862b27fc78b7a1883e594d689a7f/review-ontology) is on `draft/review-ontology-20261231`. The scope is the [supplier capacity check](checkpoints/02-source-capacity.md#follow-up-result) through cf730b9. All 17 changed files, the parent, tree and PDF matched. The original main and other papers are unchanged. No question, ranking, checkpoint pass, or final publication is implied. Refresh this draft at #2 completion or the next solid study finding using the [paper workflow](paper/README.md#manuscript-update). The final report still needs its separate approval.

## Owner decisions

[Timing, cost and owner checks](checkpoints/README.md#what-we-need-from-the-owner) apply to every page. [Open decisions](plan/PENDING.md) record the targeted review, approved no-record count and remaining issues. In particular, the extra stop rule needs a decision before page 5 can be locked. The ontology question is a supporting priority. Its separate experiment remains outside the ten checkpoints, with a decision on execution after 5.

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
| The curated inputs are preliminary. Curation alone cannot establish privacy | Follow the approved local check and independent verification before any freeze |
| The licence version of the UK company records is still open | Settle it before any record is shared |
| About half of the suppliers in the newest register have no company number | Linked questions leave them out. The report must say so |

## Recovery on December 31

At 02:52 UTC, 96df38c and its handoff matched GitHub. The 76 development tests passed on invented inputs. Reverified eight settled Claude receipts, seven completed screens and one cutoff at $0.0020239. No unresolved send or running job. The original broad review remains paused and the targeted review is closed. Only the authorized private project store has the pinned inputs. The evidence ledger and original checklist are local to this checkout under the Git administration directory. A clone does not carry them. A missing ledger blocks any dispatch. Do not repeat calls. Continue #2 under the [local privacy amendment](checkpoints/02-local-privacy.md), with no owner checklist required. Phase 2, additional models, and manuscript transfer have not begun.

At 03:17 UTC, 82622af and 56 remote files had been verified. The S2 scan and independent replay are local, free and repeatable from the pinned inputs. The [results so far](checkpoints/02-local-privacy.md#candidate-comparison) include the rejected versions. The original inputs have a private local mirror. Proposed edits were in memory. No new dispatch, transfer, paid work or change to a hold. Recheck approved access and confirmed receipts before resuming. Save and verify the draft after substantive work and check the handoff again at the next owner usage warning.

At 03:25 UTC, 52ec161 and 59 remote files had been verified. A restricted local review copy is now stored with its evidence and content-addressed manifest. See the [private inventory](work/DATA.md#private-s2-workspace). A fresh clone requires the original private inputs to reproduce it. No open dispatch or new charge. Local review, rights, checksum freeze and the remaining #2 checks are separate. Do not start paid work or transfer private data on the strength of a handoff.

At 03:30 UTC, 659eb45 and 62 remote files had been verified. The boundary and legal-ending repairs produced a revised, reproducible private candidate. Use only the candidate whose manifest matches the current program digests. Prior copies are audit history. The nine current files are local only and reproducible with approved access. The eight-receipt API ledger is still local only and must never be reconstructed by repeating calls.

At 03:35 UTC, bd7ab71 and 62 GitHub files had been verified. Final suffix checks required no further record changes. The [S2 local result](checkpoints/02-local-privacy.md#decision) passed independent review and the separate goal check. The owner-only local seal was recorded and independently read back. The paid ledger and receipts were verified again. No new charge, delivery, private transfer, question, benchmark, release or manuscript update. No monitor can infer the account usage percentage here. Verify the draft and handoff again on the next owner usage notice.

### Recovery at the second usage warning

**03:43 UTC.** Verified dd03f29 and 68 files remotely. The [goal](plan/GOAL.md) remains the five-way business comparison, our own framework and the agreed controls. Phase 1 and 2 routine steps remain approved within the fixed gates. No new spending, private transfer, main change, PR, release, optional pilot, additional model or manuscript work. The seven-paper review is closed. Eight receipts including one cutoff reconcile to $0.0020239 at list price, 17.248 seconds. Remaining internal ceilings are $49.9979761 for practice, $200 for main and cross-checks, $16 for the separate agent test. They are not credit balances. No rentals. No unsettled, in-flight or scheduled attempts.

S2 passed locally. The [capacity diagnostic](checkpoints/02-source-capacity.md#result) gave 260 in three views and 258 in one. The two-use follow-up code is ready, with no study inputs processed by that follow-up yet. A mixed-type invented fixture initially failed. All 28 tests for the four supplier modules passed after repair. **Resume** by verifying the seal and running `python3 -I -B work/scripts/inspection/reuse.py --counts` locally once with the authorized independent checker, unless a later run entry has superseded this step. Verify aggregate results, independent reviews and the separate goal check before any advance. No change to the 60/200 question requirement or later 20-answer owner audit. The full page remains open.

The [private original inventory](work/DATA.md#private-s2-workspace) is pinned on the authorized project dataset. The local receipt ledger, checklist, comparison traces and checksum marker are same-machine only. The S2 derivative can be regenerated from the originals and exact scripts. A missing ledger cannot be recreated by repeating calls. The public branch has safe code and counts only. Never import hidden data into public files.

**03:44 UTC update, supersedes the pending follow-up above.** The second usage checkpoint fee8ba155836a9c1886946aeebb5b338fbbd4769 and 72 files including this handoff were verified. An initial stale GitHub read was checked against the remote branch and refreshed successfully. The paired count ran once, with matching independent calculations. Do not dispatch it again as a new attempt. Independent review and the separate goal check support proof planning only. No assignment retained. No model calls or transfer. The ledger, ceilings, goal and remaining holds above are unchanged.

**03:59 UTC update.** The verified cf730b9 recovery state includes the structural follow-up. The [working paper](paper/README.md#manuscript-update) is separately recoverable. The eight-receipt ledger and local seal verified again. They remain local only. No additional spend, model attempt, research dataset transfer or change in authority. Resume with #2 private proof planning only. Do not repeat the paired check or screening calls.

**04:13 UTC update.** Verified a3757df and 76 files. The independent technical, business and goal checks support continued offline development only. All 79 scoring development checks passed on invented inputs. The tests caught inconsistent evidence and now flag 48 or 49 supporting firms even when all 95 linked slots have a proposed proof. This is a synthetic boundary case. No actual evidence count or threshold changed. Reverified the local seal and all eight historical receipts. The private materials remain local to this machine. No open or in-flight paid attempt. The [interim paper](paper/README.md#manuscript-update) remains at 9e43790.

## What still runs

No study or paid job. The local reviews are complete. All CP1A collection and verification commands ended. The hourly check ended on December 28, 2026, at 10 AM New York time and was removed. No machine is rented and no scheduled job is running.
