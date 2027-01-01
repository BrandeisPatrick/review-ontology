# Scoring sheet

One program scores all systems by these rules. We test it on 30 hand-made cases before the practice round. After that, nothing here changes.

## Right answer

| Answer | Counts as right when |
|---|---|
| Amount of money, percentage | Within 1% of the true value |
| Count, year | Exact |
| Average number of days | Within 1 day |
| Date | Same day; same month if the question asks for a month |
| Company name | Any spelling of that company found in the records. "Ltd", "Limited", "The", capitals and punctuation do not matter |
| Other short text | Same words after lower case and punctuation are removed; spellings accepted are written down with the question. We ask only for names, numbers, dates and fixed terms, not for descriptions |
| List | Every item is there and nothing extra. We also report the share of items found |
| Two parts | Both parts are right |
| "Not in the data" | The system says so and gives no value. On all other questions, "not in the data" is wrong |

A system's score is the average over all its tries: 9 for a graph built 3 times, 3 for a graph built once and for the opponents. We print right, wrong and "not in the data" apart.

If the program cannot read an answer, two AI helpers who do not know which system wrote it decide by the same table; if they disagree, a third decides. We report how often that happens.

## Hops

1. Each graph is exported in one form: **things**, **links**, and for each thing and link the numbers of the **records** it came from.
2. **Start:** the things that stand for the contract, firm or notice meant in the question (a fixed list, written with the question, also when the question only describes it). Each description must fit only one. We report questions that quote a title and questions that describe it apart.
3. **Goal:** any thing or link that came from the needed record. Whether the value itself was found is measured below, under right evidence.
4. One move from thing to thing costs 1. Moving from thing to thing through a shared text or sentence also costs 1, but only if the framework's own search does that. A "same as" link between two spellings costs 1. Moving to a plain value (date, amount, number, status) or reading a text costs 0, but a plain value is a dead end: no way leads through it.
5. **Hubs do not count as a way through:** a thing that came from more than 2% of all records, such as "Trafford Council", is closed.
6. If a question needs several records, all must be reached. The farthest one counts.
7. No start, no goal or no way: "never". It stays in every total.
8. **Needed hops** are counted by the same program on a true map, made from the tables with the official company numbers.
9. **Found within the needed hops** = questions with hops no higher than needed, divided by all questions that have an answer in the data.
10. Next to it we print the same share for 20 random records of the same kind. If they are as near as the right one, the short way means nothing.

Plain search and the database have no graph, so hops are "not applicable", never 0.

## Right evidence reached

All needed values (name, amount, date) stand in the material that the answering AI was given: texts, facts, summaries or database rows. For a total, the right total itself counts. The program looks for the values, not for a record number, so it works the same for all systems. Questions with no answer in the data are left out.

## Consistency

Each graph has 3 builds (A, B, C) and 3 answers per build, 9 in all. A set of three takes one answer from each build. There are three such sets, fixed now: A1-B2-C3, A2-B3-C1, A3-B1-C2. Plain search and the database need no AI to build, so their three tries form one set.

- **Same answer:** all three answers in a set are the same, right or wrong. All three pairs must match under the right-answer table. For money and percentages, [the owner approved](PENDING.md#checkpoint-2-evidence-and-repeatability) requiring acceptance both ways on January 1, 2027. The absolute difference must be at most 1% of the smaller absolute value. A zero matches only zero. Apply this rule to each component, with one shared one-to-one matching across directions for each pair of lists. Accuracy against the true answer is unchanged.
- **Dependable:** all three are right.
- **Same but wrong:** all three are the same and wrong.

We take the average of the three sets. A framework with fewer than 3 builds gets no consistency score, and its result is the average of the builds it has (3 answers each).

## Cost

Every call to an AI model goes through one counter: tokens in, tokens out, failed and repeated calls, seconds. Price = list price on the day. Set-up work is counted as the number of repairs and settings changed, because Claude's hours are not an engineer's hours.

**Pays off from** = questions a month at which a graph earns back its first year:

(extra set-up over plain search + one build + 12 updates) / (12 x (extra right answers per question x $5 - extra AI cost per question))

$5 is our assumption for looking up one answer by hand: 10 minutes at $30 an hour. Set-up is shown for 5, 10 and 20 days of an engineer at $800 a day, also our assumption. A reader can put in other numbers.

## Ranges

Every question belongs to one group: its first supplier, contract or notice. We draw the groups again at random 10,000 times and take the variance of the gap. To that we add the variance between the builds (sample variance divided by the number of builds). The spread is the square root of the sum. For "same answer" and "dependable" only the groups are drawn again, because those measures already compare builds. The range is the gap plus or minus a factor times that spread: 1.645 for the 90% range, 2.72 for "better" and "worse" (ten comparisons), 2.73 when the five are compared with each other. A framework with only one build gets the largest build spread seen in the others: the full variance of one build, not divided by 3. With two builds we use that borrowed spread too if it is larger than its own.

**Two more builds for Wikontic** are decided on the money alone, before anyone sees its scores on the hidden questions.

## Settings, the same for all

One gateway passes every call to the AI model: lowest thinking level, no randomness setting (Claude Haiku 5.5 refuses it), saved replies off for repeats, every call counted. DeepSeek runs outside its peak hours, when it costs half.

**One pass each, no loops:**

| System | How it answers |
|---|---|
| GraphRAG | Its "local search" |
| HippoRAG 2, LinearRAG, Lightfoot | The maker's normal question mode |
| Wikontic | One question to the graph, one answer; its mode that splits a question into up to five rounds is off |
| Database | One query written by the AI; one more try only if the query fails to run |
| Keyword search, and combined search (keywords plus meaning, best hits sorted again) | One search with the question as it stands, then one answer |
