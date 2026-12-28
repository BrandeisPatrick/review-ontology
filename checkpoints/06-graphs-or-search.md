# 6. Do graphs beat plain search?

**Status: proposed on December 28, 2026.** Not approved by the owner, not started. Order, cost and what the owner must do: [README.md](README.md).

## Question

Do graphs beat plain search?

## Prediction

In brackets: how sure we are. A bet, not a calculation.

No framework is better than plain search on all 200 questions (85%). None is better on the 95 linked ones either (85%). HippoRAG 2 comes closest (70%). The database wins on lists and totals (80%). *Reason:* on made-up company files in July 2026, keyword search got 74.7%, HippoRAG 2 66.2%, LinearRAG 46.2% and GraphRAG 45.9%.

## Test

**Before it starts:** all settings and our own framework are frozen and dated. The predictions may get one dated update with the practice numbers. It goes under "Result", before the run, and the first version stays. "Plain search" is named.

200 hidden questions, given to the systems once. 3 builds each (Wikontic probably 1), 3 tries for each build. The program shows code letters instead of names until a fresh agent has confirmed that nothing is missing.

## Pass rule

The locked verdicts in the goal: better, worse, no big gain, cannot tell.

| Outcome | What it means |
|---|---|
| Go on | Whatever the verdicts are. "Do not bother" is a valid result |
| Change | Over 2% of a system's answers are missing: repeat only the failed calls, once. What is still missing counts as wrong |
| Stop | Over 2% wrong answers in the key come to light (stop rule 3), or the money runs out |

## Why now, and what it exposes

- **Why now:** Only now are the questions, the scoring, the machines and the price all tested.
- **Weak spot it exposes:** "Cannot tell" is likely for gaps under about 10 points.

<!-- LOCK LINE: once the owner approves this page, nothing from "Question" down to this line may change. -->

## Result

Empty until the run.

## Decision

Empty. Later: go on, change or stop, with the date, the reason and who decided.

## Next

First step, after the owner's word to start: freeze all settings and our own framework, and write the one update of the predictions under "Result". On "go on": checkpoint 7.
