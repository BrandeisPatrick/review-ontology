# Handoff

**Last change:** December 28, 2026, 16:15 New York time. Update this page in the same commit as the work.

## Where we are

**On hold, being handed over.** The owner is reviewing the research decisions again and hands this project to another agent. Treat every decision as open to change, and start nothing. The words stand in [log/decisions.md](log/decisions.md).

The goal and the plan are approved, **not started**. All ten checkpoints are written and proposed; none is approved or started. No AI model has been called by the test, no framework has been started, and $0 has been spent. The budget is at most $250, plus at most $16 for the AI agent extra.

**Ready:** first search and the choice of five frameworks, draft records (not cleaned), scoring sheet, costs and odds. Every data file, its place and its checksum stand in [work/DATA.md](work/DATA.md). All five frameworks were installed once, most of them without the large AI libraries they also need; none was started.

## Next step

1. Read the pages named in [AGENTS.md](AGENTS.md). Tell the owner in a few lines the goal, the status, the next step and the limits.
2. Go through the open decisions below with the owner.
3. Wait for the word to start. When it comes, write it into [log/decisions.md](log/decisions.md), lock the approved checkpoint pages, and open [checkpoint 1](checkpoints/01-question-open.md).

## What not to do now

| Allowed | Not before the owner says to start |
|---|---|
| Read and check sources | Any call to a paid AI model |
| Improve notes, the design and unapproved checkpoint pages | Starting a framework, a test, a practice run or the search of checkpoint 1 |
| Have pages reviewed | Writing the real test questions |
| | Renting, spending, training a model |

## Open decisions, only for the owner

A yes to the checkpoints and the stop rule was reported from another chat, but the question it answered did not come with it. It does not count until the owner confirms it.

| Decision | Our advice |
|---|---|
| Approve the ten checkpoints | Yes. They stay inside the approved budget. A page must be approved before its run |
| The word to start | Checkpoints 1 to 3 first. They cost about $6. "Start" alone does not approve the pages, so ask for both in one sentence |
| One more stop rule in the goal: stop and ask before the $125 main test if the smallest gap we can prove on all 200 questions is above 13 points. Reasons in [checkpoints/README.md](checkpoints/README.md) | Yes. It costs nothing |
| Side test on ontologies, about $47 | Decide after checkpoint 5 |
| Strike sample questions that no business would ask. They lie in the private storage; its README shows where | Before the real questions are written |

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
| The draft records still hold a few e-mail addresses and phone numbers, and about 160 supplier names may be private persons | Keep them private until S2 in the design is done |
| The licence version of the UK company records is still open | Settle it before any record is shared |
| About half of the suppliers in the newest register have no company number | Linked questions leave them out. The report must say so |

## What still runs

Nothing. The hourly check ended on December 28, 2026, at 10 AM New York time and was removed. No machine is rented and no job is running.

## Access, by name only

| Name | For | State |
|---|---|---|
| GitHub `BrandeisPatrick/review-ontology`, branch `main` | This repository, public | Works |
| Hugging Face data set `BrandeisPatrick/review-ontology-private` | The private storage: everything that must not be public | Works, only the owner can open it. The new agent needs an environment in which the owner has connected Hugging Face |
| GitHub `BrandeisPatrick/manuscripts` | The finished report, after the owner's yes to the text | Not used yet |
| Claude API key for this project. Its name stands in `LOG.md` in the private storage | Building and answering | Seems to be set, not tested |
| `DEEPSEEK_API_KEY`, with about $20 of credit | A few cents in checkpoint 1, the rest in 8 | Missing, the owner adds it. Checkpoint 1 cannot finish without it |
| Spending limits in both AI accounts | Second lock on the budget | The owner sets them |

**Keep it clean.** Drafts, duplicates and notes that no page needs leave the repository. Logs and old goals stay.

**Branch.** Work on `main`. The older branch `project` has the same content. Until the owner has made `main` the default in GitHub's settings, push every change to both: `git push origin main main:project`. After that, leave `project` alone.

**One repository.** This repository is the only source since December 28, 2026. Private files go to the private storage, never here. Before every push, run the privacy check that lies there, with this folder as its argument: `python3 tools/privacy_check.py <folder of this repository>`. It must say "clean". Without access to the private storage you can still improve pages here; read each change for private content and say so in the commit message.

To get the private files into a folder **outside** this repository: `hf download BrandeisPatrick/review-ontology-private --repo-type dataset --local-dir <folder>`. The data set must stay private.
