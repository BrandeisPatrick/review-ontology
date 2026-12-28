# 1. Is our question still open?

**Status: proposed on December 28, 2026.** Not approved by the owner, not started. Order, cost and what the owner must do: [README.md](README.md).

## Question

Is our question still open?

## Prediction

Yes. The nearest study on real business pages (Samsung, 2605.27164) had no keyword search and showed no result on hops, consistency or money.

## Test

Finish the search: the 3 search strings that failed (A1, A2, A5), the 401 hits not collected (B1), the unread titles (about 410 of the 665 set aside), and the 2025 and 2026 lists of ACL, VLDB, ICLR, NeurIPS, KDD and WWW. Two AI models from different makers check each title and abstract against the pass rule below. Where they disagree, the agent reads the paper. Every study that comes close is read in full.

## Pass rule

No study has all of these: real business records, at least three of our five frameworks, keyword search as an opponent, and right answers together with cost or consistency.

| Outcome | What it means |
|---|---|
| Go on | No such study found |
| Change | A framework that looks better than one of ours turns up: tell the owner, because the five are locked |
| Stop | A study already answers our question (stop rule 6) |

## Why now, and what it exposes

- **Why now:** It is the cheapest way to learn that the rest is not needed. We search again before 6 and before 10.
- **Weak spot it exposes:** The field moves every month. Lightfoot is from November 2026, and we have not read everything.

<!-- LOCK LINE: once the owner approves this page, nothing from "Question" down to this line may change. -->

## Result

Empty until the run.

## Decision

Empty. Later: go on, change or stop, with the date, the reason and who decided.

## Next

First step, after the owner's word to start: run A1, A2 and A5 with `work/search/frameworks/arxiv.py`. All titles found so far stand next to it in `all_titles.csv`. Which of them were read was not recorded, so go through the whole list. On "go on": checkpoint 2.
