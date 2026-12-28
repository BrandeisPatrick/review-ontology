# 4. Does each framework work as it should?

**Status: proposed on December 28, 2026.** Not approved by the owner, not started. Order, cost and what the owner must do: [README.md](README.md).

## Question

Does each framework work as it should?

## Prediction

All five pass after some repairs. Wikontic is the most likely to need a stand-in.

## Test

A clean, made-up mini company: 200 short texts, every name spelled one way. Keyword search and combined search, given as much text as GraphRAG uses, must each fail at least half of the linked questions there. So good search alone is not enough. After the last repair come 30 new questions: 20 linked, 10 from one record. Then 30 real records, to see price and speed.

## Pass rule

At least 15 of 20 linked and 8 of 10 one-record questions right. Our hop program finds the planted way in the exported graph for at least 15 of the 20. It takes in 10 more texts. A framework that truly gets 90% of linked questions passes 99% of the time; one at 50%, 2%.

| Outcome | What it means |
|---|---|
| Go on | All passed |
| Change | We look for our own mistake first, with at most five repairs on other questions. **It still does not run,** or is too slow even when built in parts: a stand-in (LightRAG or RAGU) takes its place. **It runs but fails a pass rule:** a fresh agent compares our set-up with the maker's instructions. If it finds one, we fix it and test once more on 30 new questions. If not, the framework stays, and the report prints this result beside its verdict. We never replace a framework for being weak. **It cannot take in new texts:** its update costs a full build |
| Stop | No stand-in is left and fewer than five run (stop rule 7). Practice would pass $50: tune 5 times instead of 10 and ask once; if that is not enough, ask the owner |

## Why now, and what it exposes

- **Why now:** Tuning a broken machine wastes the money for 5.
- **Weak spot it exposes:** So far the plan only checked that a framework *runs*. A bad installation would have looked like a bad framework, and we would have told readers not to use it.

<!-- LOCK LINE: once the owner approves this page, nothing from "Question" down to this line may change. -->

## Result

Empty until the run.

## Decision

Empty. Later: go on, change or stop, with the date, the reason and who decided.

## Next

First step, after the owner's word to start: write the made-up mini company, then the adapter for LinearRAG, the cheapest framework. On "go on": checkpoint 5.
