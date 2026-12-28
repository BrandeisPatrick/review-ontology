# Checkpoints for the knowledge graph test

Each page carries its own status. The checkpoints put the approved test in a safer order and add checks inside its budget. If a page here and the [goal](../plan/GOAL.md) ever differ, the goal counts.

A checkpoint answers one scientific question and ends in one decision: **go on, change or stop.** Cleaning data, writing code and freezing settings are chores. They are entry conditions, not checkpoints.

## The order in one look

| No. | Question | New here | Cost |
|---|---|---|---|
| 1 | [Is our question still open?](01-question-open.md) | | $0.60 |
| 2 | [Do our questions need linked records, and is our scoring right?](02-questions-and-scoring.md) | Yes | $0.90 |
| 3 | [Is there room for a graph to win?](03-room-to-win.md) | Moved to the front | $4.30 |
| 4 | [Does each framework work as it should?](04-frameworks-work.md) | Yes | $3.70 |
| 5 | [Is the big test worth its price?](05-worth-its-price.md) | Clear limits | $33 |
| 6 | [Do graphs beat plain search?](06-graphs-or-search.md) | | $125 |
| 7 | [Why do graphs win or lose?](07-why.md) | Yes | $0 to $13 |
| 8 | [Does it hold with a second AI maker and other data?](08-second-maker.md) | | $24 |
| 9 | [Does an AI agent change the answer?](09-ai-agent.md) | | $14 |
| 10 | [Does the report claim only what we showed?](10-claims.md) | | $0 |

1 to 5 are gates: each can stop or change the study. 6 to 9 give results. 10 checks the text.

**Two words we use.** *Noise* is how much a score moves by luck, when other questions are drawn or a graph is built again. *The smallest gap we can prove* is the smallest lead that luck cannot explain; more noise makes it bigger.

**Money, our middle guess.** The first three cost about $6, before we build a single graph. Practice (1 to 5) rises from $38 to about $42, or $49 with a safety margin of 15%; its limit stays $50. Everything except the agent rises from $187 to about $191, or $220 with the margin; the limit stays $250. Checkpoint 7 costs nothing unless a graph wins; then $1 to $2, or $6 to $13 for Wikontic. The agent has its own $16. Costs and odds: `work/numbers/checkpoint_odds.py` and `.txt`.

## What we need from the owner

| When | What | Time |
|---|---|---|
| Before 1 | A yes to the checkpoint pages and the word to start; the DeepSeek key with about $20 of credit; the spending limits in both AI accounts | A few minutes |
| In 2, before the questions are written | Strike the sample questions that no business would ask | 10 minutes |
| After 3 has passed | Check 20 answers, so that no time is lost if the study stops there | 20 minutes |
| After 5 and after 6 | Nothing. You get a short report, and we go on unless you say stop. After 6, stopping saves about $38 | |
| In 10 | A yes to the finished text before it is published | Reading time |
| Any time | A decision if a stop rule is met | |

**One change to the goal that we suggest, only for the owner to decide.** Add a stop rule at checkpoint 5: *stop and ask before the $125 main test if the smallest gap we can prove on all 200 questions is above 13 points.* A true gain of 15 points would then show only two times in three. It counts for frameworks built three times. Today no rule covers this. We advise yes: it costs nothing.

## What earlier work this rests on

- Journals that approve a study before it is run ask for control checks set in advance, and for proof that scores are not stuck at the top or bottom ([PNAS Nexus rules](https://academic.oup.com/pnasnexus/pages/registered-reports-guidelines)). That is 2, 3 and 4.
- Medical pilot studies use stop, change and go rules instead of a plain yes or no ([Lewis and others, 2021](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7856754/)). That is 5.
- Public "linked" test questions can largely be solved by shortcuts ([MuSiQue, 2022](https://arxiv.org/abs/2108.00573)). That is 2.

We checked these pages for the point cited, and did not read them all in full.
