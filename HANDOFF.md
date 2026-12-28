# Handoff

**Local documentation draft · December 28, 2026.** Update this page with the work. The public base is `main` at `693c7c558c033b1352fe7d20324b63d73bcc7d4b`. Keep this draft on a separate local branch. Leave `main` and the older `project` branch alone. No push, pull request or publication is authorized.

## Where we are

**On hold. No experiment or checkpoint has begun.** No test model calls or framework runs. Spending so far is $0. All ten checkpoint pages are proposals. The [goal](plan/GOAL.md) and [plan](plan/PLAN.md) retain their historical locks. The owner is reconsidering the project one decision at a time. Prior approvals and the agent extra in the plan do not authorize any work on the study.

An initial literature search, framework shortlist, curated data v1, scoring design and cost calculations exist. The search is incomplete. The records are unfrozen. Earlier installations lacked some required libraries and did not establish that any system runs. See [what exists](work/DATA.md#results), [the experiment index](checkpoints/README.md) and [open issues](plan/PENDING.md).

## Next step

1. Follow [AGENTS.md](AGENTS.md). Read the goal, [index](checkpoints/README.md), [first proposal](checkpoints/01-question-open.md) and [unresolved coverage issue](plan/PENDING.md#p1-search-coverage). During this hold, only documentation and review may continue.
2. Wait for the owner to review the goal and checkpoint 1 in their own words. Verify approval privately. Each checkpoint also needs its own approval and lock before it runs. The owner's explicit authorization to start is a separate gate. A summary, a past lock or silence cannot satisfy it.
3. Only after authorization and the [access checks](#access-and-data) for that stage could checkpoint 1 begin. If any stop or goal change arises, stop for the owner's decision. Technical preparation is never a new scientific checkpoint.

Do not run the checkpoint 1 search, write test questions, start a framework, make inference calls, train, spend, rent, accept terms, create accounts, contact people, delete or release material. Keep credentials and verbatim owner decisions out of repository files, command arguments and logs.

## Access and data

- **Private storage.** [Inventory](work/DATA.md) identifies the private Hugging Face dataset. This handoff lacked authorized access to `dataset/README.md`. The card, full checksums in `MANIFEST.csv` and private masking inputs are unverified. Do not infer verification from the public inventory. With authorized access, compare these privately before relying on the data. Keep all private material outside this checkout.
- **Data checks for 2.** Human name review and the checksum freeze are pending. Resolve the UK company-record licence version before sharing any records. Keep systems blind to supplier links and keys. [Data preparation](plan/DESIGN.md#steps) and [licences](paper/licences-data.md) describe the checks.
- **Model access.** Prior handoff reported Claude access untested and DeepSeek access missing. No credentials were checked. Before 1, the owner would need to confirm both account limits and DeepSeek access with roughly $20 credit inside the budget. The shared call counter is unbuilt. [S4](plan/DESIGN.md#steps) schedules it after the two-model search in 1, yet [scoring](plan/scoring.md#settings-the-same-for-all) covers every call. Resolve the order and ensure spending controls cover the first call before any paid screening.
- **Storage and release.** Keep hidden materials, raw results, reviewers' notes and owner evidence private even after testing. Before any separately authorized push, the private `tools/privacy_check.py` must pass on the repository. It is unavailable here. Until then, inspect documentation changes manually and record that limitation in the commit message. The manuscripts repository is a later destination only with separate permission.

## Owner decisions

[Timing, cost and owner checks](checkpoints/README.md#what-we-need-from-the-owner) apply to every page. The six [pending proposals](plan/PENDING.md) are separate from the rules. In particular, the extra stop rule needs a decision before page 5 can be locked. The optional ontology comparison is outside the ten checkpoints and remains undecided until after 5.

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
