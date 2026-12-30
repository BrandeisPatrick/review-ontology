# Targeted review of five frameworks and two comparisons

December 30, 2026 · [Approved rules](../../../checkpoints/01-targeted-review.md) · [Current authorization](../../../HANDOFF.md#next-step)

## Inventory and forecast

The [manifest](sources.json) fixes the seven publications, normalized abstract hashes, PDF hashes, paper rights and five implementation commits, with licence paths and source blob IDs. Manifest SHA-256 is `1b7fd45c429d7d0ce18a8247ddbf83dd65cb2bc2d08cb4292ffeaae54efc94be`. The seven source pages and seven PDFs were read from arXiv or the ACL Anthology. PDF text extraction succeeded on all seven. The selected versions and all five revisions predate the December 28, 2026 UTC cutoff. The seven normalized abstracts total 10,566 bytes with distinct fingerprints.

- The five framework papers identify the methods under test. The two comparisons provide a real product catalogue and a synthetic firm respectively. Selection is purposive. This review cannot establish completeness or procurement effects.
- The repository and licence files were inspected at each named commit. GraphRAG, HippoRAG 2 and Lightfoot use MIT. Wikontic has MIT licence text. LinearRAG uses GPL version 3. Do not copy LinearRAG source. No implementation, data, weight or library was installed or run for this check. Later setup and data permissions need their own checks.
- [TenderGraphRAG](https://doi.org/10.1109/ICCIA67866.2025.00035) is a contextual lead. Its public abstract indicates overlap in tender search. The full comparison has not been verified. This limits procurement claims and is outside the seven Claude inputs.

**Model and price.** The authenticated Anthropic catalog returned `claude-haiku-5-5` and supports low effort. [Standard rates](https://platform.claude.com/docs/en/about-claude/pricing) checked December 30 were $0.10 per million input tokens through 100,000 and $0.50 per million output tokens. Limit each request to one normalized abstract with a short fixed instruction, no attachments, tools, caching or paid search. Budget for up to 16,000 input and 512 output tokens per request, well above the text length. A reservation of $0.001856 per attempt is $0.012992 for seven, or $0.025984 for fourteen if every request were explicitly rejected before inference and corrected once. Fail closed on uncertain delivery, tariff or spend. The hard aggregate ceiling remains $0.05. [Counting tokens](https://platform.claude.com/docs/en/build-with-claude/token-counting) is free.

**No double counting.** The [existing worksheet](../../numbers/cp1a.py) gives $41.76621321052632 for #2–5 in the middle case. Replace the old $18.22 assumption with at most $0.05. The estimate for #1–5 becomes $41.82 before reserve and $48.09 with 15%, leaving $1.91. These are forecasts. #6–8 retain their own $200 cap, #9 a separate $16. No charges from the old inventory. Reprice rebuilds, failed attempts, additional control runs and any changes before committing later funds.

## Verification

Use [the extraction script](../../scripts/targeted/sources.py) with original HTML and PDF sources in private storage. It collapses whitespace in visible abstract text, excludes the heading and uses the link text as displayed. It checks title, bytes and both content hashes. No protected paper text or model completions are distributed here. Respect source rights. In particular, arXiv's nonexclusive distribution licence is not a blanket grant to republish a paper. Do not repeat paid calls to verify a result.

The arXiv versions used were GraphRAG v2 (2025-02-19), HippoRAG 2 v2 (2025-06-19), LinearRAG v4 (2025-11-09), Lightfoot v4 (2026-12-14) and BM25 Wins at Scale v3 (2026-07-31). Wikontic uses the EACL 2026 proceedings and SpecsQA the EMNLP 2026 Findings version. The number for remaining practice is `scenarios.standard.projections.middle.cp2_to_5_without_screen[0]` from the original CP1A calculator.

## Launch controls

**Historical first dispatch.** The [approved supplement](../../../checkpoints/01-truncation.md) governs the subsequent exception. The first runner and the original dispatch snapshot stay closed.

[Source verification](../../scripts/targeted/sources.py), [meter](../../scripts/targeted/screen.py), [offline tests](../../scripts/targeted/test_screen.py) and [dispatch record](dispatch.json) define one run. Execute `python3 -I -B work/scripts/targeted/test_screen.py` for offline tests. The default screen command only verifies source fingerprints. No API call is needed to audit pricing or read results.

Only the lead with the intact private run directory may dispatch. A repository clone has no receipt ledger and cannot establish that a request never happened. Never reconstruct the run identity from this history or start a second ledger. Require the exact manifest, local identity, open marker, script hash, empty or reconciled append-only ledger, aggregate cap and seven bounded token counts. Use only the current authenticated standard endpoint. A count is free. Record and flush an integer cost reservation before each actual request. On timeout, refusal, truncation, billing ambiguity or account rejection, halt. Preserve all unresolved reservations. Resolve their status before another attempt. An explicit pre-inference rejection is the only retry case, and only once after correction.

The organization spending dashboard is separate from the model catalog. The owner confirmed a $50 workspace cap and specifically authorized this step up to $0.05. A regular project key cannot establish the remaining account balance. Provider limits apply independently and a credit rejection stops the run, without a purchase. One request at a time. Treat charges as list-price use from returned tokens and reconcile separately with billing.

### First dispatch receipts

Seven token counts completed free. The GraphRAG call used 561 input and 358 output tokens ($0.0002351). The HippoRAG 2 call used 606 input and 512 output tokens ($0.0003166). The endpoint returned a receipt and `max_tokens` for the second call. The first runner marked it unresolved before writing the receipt cost into the ledger. A separate verified reconciliation appended the actual charge. No request was repeated. The first run paused after its second paid call. The remaining five had not been dispatched at this point.

### Independent source verification

The [primary comparison](evidence.md) cites seven full papers. The [static audit](code.json) covers all 30 paths pinned in the original manifest plus the GraphRAG command-line example at the identical revision. Each Git blob identifies the upstream bytes. To check a path, read the file at the recorded commit and compare its Git blob ID. No third-party source is copied here. No benchmark was run.

**Interruption.** The two accepted requests ran from 22:52:23 to 22:52:28 UTC on December 30, using 2.067 and 3.191 seconds. The later reconciliation records the original duration a second time and is excluded from elapsed time and call counts. The three independent checks and evidence review were recorded by approximately 23:01 UTC, about 20 minutes from the scope change, including the interruption.

[Anthropic's Haiku 5.5 guidance](https://platform.claude.com/docs/en/models/haiku-5-5/whats-new-haiku-5-5) explains that the response limit includes thinking and permits disabling it at low effort. The default setting and 512-token limit applied to both initial requests. An exception for a single confirmed truncation per paper and a 1,024-token ceiling with thinking disabled was proposed at that pause, then approved under the supplement. It requires preserving and verifying the existing ledger, counting prior spend, retaining low effort and unchanged text, and testing duplicate prevention. Even reserving 16,000 input and 1,024 output tokens for each of at most eleven additional calls would bring the total to at most $0.0237837. This arithmetic assumes at most two attempts total per paper and no further attempts for the complete response. The current pause remains binding.

### Offline receipt audit

Run `python3 -I -B work/scripts/targeted/audit_first.py` only for the initial paused state. It compares the complete, unmodified 19-entry record and nine private receipts with the original inputs, request hashes, meter, model, usage, spending limit and published status. It sends nothing and authorizes nothing. Absence of the private records, an extra event or a changed status stops this particular audit. A later authorized continuation would require a separate audit for the new entries, keeping the original prefix intact.

Verified seven negative cases without mutating the real ledger. Missing, incomplete and extended logs, a changed receipt, changed prompt, changed ceiling and changed runner digest all failed closed. The nine original offline tests also passed again.

### Supervised continuation

The [supplement](../../../checkpoints/01-truncation.md) authorizes one further attempt only for each confirmed cutoff. [Continuation record](continuation.json) and [the new runner](../../scripts/targeted/continue_screen.py) use the same ledger and original identity. Do not relaunch from a clone. The old dispatch snapshot identifies only the first two paid calls. Check the latest handoff.

Rechecked Haiku 5.5 availability and the standard global rates of $0.10/M input and $0.50/M output at this prompt size. No change to low effort, text, model or sequence. New calls have thinking off and up to 1,024 output tokens. Keep the first GraphRAG result under its original settings. Screen quality across different settings is not a study outcome. Independently verify every screen against the primary paper and record discrepancies.

Run `python3 -I -B work/scripts/targeted/test_continue.py` for offline controls, and `python3 -I -B work/scripts/targeted/continue_screen.py` for offline receipt verification. The original 19 events and every subsequent attempt are checked before each send. Exact requests and receipts must be present and match their recorded checksums. Require a unique provider message identifier on every paid response. Preserve unresolved reservations without retry.

Only the lead with verified original authorization and an armed record may select `send-one` with the explicit expected paper and attempt. It sends one request at most. The text check only shows a candidate completion. Inspect private text separately before selecting another attempt. Stop on a refusal or unusable text even after an ordinary end-of-turn signal. The only automatic action is verification. There is no unattended send loop.

### Closed receipts

December 30, 2026 UTC. All seven completed. Eight unique message receipts including one paid cutoff. No unknown charge or delivery. No further sends. Check the [final ledger, elapsed time and all eight prices](../../scripts/targeted/verify_closed.py) in the original environment with `python3 -I -B work/scripts/targeted/verify_closed.py`. The old dispatch record and the first price estimate are historical.

| Paper | Attempt | Status | Input | Output | Seconds | USD at list price |
|---|---:|---|---:|---:|---:|---:|
| GraphRAG | 1 | complete | 561 | 358 | 2.067 | $0.0002351 |
| HippoRAG 2 | 1 | cut off | 606 | 512 | 3.191 | $0.0003166 |
| HippoRAG 2 | 2 | complete | 605 | 307 | 1.710 | $0.0002140 |
| LinearRAG | 1 | complete | 689 | 344 | 1.813 | $0.0002409 |
| Wikontic | 1 | complete | 621 | 427 | 2.167 | $0.0002756 |
| Lightfoot | 1 | complete | 857 | 408 | 2.270 | $0.0002897 |
| SpecsQA | 1 | complete | 562 | 310 | 1.925 | $0.0002112 |
| BM25 Wins at Scale | 1 | complete | 638 | 354 | 2.105 | $0.0002408 |
| **Total** | **8** | **7 complete** | **5,139** | **3,020** | **17.248** | **$0.0020239** |

The first two calls used the original settings. The remaining six use the exception. Each complete response was inspected separately. Time from first reservation at 22:52:23 to last response at 23:41:22 was about 49 minutes including the pause and offline work. The provider call times above count the cutoff once. The seven free counts used the prior settings. Disabling thinking changed the measured input by one token per later call relative to those counts. Use paid receipts for pricing. At $0.10/M input and $0.50/M output the charge estimate is $0.0005139 + $0.0015100. The workspace invoice was not inspected. Both runners are closed. No other paid work started.
