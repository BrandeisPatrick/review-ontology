# 3. Is there room for a graph to win?

**Status: proposed on December 28, 2026.** Not approved by the owner, not started. Order, cost and what the owner must do: [README.md](README.md).

## Question

Is there room for a graph to win?

## Prediction

Plain search gets 65 to 85 of 100 practice questions right. Handed the right records, the AI gets over 90.

## Test

Only the opponents run: tuned first, then asked the 60 practice questions on the full set. No graph is built. We note their best setting after 5 and after 10 tries, so that graphs and opponents always get the same number, even if 4 cuts it to 5. In that case we ask the 60 questions again with the setting after 5 tries, wherever it differs.

## Pass rule

Right records handed over: at least 85%. Plain search and the database: at most 90% each.

| Outcome | What it means |
|---|---|
| Go on | Both hold |
| Change | Nothing. We report the room on linked questions, but with only 24 of them it is known to about 19 points either way. So it may not change the test |
| Stop | Under 85% with the right records after one repair (stop rule 1), or over 90% for plain search or the database (stop rule 2). The owner decides if a harder test is worth paying for |

## Why now, and what it exposes

- **Why now:** If search already finds nearly everything, no graph can win. We then know it for about $6, not after the $33 of practice with graphs.
- **Weak spot it exposes:** Many answers come from tables, which suits the database. And 60 questions are few: with search and database both truly at 85%, rule 2 still fires almost 1 time in 5. So a stop here means "ask", not "the study is dead"

<!-- LOCK LINE: once the owner approves this page, nothing from "Question" down to this line may change. -->

## Result

Empty until the run.

## Decision

Empty. Later: go on, change or stop, with the date, the reason and who decided.

## Next

First step, after the owner's word to start: build and tune the three opponents: keyword search, combined search, database. On "go on": checkpoint 4.
