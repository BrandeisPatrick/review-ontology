# 8. Does it hold with a second AI maker and other data?

**Status: proposed on December 28, 2026.** Not approved by the owner, not started. Order, cost and what the owner must do: [README.md](README.md).

## Question

Does it hold with a second AI maker and other data?

## Prediction

Gaps of 10 points or more hold about 8 times in 10. Smaller ones may not.

## Test

DeepSeek builds the cheap graphs itself and answers from Claude's graphs for GraphRAG and Wikontic. Then 100 questions on 353 made-up e-mails.

## Pass rule

Locked in the goal: "better" or "worse" is confirmed with at least half the gap, "no big gain" if its gap stays under 5.

| Outcome | What it means |
|---|---|
| Go on | We write "confirmed", or "confirmed for answering only" where DeepSeek did not build the graph |
| Change | We write "not confirmed" in the same sentence as the verdict. The e-mails give a hint only |
| Stop | None |

## Why now, and what it exposes

- **Why now:** There is nothing to confirm before 6.
- **Weak spot it exposes:** Claude writes the questions, builds the graphs and answers. A result that only Claude gives may say more about Claude than about graphs.

<!-- LOCK LINE: once the owner approves this page, nothing from "Question" down to this line may change. -->

## Result

Empty until the run.

## Decision

Empty. Later: go on, change or stop, with the date, the reason and who decided.

## Next

First step, after the owner's word to start: check that `DEEPSEEK_API_KEY` works, then build the first cheap graph with DeepSeek. On "go on": checkpoint 9.
