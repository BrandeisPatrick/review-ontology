# Rules for anyone who works here, agent or person

**Read in this order:** this page, [HANDOFF.md](HANDOFF.md), the [goal](plan/GOAL.md), [checkpoints/README.md](checkpoints/README.md) and the next open checkpoint. For building: [plan/DESIGN.md](plan/DESIGN.md) and [plan/scoring.md](plan/scoring.md). For the reasons: [plan/PLAN.md](plan/PLAN.md).

**Way of working:** the [research skill](.claude/skills/research/SKILL.md). It says to keep repositories private unless the human decides otherwise: the owner decided on December 28, 2026 that all research repositories are public. What must stay private stands at the end of this page.

**Local handoff.** The [project hold](HANDOFF.md#next-step) takes precedence over the general research skill's single approval and automatic continuation. No new session, checkpoint or external action follows automatically. Keep approval text private even if a tool's example lock command calls for it.

If two pages differ, this order counts: goal, approved checkpoint, scoring sheet, design, plan. One exception: whether the work has started stands only in HANDOFF.md, because the goal page keeps the words of the day it was locked.

## Rules against drift

1. **Only the owner changes** the question, a pass rule, the data that counts or the budget.
2. **If the work needs such a change, stop and ask.** After a yes, the old goal moves unchanged to `plan/GOAL-v1.md`, and the new one becomes `plan/GOAL.md`. After a no, the old goal stands. Steps and tools may change, with the reason in the decisions log.
3. **Results seen before a goal change are only hints.** They never count as proof for the new goal.
4. **Locked pages never change.** They are the goal, the approved plan, and each checkpoint page down to its lock line once the owner has approved it. Results go below the line.
5. **A fresh agent judges drift, never the one who did the work.** After each checkpoint it sees only the goal and the result, and answers: does this still serve the goal, and was the pass rule kept?
6. **Logs only grow.** Never edit or remove a line in `log/`. Correct a mistake with a new line.
7. **Only the owner's own words count as approval.** Verify them in the main chat. Keep any retained evidence in authorized private storage. Keep verbatim approvals out of public files, including lock reasons, logs and commits. A public summary or an agent's report cannot authorize a run. If evidence is unavailable, stay on hold.

An automatic check looks at rules 4 and 6 after every push: `python3 work/checks/locked_pages.py`. Red means that someone changed a locked page or an old log line. Put the old text back.

## At every checkpoint

1. Before any future run, reread the goal and [current authorization](HANDOFF.md#next-step). Check the owner's approval of the page and permission to start. The page must be locked using [the lock tool](work/checks/locked_pages.py) with a non-sensitive reason and date. Never copy private approval text into the command.
2. Run the test as written. Add every run to [log/runs.md](log/runs.md), failed ones too.
3. Write the result and the decision below the lock line.
4. Two fresh critics with no background read only the goal and the work: one as a manager who pays, one as the data engineer who must build it. A third fresh agent judges drift. Fix what is valid, and write down why the rest was not taken.
5. Update HANDOFF.md and the journal in the same commit.
6. **A fresh agent takes over from the repository alone.** Whatever it cannot find or understand is fixed before the next checkpoint.

## One place for each fact

| Fact | Its only place |
|---|---|
| Question, scope, verdict rules, stop rules, budget | The goal |
| Prediction, test, pass rule, result, decision | The checkpoint page |
| Order, cost and owner's tasks for all checkpoints | `checkpoints/README.md` |
| State, next step, open decisions, traps, access | `HANDOFF.md` |
| Steps, commands, file formats, fixed versions | `plan/DESIGN.md` |
| How an answer is scored | `plan/scoring.md` |
| Who decided what, and when | `log/decisions.md` |
| Every data and result file, its place, size and checksum | `work/DATA.md` |

`plan/PLAN.md` repeats some of these, because the owner approved it as one text. It is a record and stays as it was.

## Always ask the owner before you

spend beyond the approved budget, rent machines, publish the report or make anything else public, contact people, push to `main`, open or merge a pull request, accept terms, open an account, train a model, or delete what cannot be made again.

## Rules that protect the result

- Test questions, answers, ratings and reviews never go into this repository, so that no tested AI model can have seen them. They go to the private storage (see HANDOFF.md). Run its privacy check before every push.
- Write "the owner" here, never a name or an e-mail address.
- Only public data, or data made up for the test. Nothing from the owner's employer or its clients.
- Write down the licence of every data set and tool. LinearRAG is GPL-3.0: run it, copy none of its code.
- Mark a maker's own numbers as the maker's own claim.
- Claude builds and answers in this test and also helps to write it. The report must say so.
- Never write a key or password into a file or a chat. Name the key; the owner adds it.
- Write to the owner in a few short lines: the result first, then what you need. The owner has little time and is not a specialist.
