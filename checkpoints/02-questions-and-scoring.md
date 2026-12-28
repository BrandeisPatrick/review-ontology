# 2. Do our questions need linked records, and is our scoring right?

**Status: proposed on December 28, 2026.** Not approved by the owner, not started. Order, cost and what the owner must do: [README.md](README.md).

## Question

Do our questions need linked records, and is our scoring right?

## Prediction

At least 9 in 10 linked questions cannot be answered once a needed record is missing.

## Test

All practice and hidden questions are written, with their mix of kinds fixed, **before any AI answers one.** So no score can shape them.

A separate agent runs this check. Whoever tunes the systems or designs our own framework sees only the counts, never the hidden questions.

**(a) Really linked?** A program checks that no single record holds both the thing asked about and the answer. Then an AI gets each linked question with one needed record missing, each in turn, 3 tries.

**(b) Known by heart?** It gets every question that has an answer once more, with no record at all.

**(c) Right key?** A helper who has not seen the key answers all 200 from the sources. The owner checks 20, picked from the riskiest name matches; this part closes after 3.

**(d) Right scoring?** The program scores 30 hand-made cases, then made-up answers for all 200 questions, with our middle guess of noise.

## Pass rule

**(a) and (b)** A question that is still answered right in 2 of 3 tries is replaced.

**(c)** At most 2% of the key is wrong.

**(d)** All 30 cases are right. In 1,000 draws, two equal systems are called "better" at most 1% of the time, and one that is 20 points better at least 95%.

| Outcome | What it means |
|---|---|
| Go on | All pass |
| Change | More than a quarter of the linked questions fail (a): rewrite the recipe, not only the question. One wrong answer among the owner's 20: recheck the whole key |
| Stop | Key over 2% wrong after one repair (stop rule 3), or fewer than 150 provable questions or 50 suppliers (stop rule 4) |

## Why now, and what it exposes

- **Why now:** Every later number rests on these questions and this program.
- **Weak spot it exposes:** "Which of these three firms pays slowest?" can be guessed: luck alone passes 26% of the time. So a comparison must ask for a difference or a total, which needs every record. And if 10% of the risky name matches are wrong, the owner's 20 checks show at least one 88% of the time.

<!-- LOCK LINE: once the owner approves this page, nothing from "Question" down to this line may change. -->

## Result

Empty until the run.

## Decision

Empty. Later: go on, change or stop, with the date, the reason and who decided.

## Next

First step, after the owner's word to start: check and freeze the curated records (S2 in `plan/DESIGN.md`), then write the questions with their proofs before any AI answers one. On "go on": checkpoint 3.
