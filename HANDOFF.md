# Handoff

**Local documentation draft · December 29, 2026.** Update this page with the work. The public base is `main` at `693c7c558c033b1352fe7d20324b63d73bcc7d4b`. Keep this draft on a separate local branch. Leave `main` and the older `project` branch alone. No push, pull request or publication is authorized.

## Where we are

**Start requested. Provider checks first.** The owner asked to begin and then explicitly kept both provider checks before the inventory. Checkpoint 1 is awaiting page approval and a lock. No checkpoint, model inference or framework run has begun. Spending is $0. All ten checkpoint pages remain proposals. The [goal](plan/GOAL.md) and [plan](plan/PLAN.md) retain their historical locks. The request to start does not approve a proposed rule or release funds.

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

1. Follow [AGENTS.md](AGENTS.md). Read the [goal](plan/GOAL.md), [index](checkpoints/README.md), [revised first page](checkpoints/01-question-open.md) and [remaining details](plan/PENDING.md#p1-search-coverage). Resolve provider access first with read-only checks. Documentation and review may continue while the inventory is on hold.
2. **CP1A.** Confirm the owner's goal and page approval privately, lock the approved page, check [access](#access-and-data) and obtain separate permission to begin the $0 inventory. No model calls. Documenting the split does not start the search.
3. **CP1B.** After CP1A passes, return the coverage report and forecast to the owner. Verify separate cost approval, start authorization and working spending controls before screening. Pause if material gaps or cost issues remain.
4. Only after CP1B passes may checkpoint 2 be considered. Every subsequent checkpoint requires its own approval, lock and start permission. Refer any stop or proposed change of goal to the owner.

Do not run the checkpoint 1 search, write test questions, start a framework, make inference calls, train, spend, rent, accept terms, create accounts, contact people, delete or release material. Keep credentials and verbatim owner decisions out of repository files, command arguments and logs.

## Access and data

- **Private storage.** [Inventory](work/DATA.md) identifies the private Hugging Face dataset. This handoff lacked authorized access to `dataset/README.md`. The card, full checksums in `MANIFEST.csv` and private masking inputs are unverified. Do not infer verification from the public inventory. With authorized access, compare these privately before relying on the data. Keep all private material outside this checkout.
- **Data checks for 2.** Human name review and the checksum freeze are pending. Resolve the UK company-record licence version before sharing any records. Keep systems blind to supplier links and keys. [Data preparation](plan/DESIGN.md#steps) and [licences](paper/licences-data.md) describe the checks.
- **Model access.** Prior handoff reported Claude access untested and DeepSeek access missing. The original entry checks before checkpoint 1 cover both account limits and DeepSeek access with roughly $20 credit inside the budget. Keep those checks before CP1A unless the owner explicitly defers them to CP1B. CP1A itself uses no paid services. Confirm both providers and the [shared counter](plan/scoring.md#settings-the-same-for-all) before CP1B. The counter is unbuilt and must cover the first call, including any retries.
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

Nothing. The hourly check ended on December 28, 2026, at 10 AM New York time and was removed. No machine is rented and no job is running.
