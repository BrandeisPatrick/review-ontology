# Handoff

**Local documentation draft · December 29, 2026.** Update this page with the work. The public base is `main` at `693c7c558c033b1352fe7d20324b63d73bcc7d4b`. Keep this draft on a separate local branch. Leave `main` and the older `project` branch alone. No push, pull request or publication is authorized.

## Where we are

**Checkpoint 1 locked. CP1A in progress.** The owner reconfirmed the [goal](plan/GOAL.md) on December 29, 2026. The [plan](plan/PLAN.md) is unchanged. The owner confirmed a $50 Anthropic workspace limit and authorized only the free inventory. CP1B, inference and all framework tests remain on hold. Spending is $0. Checkpoints 2–10 remain proposals.

An initial literature search, framework shortlist, curated data v1, scoring design and cost calculations exist. The search is incomplete. The records are unfrozen. Earlier installations lacked some required libraries and did not establish that any system runs. See [what exists](work/DATA.md#results), [the experiment index](checkpoints/README.md) and [open issues](plan/PENDING.md).

## Research priorities

The owner confirmed this order for the benchmark and proposed method on December 29, 2026. See the [decision log](log/decisions.md).

1. **Primary.** Compare the five frameworks on accuracy, cost, evidence access and repeatability. Allow an inconclusive result.
2. **Primary.** Test whether [our own design](plan/PLAN.md#4-our-own-framework) can beat all five. The existing idea matches company names, reads structured fields with rules, uses AI selectively and combines search with graph links. The [locked goal](plan/GOAL.md) still limits the claim to a promising result pending outside validation.
3. **Supporting.** Measure when a graph earns its cost against search and SQL. Both controls remain in the comparison.
4. **Supporting.** Check whether an ontology improves performance. The [separate ontology study](plan/PENDING.md#separate-ontology-study) still needs a design and a funding decision after checkpoint 5.

**Standard RAG stays as a control.** The existing graph-free setup retrieves passages, then answers once. Keep both keyword retrieval and the combined keyword and semantic search with reranking, as specified in the [scoring sheet](plan/scoring.md#settings-the-same-for-all). Keep SQL as a separate control. A separate vector-only test would need a design decision.

**Model preference.** Keep Haiku 5.5 as the planned starting model and DeepSeek as the independent provider check. Once the framework is well established, the owner wants a comparison across Claude Haiku, Sonnet and Opus through the Anthropic API. Before adding those runs, clarify the readiness criterion, which frameworks and tasks to include, model versions, cost and how the comparison fits the locked evaluation. Preserve the hidden test and the current limits. No additional calls or spending are authorized.

The priority order and model preference guide planning. They do not change the locked texts, checkpoint tests, verdict rules or budget. Review any necessary amendments with the owner before changing the design.

Use the [Research skill](.claude/skills/research/SKILL.md#run-a-long-research-session) for long sessions. Save verified progress and resume from the next permitted step. Start with [low-cost checks](.claude/skills/research/SKILL.md#start-with-the-lowest-cost-valid-method). The hold below still applies.

## Next step

1. Follow [AGENTS.md](AGENTS.md). Read the [goal](plan/GOAL.md), [index](checkpoints/README.md) and [approved page](checkpoints/01-question-open.md). The [search rules](checkpoints/01-question-open.md#search-details-for-both-parts) are fixed. Continue only the authorized metadata and cost work. Keep the cutoff at December 28, 2026 UTC.
2. **CP1A.** The [entry checks](#access-and-data) for the $0 inventory are complete. Resume from the [inventory](work/DATA.md#results) and private request log. All 12 editions have initial records. All current arXiv and OpenAlex query pages are accounted for. The original OpenAlex rankings cannot be reconstructed from the archive. The interim forecast exceeds the practice cap. The catalog reconciliation, public release checks and KDD follow-up are recorded. The only collection still running is the rate-limited ICLR and NeurIPS program check. Avoid duplicate requests. Resume at the private continuity note beside the run logs. Recalculate using the finished pages, freeze the receipts and independently review the result. Earlier estimates are superseded as collection advances. No pass has been recorded. No model calls or purchases. A page approval is distinct from a run decision.
3. **CP1B.** After CP1A passes, return the coverage report and forecast to the owner. Verify separate cost approval, start authorization and working spending controls before screening. Pause if material gaps or cost issues remain.
4. Only after CP1B passes may checkpoint 2 be considered. Every subsequent checkpoint requires its own approval, lock and start permission. Refer any stop or proposed change of goal to the owner.

Do not screen papers, write test questions, start a framework, make inference calls, train, spend, rent, accept terms, create accounts, contact people, delete or release material. Keep credentials and verbatim owner decisions out of repository files, command arguments and logs.

## Access and data

- **Private storage.** [Inventory](work/DATA.md) identifies the private Hugging Face dataset. The migration verified authenticated dataset metadata. Only the previous bibliographic files are used in CP1A. The curated records, checksums in `MANIFEST.csv` and private masking inputs still need separate verification. Do not infer verification from the public inventory. With authorized access, compare these privately before relying on the data. Keep all private material outside this checkout.
- **Data checks for 2.** Human name review and the checksum freeze are pending. Resolve the UK company-record licence version before sharing any records. Keep systems blind to supplier links and keys. [Data preparation](plan/DESIGN.md#steps) and [licences](paper/licences-data.md) describe the checks.
- **Model access.** The December 29 read-only check authenticated to Anthropic and listed the planned Haiku model. The model catalog does not establish spending limits. The organization rate-limit lookup could not authenticate. The owner confirmed a $50 workspace limit. Check remaining credit and usage again before any separate CP1B decision. Keep DeepSeek access and credit checks deferred until the separate CP1B decision. No credit purchase is authorized. Before screening, verify both providers, funding, account limits and the [shared counter](plan/scoring.md#settings-the-same-for-all). The counter is unbuilt and must cover the first call, including retries.
- **Storage and release.** Keep hidden materials, raw results, reviewers' notes and owner evidence private even after testing. Before any separately authorized push, the private `tools/privacy_check.py` must pass on the repository. It is unavailable here. Until then, inspect documentation changes manually and record that limitation in the commit message. The manuscripts repository is a later destination only with separate permission.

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

Only the in-session CP1A inventory. The hourly check ended on December 28, 2026, at 10 AM New York time and was removed. No machine is rented and no scheduled job is running.
