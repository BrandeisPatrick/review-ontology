# Which ontology should you use for messy business data?
Plan for a review and a side-by-side test. Written December 27, 2026. **Proposed, not yet approved.** Nothing has been run or spent.

An **ontology** is an agreed list of things and relations (customer, contract, "belongs to"). A **knowledge graph** stores business facts using such a list, as linked things instead of separate tables.

# Page one

**Question.** Which ready-made ontologies are worth their cost on messy business data, for which situation, and when should a business not bother?

**What we do.** Review the business ontologies that pass five written rules. Then test three of them (schema.org, gist, FIBO), plus a purchasing specialist (ePO), against no ontology and a small home-made one.

**Data.** 264 business questions. Two thirds use real mess: a UK council's 604,646 payments, its contracts, and public company records. One third uses a clean sample company with mess we add.

**Methods.** Every version gets the same data, model and effort, and is built 5 times. Claude builds and answers; a program scores. DeepSeek, from another maker, repeats the main result. No training.

**Budget.** Hard stop at $250 for paid model calls ($40, $150, $60). We expect about $243; without the stop it could reach $766. Runpod $0. Practice results by 10 AM, December 28. Your time: 2 hours.

**Target.** Learn if a ready-made ontology is worth it, and which one. The choice "hardly matters" if they differ by under 5 right answers in 100, and very probably under 10. Stop if over 2% of our answer key is wrong.

**Reviewers.** Both AI critics back it. Manager: "Worth paying for", but "a sure winner is unlikely". Engineer: a "fair, affordable test", but ontologies "may help more with vaguer, everyday questions".

**Your call.** Approve the goal, the $250 limit and the "hardly matters" rule, and strike any sample question a business would not ask. Or approve only the first $40. You may also check 20 answers first.

---

# 1. What is known, and what is still open

| Source | What it shows | What it leaves open |
|---|---|---|
| OntologyBench, Dec 2026 (arXiv 2612.10226, university authors) | Human-checked ontologies raised right answers by 8.2 to 13.2 points. AI-built ones changed them by -2.4 to +3.0 points, none clearly different from zero. | Every ontology was written for its own data set. **No ready-made ontology is compared.** No human hours reported. Data licence is non-commercial, so we cite it and do not reuse it. |
| Insurance benchmark, 2023 (2311.07509) | 16.7% to 54.2% with a graph. | Weak evidence: 43 questions, small clean made-up data, one old model. The graph side knew role codes that the table side did not. All three authors worked for data.world, which sold this kind of product. |
| Survey of graph building with language models, 2025 (2510.20345) | Describes methods. | No side-by-side numbers, costs or business data. |
| Review of 174 studies, Oct 2026 (Zenodo 23599268) | Ontologies that guide language models; 130 studies isolate the effect. | Only 7 in finance or business. FIBO in 1 study, schema.org in 6, gist in none. No fields for cost, upkeep or who paid. |

**Is it still open? Yes, but narrower than hoped.** We found no study that puts two or more ready-made business ontologies on the same business data with the same model, and none that reports what they cost to set up and keep. We will use the 174-study list with credit and not repeat it.

**Signs that the choice may hardly matter.** Two complete ontologies differed by about 2 points in one study (2610.23317); how the system used them made 44 points of difference. In a small study plain written rules did as well as an ontology (78.9% against 78.6%). So "do not bother" is a live result, and the test must be able to find it.

# 2. The review: what "all" means

"All" = every ontology that passes five written rules: covers a business topic, or is a very general ontology used in business; can be downloaded; states a licence (or is marked "none stated"); was updated in the last three years or is a formal standard; has English documentation. Ontologies you named that fail a rule, such as GoodRelations (last changed 2011), stay in the table and are marked as such. We expect 25 to 40 in the table.

**Search 1, names of ontologies:** registries (Linked Open Vocabularies, OBO Foundry, W3C, OMG, GitHub) plus papers. Trial: 1,802 records, used only to find names.

**Search 2, measured evidence, 2005 to 2026:** OpenAlex, Semantic Scholar, arXiv, DBLP, plus the 174-study list, reference chasing, and a separate table for vendor sources. Six word groups, for example: *(ontology OR "semantic layer") AND ("text-to-SQL" OR "question answering" OR GraphRAG …) AND (enterprise OR business …)* and *ontology AND ("maintenance cost" OR "development effort" OR "return on investment" …)*. The full strings are in the repository.

<!--fig:funnel-->

Of 100 records read as a random sample on December 27: 7 direct evidence, 10 side evidence, 6 unclear, 77 out. So we expect about 190 direct studies before full reading (range 90 to 360).

**In:** uses an ontology, semantic layer or graph with a defined structure; business data or a general study of ontology cost or reuse; reports a measurement; full text available. **Out**, each with a counted reason: off topic, not business, no measurement, ontology not what was tested, wrong type.

**Weak spot.** The search found only 3 of 7 business papers from the outside review. That is why we also import its list and chase references. Then we test the search again on a fresh list of 15 known papers, taken from other reviews and not used before, and print the score. Scopus and Web of Science need a paid licence and are not searched.

**Screening.** Two models from different makers read every title and abstract with the same rules; when in doubt, keep. You check 75 decisions without seeing the models' answer. We report how often they agree and follow PRISMA 2020, the standard checklist for reporting such reviews. Every study gets a grade: A (two or more independent fair comparisons agree), B (one), C (vendor-linked or weak), D (opinion).

# 3. The test

**Words used here.** *Set-up:* one way to organise the data. *Build:* one fresh attempt to make it. *Class:* one kind of thing in an ontology, such as "contract". *SQL:* the usual language for asking questions of tables.

## Seven set-ups
| Set-up | What it stands for |
|---|---|
| 1. Raw tables | Do nothing |
| 2. Clean tables + plain data dictionary | Clean the data, skip the ontology |
| 3. Small home-made ontology (at most 25 classes) | Write your own |
| 4. schema.org, business slice | The web's common vocabulary |
| 5. gist 14.1 | Small general business ontology (its maker sells consulting) |
| 6. FIBO, business part | Finance industry standard: companies, ownership, contracts |
| 7. ePO 5.2, public purchasing data only | A specialist for public purchasing |

Why these: they are open, alive, and cover the most of 19 plain business things we listed (ePO 14, schema.org 13, FIBO 13, gist 8; our reading of names, not a test). Four more get the cheaper **fit test** only: Common Core (built on BFO), GoodRelations, GS1 and the EU core set with W3C ORG. BFO, DOLCE and PROV-O name no business thing such as customer or invoice, so they are explained and not tested.

## Data
| Set | Size | Licence | How messy |
|---|---|---|---|
| Trafford Council payments (UK) | 604,646 lines, £1.58 billion, 3,551 supplier names | Open Government Licence | 72% of lines lack a VAT number; one supplier appears under 11 names and two VAT numbers; names cut at 35 characters |
| Trafford contracts register | 8 quarters, 220 to 252 contracts each | same | Columns changed twice; only 42 of 176 suppliers match the payments by exact name; one file lost every zero from its company numbers |
| Tender notices, Companies House, GLEIF | 14,796 notices sampled | open; Companies House terms to be confirmed | 24% of companies seen in several sources have two or more spellings |
| CUAD contracts | 60 of 510, lawyers' answers | CC BY 4.0 | Free text, blanked parts, seven date styles. Models have probably seen it |
| AdventureWorks sample company | 71 tables, 19,820 customers | MIT | Clean. **We add the mess**, at the rates measured in the Trafford files, and rename it because models know it |

53 data sets were compared by maker, licence, size and fit. The company records also include two public registers under the Open Government Licence: how fast large firms pay, and modern slavery statements. Popular sets such as Olist, SALT and CRMArena-Pro are non-commercial and stay out.

**The key idea: hide the official number, then use it to check.** Payments carry VAT numbers, and notices carry company numbers. We remove these from what the systems see and use them to know the true answer.

**The key must be complete, or it punishes right answers.** The care company HC-One shows why. One VAT number finds £995,601. A second VAT number and lines without any number add £346,802 more. And that VAT number also covers a firm with another name, Meridian Healthcare. So the rule is strict:

- A **supplier** means one firm or brand under spellings that look alike. The VAT number only confirms it.
- It enters the test only if all names under that VAT number look alike, and no look-alike name sits under another number or without one.
- Of 102 suppliers with several names, 37 pass. HC-One does not, so the worst cases stay out of the test. Another 550 larger suppliers have one name and a complete key.
- Sister companies with unlike names are asked about only where an official company record in the data names the parent.

<!--fig:hcone-->

## Questions: the "core business value" test
Core business value = extra right answers, compared with no ontology, on questions a simple report cannot answer. We do not measure profit.

132 question types, each asked in two versions (264 questions). One version spells out what is meant, such as "yearly value, not full value". The other uses everyday words, and a short glossary that every set-up gets fixes the meaning. We show the results for each version apart. Six families count, all with equal weight. The seventh is a control where an ontology should not help. 

| Family | Types | Data | Mess | How the answer is proven |
|---|---|---|---|---|
| Control: routine reports | 12 | Council payments 6, sample company 6 | half real | Count in the published file |
| Customer and supplier records | 20 | Council payments, contracts register and tenders 10, sample company 10 | half real | VAT number, complete keys only; notices; duplicates we planted |
| Spend | 20 | Council payments, contracts register | real | VAT number, complete keys only; register values |
| Supplier risk | 20 | Contracts register, payments and company records 10, sample company 10 | half real | Dates and status in the records; original tables |
| Contract duties | 20 | Contracts register 10, contract texts 10 | real | Register dates; lawyers' answers |
| Ownership and exposure | 20 | Company records, payments, contracts register and tenders | real | Parent company named in an official record |
| Product and traceability | 20 | Sample company | added | Original tables |

Real mess: 86 types. Added mess: 46. The report gives the verdict for real mess alone as well.

**Does cleaning decide the result?** All set-ups except raw tables get the same cleaned data. A question that cleaning alone settles cannot show whether an ontology helps. So we use one test: **after perfect cleaning, could two sensible maps of the same data still give different answers?** Examples: contract value or money paid; first end date or last possible one; ordered, received or rejected units.

- Two AI helpers mark every question type separately, before the freeze. Only types that both mark "yes" are scored. The others are dropped. The control group stays at 12, so the total stays at 264 questions.
- We write questions until 120 types pass. Fewer than 80 in total, or fewer than 10 in any family: we stop and ask you.
- This makes "worth it" sound bigger than it is, because plain questions gain nothing. So beside every verdict we print the gain over all question types, plain ones included, and the payback table uses that smaller number. Most firms ask far more plain questions than we do, so we print that table a second time for a firm where half of the questions are plain. There the gain is half as big.
- We also print how many questions the cleaned data can answer at all.

**How the questions and answers are made**

- The question writer sees the data but no ontology. Words that match one ontology's terms are replaced by plain ones.
- Two AI helpers write separate programs from the plain question alone. Where the answers differ, the question is repaired or dropped before any system runs.
- A third AI helper traces 150 random answers to the source rows, without the programs. More than 3 wrong: repair the whole key and trace again.
- Questions, answers and rules are then frozen with a digital fingerprint. The building step never sees them.
- **No person will have checked the answers when the main test starts.** You check 20 of them later, without seeing which set-up gained. All system answers are stored, so a corrected key means free new scores, not a new run. If you want to check first, say so, and the main test waits for you.
- No question may need names linked by a person. If only a guess can link two files, the question is dropped.
- Customer complaints are not tested. No open ontology we read has a term for them, and the best public source stopped in August 2026.

## Same effort for all

- One cleaning and duplicate-merging step feeds set-ups 2 to 7. Raw tables get none.
- One model (Claude Sonnet 5.6) builds every set-up: 30 steps, $3 at most, no human help. The plain data dictionary gets the same effort. We report how often each ontology hits the limit.
- Each ontology is reached through the same term search, so a large one is not cut off. Every set-up gets the same add-on for sources and duplicates.
- Up to 15 own terms may be added, and they are counted. Data with no home goes to an "other facts" table that stays readable.
- One model (Claude Haiku 5.5) answers all questions in SQL: 10 steps at most. It sees only the finished tables with their names and definitions.
- Contract texts: Haiku reads each of the 60 contracts and fills the fields that the set-up defines. Raw tables get the full text with a word search.
- Everything is built 5 times, because one lucky map can beat a better ontology.

**Side check.** The same maps are also stored as a real graph and asked in SPARQL, the graph query language, because tables may hide the strength of a graph. One study found that how an ontology is used matters far more than which one it is.

## Measures
| Measure | Plain meaning |
|---|---|
| Right answers | Out of 100 questions. Beside it: wrong answers given with confidence |
| Data that fits | Share of filled cells with a fitting term in the ontology, and how many own terms were needed |
| One-year cost | Building, answering 1,000 questions a month, repairing the map after one upgrade, and a person's check. Shown with and without the person |
| Upgrade breakage | Terms lost per year in past releases. First count: gist lost 50% of its names from version 10 to 14.1; FIBO 12% in about five years; schema.org 0.2% in six years |

**Efficient** = no other option gives at least as many right answers at a lower one-year cost. We show this as one chart and do not blend the measures into one score.

**A person's check is an estimate.** The set-ups we test are made by AI without human help, and that price is measured. A company would also want a person to check the map. For 100 mapping rules that is about $1,600 to $7,800: 16 to 25 minutes a rule (one person, ten mappings; the only measured figure we found) at $59 to $187 an hour (US wages and contractor rates).

**When does it pay?** The report shows a table for wrong answers that cost you $1, $10 or $50. Example with made-up results: an ontology gives 8 more right answers in 100, and a wrong answer costs $10. On AI cost alone it pays almost at once. With the person's check it needs about 170 to 810 questions a month to pay back within a year.

## When we say what
Fixed now, never moved.

A **gap** is a difference in right answers, in points out of 100. The **95% range** is where the true gap very probably lies; the 90% range is a little narrower. **Ahead** means: best estimate 5 points or more, and the whole 95% range above zero, corrected because several ontologies are compared.

| Question | Verdict | Rule |
|---|---|---|
| A. Which ready-made ontology? | Pick X | X is ahead of both other ready-made ontologies and of clean tables |
| | X leads, but skip it | X is ahead of both others, and X itself meets the "not worth it" limits in B |
| | X leads, worth not proven | X is ahead of both others, and neither of the two rows above applies |
| | The choice hardly matters | All three gaps have a best estimate under 5 points and a 90% range inside 10 points |
| | Cannot tell | Anything else |
| B. Is a ready-made ontology worth it? | Worth it | At least one is ahead of clean tables with a data dictionary. We name each one that is |
| | Not worth it when used this way | For all three, best estimate under 5 points and top of the 90% range under 10 |
| | Cannot tell | Anything else |
| C. Ready-made or your own? | Take the one that is ahead | The best ready-made one against the small home-made one, same meaning of "ahead" |
| | Choose on cost | Best estimate under 5 points and 90% range inside 10 points |
| | Cannot tell | Anything else; the costs are shown beside it |
| D. The purchasing specialist (ePO) | Side finding only | Judged on the public purchasing questions; never changes A, B or C |
| E. One situation, such as spend | A likely pick | In that family alone, one is ahead of both other ready-made ontologies and of clean tables. Marked "likely", never "proven" |
| | No evidence of a difference | Anything else: start with the cheapest one that has the terms you need |
| F. Does the second model confirm it? | Confirmed | For a pick or "worth it": the same ontology comes out ahead in the best estimates. For "hardly matters": no gap reaches 10 points in its best estimates. For "not worth it": no gain reaches 5 points |
| | Not confirmed | Anything else. The second model's numbers are always printed beside the verdict |

If A says the choice hardly matters, but B holds only for some ontologies, we name the cheapest of those. **Cheapest** always means the lowest one-year cost with a person's check included. Every verdict is printed with its range. The headline uses all scored question types. If the result on real mess alone points the other way, we print "not firm".

**Why 10 points?** That is one more right answer in ten. It is a choice, and it is yours to accept. A narrower line would need far more questions than this budget allows. The price: if one ontology is truly 5 points better, we would still say "hardly matters" in about 25% to 32% of cases.

<!--fig:verdict-->

**How sure we can be.** Simulation only, with guessed noise; the practice round measures the real noise.

| If the truth is | Chance that we find it, 120 types | At the minimum, 80 types |
|---|---|---|
| Ready-made ontologies add 8 points over clean tables | 75% to 83% | 58% to 69% |
| They add nothing | 80% to 89% | 60% to 74% |
| All three are equal | 63% to 78% | 32% to 52% |
| One leads by 10 points | 59% to 71% | 36% to 50% |
| One leads by 7 points | 22% to 31% | 12% to 18% |

If the noise is bad, the first column falls to 48%, 49%, 16%, 26% and 8%. The second model nearly always agrees when a verdict is right, except for "they add nothing", where it confirms 62% to 72%.

So we will probably learn whether an ontology is worth it. Which one is best is harder: a small lead will end as "cannot tell". For one situation the range is about ±12 to ±17 points, so a pick per situation will be rare: even a true 20-point lead is found only 44% to 64% of the time. There the guide leans on facts that need no statistics: which terms exist, what it costs, how often it breaks.

**Option for firmer odds:** 8 builds instead of 5, for about $80 more. A 10-point leader would then be found 74% to 88% of the time.

# 4. Sample questions

The sample questions stay private until the test is finished, so that no tested model can have seen them.

# 5. Steps, cost and time
| Step | What | Expected | Limit |
|---|---|---|---|
| 1. Practice | 40 practice questions on all data, 7 set-ups, 2 builds; title screening | $37 | $40 |
| 2. Main test | 264 questions, 5 builds; fit test for 4 more | $146 | $150 |
| 3. Second model and graph check | DeepSeek builds and answers for clean tables, home-made, schema.org, gist and FIBO, 3 builds; SPARQL check, 2 builds | $60 | $60 |
| Total | | **$243** | **$250** |

- "Expected" holds a 15% reserve. Without the stop, the range would be $108 to $766, because nobody has measured these exact questions. The practice round shows the true price before step 2.
- If money runs short, we cut in this order: fit test, ePO, second build of the graph check. If that is not enough, we stop and ask. Baselines, the 5 builds and the second model are never cut.
- If prices turn out lower, the money left in step 2 buys more builds, up to 8. This is decided on noise and price only, before looking at any gap.
- Assumed for one question: 7 steps, about 12,000 tokens (word pieces) of fixed text, 1,200 per result. Haiku 5.5 about $0.007, DeepSeek about $0.008, one build with Sonnet 5.6 about $1.
- Runpod: $0. Building and scoring run on this machine (4 cores are enough, since models run elsewhere).
- Optional extra: does a stronger model make the ontology unnecessary? Buyers will ask. Sonnet 5.6 on half the questions, about $90, not in this approval.

**By 10 AM on December 28 we promise:** the full search, run and screened by the models; data and answer key built and frozen; the practice round done and checked by two critics. The main test starts in the night if the practice round passes, but its results may come later.

**Your time: about 2 hours.** Tonight 10 minutes for the sample questions. Later 20 minutes for 20 answers, 60 minutes for 75 screening decisions, 30 minutes for 8 study summaries. If you strike more than 8 of the 42 sample questions, we rewrite the whole list before the main test.

# 6. The report

- About 18 pages, plus up to 12 pages of appendix. Page 2 is a stand-alone guide: at most 7 situations, each with a pick or "no evidence of a difference", the cost, "skip it if" and how sure we are.
- Its place: your manuscripts repository, on a new branch, after your yes to the finished text.
- Best second place: a talk at the Knowledge Graph Conference (New York, May 3 to 7, 2027; **300 words due January 15, 2027**). It does not clash with a public report.
- Two others want unpublished work, so **choose before the report goes public**: California Management Review Spotlight (3,000 to 4,000 words, $150) and the ESWC 2027 industry track (4 pages, due March 18, a non-academic author, attendance). We suggest the public report plus the talk.
- arXiv's computer science section takes reviews only after a journal or conference accepted them.
- The report says plainly that Claude, an Anthropic model, built the set-ups, answered questions and helped to write, and that AI critics are not peer reviewers.

**Starting guess for the guide, from reading only (the test may overturn it):**

| Situation | First look | Why |
|---|---|---|
| Product and shop data for the web | schema.org | Widest use, very stable; has no contract class |
| Contracts, ownership, regulated finance | FIBO, one slice | Rich on companies and contracts; no order or invoice; very large |
| A small core for internal data | gist | 96 classes; no customer, supplier or invoice; names changed a lot |
| Public purchasing in Europe | ePO | Already holds 5.6 million contracts |
| Health, manufacturing | HL7 FHIR; IOF | Sector standards; not tested here |
| Totals from one clean system | None | Plain reports do this |

# 7. Alternatives we ranked lower

1. **Extend OntologyBench with ready-made ontologies.** Fastest, but its data licence is non-commercial and it tests no business mess of our kind.
2. **Review only, no test.** Costs nothing, but no source compares ready-made ontologies, so it could not answer your question.
3. **Test ten ontologies lightly.** Looks complete, but the noise would hide real differences.

# 8. Risks
| Risk | What we do |
|---|---|
| Result is "cannot tell" | Likely for small gaps. Noise is measured first; the range is always printed |
| One council is not every business | A second, commercial data set; advice is limited to the situations tested |
| Claude may know schema.org better than gist | Same term search for all; second maker; say it in the report |
| AI maps worse than an expert | Say so. This tests what a small team with AI gets, not the best possible |
| Answer key has errors | Two programs, 150 answers traced by a separate AI helper, your 20, published error rate; new scores are free |
| Shared cleaning hides the effect | Only questions that pass the "two sensible maps" test are scored; minimum of 80 types |
| The questions give the meaning away, which helps plain tables | Half of them use everyday words, with one glossary for all; results shown apart |
| The worst supplier mess is left out | Only 37 of 102 suppliers with several names have a key we can prove. Results may look better than life; the report says so |
| Added mess is not real mess | Rates copied from real files; natural and added mess reported apart |
| You are the only human checker | Stated as a limit |

# 9. What we could not check

- Companies House's own licence page (blocked); its data is listed as "Creative Commons Attribution" on data.gov.uk.
- The article behind the 174-study review (only its data package), and one 2026 thesis on business benefits of graphs (only its abstract).
- US company filings, SAM.gov and several paid standards (ACORD, ECLASS).
- Ownership data is thin: of 900 sampled suppliers, 127 have a public company record (LEI) and 33 of those name a top parent. The full sample holds 4,447 companies, so we expect about 160 with a parent and ask only about those. If there are too few, the family shrinks to 10 types and keeps its weight.
- Our sample held only 3 Trafford tender notices; we must pull all of them before relying on that link.
