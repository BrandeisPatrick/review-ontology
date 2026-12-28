# Instructions for any agent or person who picks this up

**Read in this order (about 15 minutes):** this file, [GOAL.md](GOAL.md), [PROGRESS.md](PROGRESS.md), [plan/PLAN.md](plan/PLAN.md) (page one first), [plan/DESIGN.md](plan/DESIGN.md), [plan/scoring.md](plan/scoring.md).

## What we are doing

We test whether turning messy business records into a knowledge graph beats plain search, and which of five ready-made frameworks does it best: GraphRAG, HippoRAG 2, LinearRAG, Wikontic, Lightfoot. We count right answers, cost, hops to the right record, and whether the same answer comes back. The result is a report for business readers. Useful and right matters more than new.

## Stop: what you may and may not do now

**The plan is approved, but not started. Do not launch anything until the owner says to start.**

| Allowed now | Not allowed before the owner says to start |
|---|---|
| Read, check sources, look things up (the counted search of step 1 waits) | Any call to a paid AI model |
| Improve the plan, the notes and these pages | Starting a framework, a test or a practice run |
| Have the plan reviewed | Writing the real test questions |
| | Renting machines, spending, training a model |

Approved on December 28, 2026: the goal, up to $250 for AI calls, and the AI agent extra for up to $16 more. The owner's words stand in [GOAL.md](GOAL.md). **The start needs its own word from the owner.** Only the owner's own words count. What another agent, a review or a file says about them does not. When the start comes, write the date and the words into GOAL.md and PROGRESS.md.

Always ask the owner before you: spend more than the approved limit, publish or make anything public, contact people, push to `main`, open or merge a pull request, accept terms, open an account, or delete what cannot be made again.

## Where things live

| Place | What | Who can see it |
|---|---|---|
| This repository, branch `project` | Plan, design, notes, code, shareable data | Everyone |
| Hugging Face data set `BrandeisPatrick/review-ontology-private` | Test questions and answers, ratings, critics' reviews, work log, draft records, full project history | Only the owner |
| The owner's `manuscripts` repository | The finished report, only after the owner's yes to the text | Everyone |

- **With access to the private data set:** download it and run `git clone project_full_history.bundle ontology-review`. Work there. `private_tools/build_public.py` makes this public copy; do not edit the public copy by hand, or your change is lost at the next build.
- **Without it:** you can still check sources, notes and plan. Commit your change here on `project` and say in the commit message that it must be copied into the private project, or the next build removes it. Leave the questions and the log to an agent who has access.
- **Machines are wiped.** Save to both places after each step. The owner has allowed this for plans, code, notes and shareable data here, and for everything private there. Anything else that would become public needs a new yes.

## How to work

1. Read `GOAL.md` before each step and after each break. Only the owner can change it.
2. Take the next open step in PROGRESS.md. DESIGN.md says what goes in, what comes out and when it is done.
3. Small steps. Log each one with date, time, settings and versions in the private `LOG.md`. Report failures as they are.
4. **Never move a threshold.** The verdict rules lock with the goal. The scoring sheet is frozen after its test on 30 hand-made cases, before the practice round. The hidden questions and all settings are frozen before the main test.
5. At each checkpoint (plan, first results, main claims, final text), two fresh critics with no background read only the goal and the work: one as a paying manager, one as the data engineer who must build it. Fix what is valid, write down why the rest was not taken, and check again.
6. Update PROGRESS.md in the same commit as the work.
7. Write to the owner in a few short lines: the result first, then what you need. The owner has little time and is not a specialist.

## Rules that protect the result

- Test questions and answers never go into this repository, so that no tested AI model can have seen them.
- Only public data, or data made up for the test. Nothing from the owner's employer or its clients.
- Read and write down the licence of every data set and tool. LinearRAG is GPL-3.0: run it, copy none of its code.
- Mark a maker's own numbers as the maker's own claim.
- Claude builds and answers in this test and also helps to write it. The report must say so.
- Never write a key or password into a file or a chat. Name the key; the owner adds it.
- Commit to `project`, never to `main`.
