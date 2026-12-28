# 16 - Data for the framework study

*First proposal. What counts now stands in the goal (`plan/GOAL.md`) and the design (`plan/DESIGN.md`). One piece of advice below was not taken: we do not finish the link list first. Linked questions use only suppliers that already have a company number.*

> **Final main set (December 28, 2026, after the first review):** 2,717 records, 620,972 tokens. The 641 slavery-register entries of sister firms were left out, because no question uses them. Where this note says 3,358 records or 834,571 tokens, it describes the draft before that cut. Counted again with `work/scripts/v2_data/count_supply.py`: 176 matched suppliers with a contract or a notice also have payments, a company record or a payment report (two-record questions); 59 can carry a question on three or more records. The smallest CorporateBench firm holds 353 made-up e-mails and nothing else.

Date: 2026-12-27 (New York). No framework and no paid model was run. All sizes are our own counts.
Tokens were counted with the public `o200k_base` tokenizer. Another model's count will differ a little.
Scripts: `work/scripts/v2_data/`. No answers to example questions are shown here.

## Corrections, December 28, 00:05 New York
Three faults in the first build were found and fixed; all counts below are from the new build.
1. The filter for phone numbers also wiped money amounts (about 300 texts). It now matches UK phone numbers only, and was tested on 9 cases.
2. In two register quarters (2025-26 Q3 and Q4) the council had renamed its columns, and our script lost contract titles, departments and dates. It now matches names whatever their spelling. Every field was checked for each quarter.
3. One more quarter had lost its "route to market" for the same reason.
The broken pound signs in two quarters stand in the council's own files. They stay in, as real mess.
A way round the incomplete groups: name the contracts in the question ("of the suppliers of contracts A, B and C, which pays latest?"). Then only those suppliers must be linked.

## Answer

1. **Main corpus: "Trafford suppliers", medium size.** 3,358 short texts, 3.41 million characters, **835,000 tokens**. It joins one council's contracts, public notices, payments, company records, slavery-register entries, payment reports and ownership records.
2. **Second data set: CorporateBench** (Apache 2.0, EMNLP 2026 Findings). Its smallest firm has 353 documents and 117,000 tokens; the next has 3,925 documents and 1.36 million tokens. 750 questions per firm, with answers computed from a known graph.
3. **One job must come first: finish the link list.** Only 87 of the 176 suppliers in the latest contracts register are tied to a company number today. Without the rest, 1- and 2-hop questions are safe, but 3- and 4-hop questions are too few.

## 1. The corpus

### What we added today
The earlier note found only 3 Trafford notices in a national sample. A keyword search fixed this:

| Source | Search hits for "Trafford" | Kept |
|---|---|---|
| Contracts Finder | 658 | 388 (buyer is Trafford Council or its buying office, STAR) |
| Find a Tender | 386 | 359 downloaded, 358 usable; the site slowed us down and 28 are missing. 161 have Trafford or STAR as buyer |

Together: 549 Trafford or STAR notices from 2015 to 2026. 267 name a winner. 34 titles appear on both sites, so some contracts are described twice.

### Parts and sizes

| Part (one text per...) | Small: texts / tokens | Medium: texts / tokens | Large: texts / tokens |
|---|---|---|---|
| Contracts register (contract per quarter) | 220 / 34,570 | 453 / 69,668 | 1,921 / 280,369 |
| Contracts Finder notice | 64 / 20,225 | 388 / 106,185 | 388 / 106,185 |
| Find a Tender notice | 51 / 21,644 | 161 / 56,679 | 358 / 229,062 |
| Company record (firm) | 230 / 26,783 | 366 / 41,910 | 839 / 87,274 |
| Slavery-register entry (supplier) | 108 / 41,484 | 147 / 50,904 | 147 / 50,904 |
| Slavery-register entry (other firms, same parent) | 0 | 641 / 213,599 | 831 / 307,947 |
| Ownership record (firm) | 30 / 632 | 39 / 822 | 41 / 862 |
| Payment-practice report (report) | 138 / 60,539 | 449 / 179,347 | 1,633 / 585,274 |
| Payments summary (supplier account per year) | 401 / 65,757 | 714 / 115,457 | 5,587 / 814,558 |
| **Total** | **1,242 / 271,634** | **3,358 / 834,571** | **11,745 / 2,462,435** |
| Characters | 1.03 million | 3.41 million | 9.28 million |
| Firms found in 2+ parts / 3+ parts | 230 / 200 | 367 / 355 | 840 / 368 |

The last row counts the company record itself as a part. Without it, 367 firms appear in 2+ of: payments, register, Trafford notices, slavery entries, payment reports. 47 are in all of the first three.

**What each size loses**
- **Small (0.27 million):** one register quarter, notices from 2024 on, one payment report per firm. No changes over time and almost no company groups. Good for a pilot and for the most expensive frameworks.
- **Medium (0.82 million):** two register quarters and two reports per firm. Loses older quarters and most small suppliers, so there are fewer distracting records. More register quarters could bring it to 1 million.
- **Large (2.42 million; 2.96 million if every payment report is kept):** mostly adds payments of unlinked suppliers and old reports. That is more noise, not many more long questions: 24 firms support pattern 3a in both Medium and Large.

**Every size loses single payment lines.** Questions on one invoice, on the largest line or on duplicates are not possible. Yearly and monthly totals are.

### How the names differ (367 firms in 2+ parts)

| Difference | Firms |
|---|---|
| Same spelling everywhere | 44 |
| Only capitals or punctuation | 98 |
| Only "Ltd", "Limited", "The" or similar | 177 |
| Really different names | 48 (13%) |

So most real mess here is light. The 48 hard cases are the interesting ones; mark them and report them apart.

**This share is probably too low.** Most links were made by matching legal names, so firms with very different names are more likely to be missing.

### Left out
- **CUAD contracts:** the parties are not Trafford suppliers, so they do not connect. They could be a separate test of long text.
- **Full slavery statements:** they belong to each firm. The open licence covers the register entry; we did not find it stated for the firms' own PDFs.
- **Free text is thin.** Notices are the only real prose (about 160,000 tokens in Medium). Council decision reports could add more. We did not check them.

## 2. Can a program prove the answers?

**Yes, for linked firms.** The key uses company numbers, which we remove from every text. A final check found no text still showing its firm's number.

| Supplier names | Total | Linked to one company number |
|---|---|---|
| Contracts register, 8 quarters | 326 | 151 |
| Trafford and STAR notices | 416 | 232 |
| Payments | 3,548 | 688 |

**How good is a link?** For 87 names, an exact legal-name match and a typed number could be compared. They agreed in all 87. But the earlier note found that 4.3% of names typed next to a number in notices look clearly wrong, so typed numbers still need a check.

**Why so many are unlinked:** we hold only part 1 of 7 of the company register. The other parts are over 100 MB together, so we did not download them. With names compared more loosely, 72 suppliers would be in all three main parts instead of 47.

### Eight example patterns

A hop here means one more kind of record that must be opened and joined. "Separate" counts different firms or supplier groups. **Use the separate count for planning**: many questions on one firm are not independent.

| Hops | Pattern | Medium: questions / separate | Large: questions / separate |
|---|---|---|---|
| 1 | What is the [end date, value, route, department] of contract C? | 852 / 213 contracts | same |
| 1 | What share of invoices did firm F pay late in the half-year to date D? | 1,347 / 229 | 4,899 / 229 |
| 2 | How much did we pay in year Y to the supplier of contract C? | 176 / 52 | same |
| 2 | When was the firm that won notice N formed, or what was its earlier name? | 330 / 99 | 402 / 124 |
| 3 | For the firm that won notice N: when does its present contract end, and how much did we pay it in year Y? | 88 / 24 | 88 / 24 |
| 3 | Among suppliers in group G (department, category or route), which pays its own bills latest? | 117 / 37 | not recounted here |
| 4 | Same as above, then: how much did we pay that firm in year Y? | 297 / 32 | not recounted here |
| 4 | Was the firm that won notice N formed after date D, does its contract still run, and how much did we pay it in year Y? | 109 / 31 | 158 / 46 |

**Three warnings**
1. **Group questions need a complete group.** If one supplier in the group has no link, the "latest payer" may be wrong. Every supplier is linked in only 7 of 96 groups in Medium, and 60 of 495 in Large. The two group patterns above are therefore mostly not provable yet.
2. **Company groups are thin.** "Contract, then parent, then sister firm, then payments" gives 26 questions but only 3 separate groups in Medium. Do not build the 4-hop set on ownership.
3. **The last pattern is partly artificial.** It joins four records but reads like three questions in one. A business reader should approve the wording.

**Fix:** download the full company register, then have a person check the suppliers still open in the register (at most 89 in the latest quarter). Freeze that list before any test. Also write questions whose firm carries different names in two parts.

Realistic target after the fix, in Medium: about 40 separate questions each for 1 and 2 hops, 25-40 for 3 hops, 20-30 for 4 hops. This is our estimate, not a count.

## 3. Giving records to text-only frameworks fairly

1. **One record, one short text, one fixed template.** Same files, same order, same bytes for all frameworks. Average texts are about 20-400 tokens (Find a Tender notices up to about 640), so most records fit in one chunk.
2. **Plain "Field: value" lines with the source's own field names.** No linking words such as "this firm is also known as", unless the source says so.
3. **Keep the mess.** Do not correct names, dates or cut-off words. Remove only the official numbers and personal data.
4. **Never cut a record in two.** If a framework forces its own chunk size, record it. Give long notices the same split for all.
5. **Repeat the source and date in every text**, because chunks lose their file name.
6. **Say who did the sums.** Yearly payment totals are computed by us before indexing. No framework should be praised for that sum.
7. **Add two simple baselines on the same texts:** plain vector search, and keyword search. For Small, also the whole corpus in one long prompt if the model allows it.
8. **Frameworks that accept tables** may get the original table as an extra, separate run, never in the main comparison.
9. **Known bias:** templates make reading easy and repeat the same words. A framework may build one giant "Trafford Council" node. Report graph size and the biggest node.

## 4. Ready benchmarks for a second data set

| Set | Licence | Size | Questions | Verdict |
|---|---|---|---|---|
| **CorporateBench** (Aug 2026) | Apache 2.0 | 4 made-up firms: 353, 3,925, 26,492 and 232,692 documents | 750 per firm, 3,000 in total | **Use.** Answers come from hand-checked queries on a known graph; types are number, yes/no, date, name, list |
| EnterpriseRAG-Bench (May 2026) | MIT | about 512,000 documents, one made-up firm | 500 | Runner-up. Too big whole; only about 80 questions clearly need several documents; needs a model as judge |
| OrgForge (Mar 2026) | MIT | 22,530 records, one made-up firm | 78 | Too few, and unusual "what if" questions |
| EntLORE (Aug 2026) | CC BY-NC-SA 4.0 | 2,341 documents | 907 | Best fit in design, but non-commercial |
| HERB (2025) | CC BY-NC 4.0 | 39,190 records | not checked | Non-commercial |
| FinReflectKG (2025) | CC BY-NC 4.0 (graph data) | S&P 100 filings | 555 in the multi-hop part | Non-commercial |
| KG-MuLQA (2025) | CC BY-NC-ND 4.0 | credit agreements | not checked | Non-commercial, no changes |
| Corporate GraphRAG benchmark (CEUR Vol-4321, 2026) | paper CC BY 4.0; no data link found in the paper | S&P 500 graph plus news | 4,998, of which 2,549 need 2-4 hops | Closest idea to ours. Its code or data would need a request to the authors |
| Narita et al. (Apr 2026) | not released when written | company documents | 100 | Watch |
| MultiHop-RAG (2024) | ODC-BY | news | not checked | Not business records |

Licences are as shown on each Hugging Face page, read today. The Narita and CEUR rows come from the papers.

**Cautions for CorporateBench (we opened two firms)**
- **Many answers are "0", "no" or an empty list.** In the "integrated" questions this is 219 of 250 for StreamVibe and 102 of 250 for Zenith. A system that always says "none" would score 88% on the first. Use a balanced sample and report empty answers apart.
- After removing such answers, 494 of 750 remain for Zenith and 403 of 750 for StreamVibe.
- Questions carry no hop label. Some carry a number of conditions (2 to 4). We would have to label hops.
- Many questions ask "how many in the whole corpus". Retrieval frameworks are weak there by design.
- The text is made up by a model. It is a clean control, not real mess.
- One search found no published results of these frameworks on it.

## 5. Personal data and licences

- **Payments:** redacted lines are removed. 718 supplier names with no business word and no company number were also left out, because they may be private people. This is a rough rule and also removes some real firms.
- **State of the drafts; the curated set was read by AI, not by a person:** 88 of 326 register names and 74 of 416 notice names have no business word. We did not look at them one by one; sole traders may be among them.
- **Officers' names:** contract managers, statement signers and notice contacts are not in the texts. Names found in the notice texts were masked in the curated set.
- **Raw downloads still hold public contact names and e-mails** (Find a Tender). Do not publish them. The saved package `draft_inputs.tar.gz` holds them without those fields.
- **Care contracts** can point to a small home by street name. Do not write questions about single homes.
- **Licences:** Trafford, both notice sites, slavery register and payment reports: Open Government Licence, which does not cover personal data. Trafford and Find a Tender state no version, the others v3.0. Ownership: CC0. Company records: "Creative Commons Attribution"; the licence page itself was blocked, so confirm before publishing. Details: `paper/licences-data.md`.
- **Our own set can be published** with source lines, after the checks above.
- **Models may know the big firms.** Ask every question once without the corpus and report that score.

## Limits
- The payment-report file we hold was cut at 100 MB, so some reports are missing.
- The ownership source gave a parent for only 41 linked firms.
- The slavery register is one year (2025). Older years could add parents.
- Counts of questions are counts of possible slots. Each question still needs a unique contract or notice title and a check of the answer.
- Search for benchmarks was short: Hugging Face and web search. We may have missed some.

## Files
- Build: `build_corpus.py`, then `measure_corpus.py`; link check: `check_links.py`; pulls: `pull_*.py`, `resume_fts.py`.
- **Use the curated records:** folder `dataset/` in the private storage (see `work/DATA.md`), made by `curate_dataset.py`.
- The drafts lie in `draft_records/` there. They also hold the hidden numbers and are needed only to make the curated set again.

## Sources
CorporateBench: https://huggingface.co/datasets/epiq-ai-labs/corporatebench , https://arxiv.org/abs/2608.27391
EnterpriseRAG-Bench: https://huggingface.co/datasets/onyx-dot-app/EnterpriseRAG-Bench , https://arxiv.org/abs/2605.05253
OrgForge: https://huggingface.co/datasets/aeriesec/orgforge
EntLORE: https://huggingface.co/datasets/Akrin-scitix/EntLORE
HERB: https://huggingface.co/datasets/Salesforce/HERB , https://arxiv.org/abs/2506.23139
FinReflectKG: https://huggingface.co/datasets/domyn/FinReflectKG , https://arxiv.org/abs/2510.02906
KG-MuLQA: https://huggingface.co/datasets/gtfintechlab/KG-MuLQA-D
Corporate GraphRAG benchmark: https://ceur-ws.org/Vol-4321/paper_7.pdf
Narita et al.: https://arxiv.org/abs/2604.02640
MultiHop-RAG: https://huggingface.co/datasets/yixuantt/MultiHopRAG
Contracts Finder: https://www.contractsfinder.service.gov.uk/ ; Find a Tender: https://www.find-tender.service.gov.uk/ ; GLEIF: https://api.gleif.org/api/v1/lei-records
