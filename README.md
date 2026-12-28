# Which knowledge graph framework is worth it for messy business data?

## Question

A knowledge graph stores facts as linked things, such as contract, supplier and payment. Of five ready-made ways to build one from messy business records, which gives the most right answers for the money, in the fewest steps, and the same answer every time? And is any of them worth it over plain search or a normal database? The exact question is locked in [plan/GOAL.md](plan/GOAL.md).

## Status

**Goal approved and locked, on hold.** The owner is reviewing the decisions again. No test has started and $0 has been spent. The newest state always stands in [HANDOFF.md](HANDOFF.md).

## Plan in short

- **Systems:** GraphRAG, HippoRAG 2, LinearRAG, Wikontic and Lightfoot, plus a design of our own.
- **Opponents:** plain search, a normal database, no records at all, and, as the upper limit, an AI that is simply given the right records.
- **Data:** 2,717 public supplier records of Trafford Council in England, with 60 practice questions and 200 hidden ones that no system sees before the test.
- **Measures:** right answers, cost, steps to the right record, same answer each time.
- **Reader:** a manager who decides whether to pay, and the engineer who must build it.

How it is built: [plan/DESIGN.md](plan/DESIGN.md). How answers are scored: [plan/scoring.md](plan/scoring.md). The full plan as approved: [plan/PLAN.md](plan/PLAN.md).

## Checkpoints

Ten, all proposed, none started. Each settles one question with a prediction, a test and a pass rule written before the run. Order and cost: [checkpoints/README.md](checkpoints/README.md).

## How to continue

Read [AGENTS.md](AGENTS.md) for the rules, then [HANDOFF.md](HANDOFF.md) for the next step and what not to do. The way of working is the [research skill](.claude/skills/research/SKILL.md).

## Layout

| Place | What it holds |
|---|---|
| `AGENTS.md` | Rules for anyone who works here, and against drift, the slow slide away from the goal |
| `HANDOFF.md` | Where we are, the next step, traps, what still runs, access |
| `plan/` | `GOAL.md` (locked), `DESIGN.md`, `scoring.md`, and `PLAN.md` (the approved full plan, locked) |
| `checkpoints/` | One page for each checkpoint |
| `log/` | `journal.md`, `runs.md`, `decisions.md`. We only add to them |
| `work/` | Code and data: record scripts, search scripts, cost and odds, the check on locked pages. `DATA.md` lists every data file and where it lives |
| `paper/` | Reading notes and data licences now, the report later |
| `.claude/skills/research/` | The research skill |
| `CLAUDE.md`, `.github/` | Pointer to the rules for Claude; the automatic check |

Claude, an AI model made by Anthropic, does the searching, reading, coding and drafting. A person approves the goal and the final text. This repository contains public sector information licensed under the Open Government Licence v3.0; other sources stand in [paper/licences-data.md](paper/licences-data.md). No licence for reusing this repository has been chosen yet.
