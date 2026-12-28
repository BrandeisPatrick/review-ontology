# 06 - Naturally messy business data we may use

Date: 2026-12-27. Full comparison: `06-datasets.csv` (53 sets). Licences: `../licences/data.md`.
All figures below come from our own profiling of downloaded samples unless marked "maker figure". No model was used.

## Answer

**The "hide the official number, use it as the answer key" idea works, with two repairs.**

| Role | Pick | Why | Runner-up |
|---|---|---|---|
| Track A: clashing tables | **Trafford Council**: spend ledger + contracts register, joined to Contracts Finder, Find a Tender, Companies House, GLEIF | One real buyer, one real ledger with VAT numbers, open licence, real money | USAspending (much tidier; reuse terms not found) |
| Track B: free text | **CUAD**: 510 real contracts with lawyers' answers | CC BY 4.0, checked answers exist | CFPB complaint texts (CC0) |
| Clean set, we add the mess | **AdventureWorks**: 71 tables | MIT licence; has customers, vendors, orders and staff | Contoso V2 (MIT, not opened) |

Repairs: (1) the official numbers contain errors, so the answer key needs checking first; (2) ledger and register carry different numbers (VAT, company number), so the link between them needs a small hand-checked list.

## Correction by the main session (2026-12-27, 18:49)

The HC-One example below is incomplete. The same supplier also appears under a second VAT number (243 lines, GBP 295,601) and on 27 lines with no number (GBP 51,201, name "HC-ONE NO.1 LIMITED"). All 11 names together: GBP 1,342,402. A key built on one VAT number would have marked right answers as wrong.
Check of the whole ledger (`scripts/checks/closed_answer_key.py`): 102 VAT numbers have 2+ names; for 81 of them no look-alike name sits under another number or without a number. Only those may be used without a person's check. 550 more suppliers have one name, 10+ lines and a complete key. "Look-alike" is a rough name rule and can miss renamed firms.

## Track A: one buyer's supplier data

### Spend ledger
Source: https://www.data.gov.uk/dataset/expenditure-exceeding-500-gbp-supplier-spend (three files, April 2024 to November 2026).

| Measure | Result |
|---|---|
| Lines / total | 604,646 lines, GBP 1.58 billion as published |
| Supplier names / internal supplier IDs / VAT numbers | 3,551 / 3,514 / 2,135 |
| Lines without a VAT number | 72.3%, written as "NA" (looks filled to a naive check) |
| Share of non-redacted money with a VAT number | 49.6% |
| VAT numbers with 2+ names | 5.8% of numbers, **25.9% of the money** that has a VAT number |
| VAT numbers with 2+ supplier IDs | 4.9% (104 groups, 274 IDs) |
| Names cut off at 35 characters | 291 |
| Invisible odd spaces in names | 761 lines |
| Exact duplicate lines | 24.5% |
| Lines marked "Redacted" | 16.2% |
| Free text ("Purpose") | short: median 20 characters |

**A business question with a checkable answer.** "How much do we spend with HC-One?" The lines under one VAT number add up to GBP 995,601, across 10 names and 11 supplier IDs, one of them "Meridian Healthcare Ltd". The largest single name shows only GBP 231,584.

**A trap to keep.** Removing the duplicate lines would cut that total to GBP 775,806. Many duplicates may be real: the same weekly fee for several residents on one invoice. We cannot tell from the file.

### Contracts register
Source: https://www.trafford.gov.uk/council-data-and-democracy/transparency-and-accountability/contracts-register . We opened eight quarters (2024-25 Q3 to 2026-27 Q2), 220-252 contracts each.

- **The columns changed twice**: 18-19 columns, then 31, then 28. "Supplier Name" became "Supplier". The company number column disappeared.
- **Company numbers are present on only 18-21% of rows** in the four older files, and on none in the newer four.
- **One file damaged the official number.** In 2025-26 Q2 every zero was lost: 5845701 became 584571. This hit 20 of the 20 comparable numbers that contain a zero.
- **The pound sign is destroyed on every row of two files** (2024-25 Q3 and Q4): the published value is `�449,900.00`.
- **Only 42 of 176 suppliers match the ledger by exact name.** 56 match after fixing case and punctuation, 99 after also dropping "Ltd" and similar words. 77 are left; 34 of those have a close name.

### Joined to national sources
Samples: 7,096 Contracts Finder and 7,700 Find a Tender award releases.

| Measure | Contracts Finder | Find a Tender |
|---|---|---|
| Supplier mentions with a Companies House number | 30.4% | 28.1% |
| Numbers with a bad format ("TBC", "N/A", a name) | 1.5% | 4.5% |
| Companies seen 2+ times that have 2+ spellings | 34.3% | 71.3% |
| Same, after removing case, punctuation and "Ltd" | 10.4% | 23.7% |
| Notice descriptions under 50 characters | 20.8% | 23.5% |

- **Same contract, two sites:** we found only 16 pairs. In 2 of the 15 with a value in both, the value differs (GBP 2.4 million against 0.33; 605,772 against 463,377). The supplier list differs in 3 of 16. Small sample.
- **Same company, several sources:** 7,300 companies appear in 2+ of five sources (the two notice sites, payment practices, gender pay gap, modern slavery). 23.8% have 2+ spellings; 13.5% after clean-up.
- **Old names:** number 01120437 is "Amentum Clean Energy" at Companies House and still "Wood Nuclear" at GLEIF.
- **Ownership:** 127 of 900 sampled suppliers have an LEI record.

### How good is the answer key?
We looked up 900 company numbers typed in notices (1,071 names) at Companies House. Nine were not on the live register.

| Typed name against the register | Share |
|---|---|
| Same, or differs only in case, punctuation or "Ltd" | 81.8% |
| A former legal name | 3.5% |
| Close spelling | 4.0% |
| Trading name or longer form | 6.3% |
| Clearly different | **4.3%** |

The last group mixes trading names with wrong numbers (Pollard Thomas Edwards carries the number of "Poroban Limited"). Our sorting rule is rough and puts a few harmless cases there ("AFJ Ltd"). A person should check this group before it counts as truth.

### Limits of Track A
- **A VAT number marks a VAT group, not one legal firm.** Good for "how much with this group", wrong for "which legal entity". Manchester City Council's number also covers many schools.
- One council is one buyer. It shows the method, not every industry.
- The link from register to ledger has no shared number. Plan a hand-checked list for the 77 unmatched suppliers.
- We found only 3 Trafford notices in our Find a Tender sample. Pull all Trafford notices before counting on this join.
- Personal data: drop officer names, and any supplier that looks like a private person.

## Track B: contracts as free text
Source: https://huggingface.co/datasets/theatticusproject/cuad

- 510 contracts, 26.8 million characters; median 33,425, longest 338,211. Reading all of them once is a real cost: plan a sample of 50-100.
- Lawyers' answers in 40 columns, such as expiry date, renewal, liability cap (present in 54%), change of control (24%).
- Mess: 28.4% contain blanked-out markers; at least seven date patterns even in the answer column; 35% have no expiry answer; about a third have broken spacing.
- **Weak points:** published years ago, so models have probably seen it. Few firms recur (62 of 905 party strings appear in 2+ contracts, some of them just "Company"), so it tests reading more than linking.

**Runner-up: CFPB complaints.** The regulator stopped publishing new complaint texts on 14 August 2026; an archive covers December 2011 to that date (https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/cfpb-consumer-complaint-database-narratives-archive/). In the March 2026 file, 21,640 of 614,945 rows have text, and 10.9% of the texts are exact copies. The live API no longer returns texts. Labels are the consumer's own choice, so they are weaker truth.

## Clean set where we add the mess
AdventureWorks (https://github.com/microsoft/sql-server-samples): 71 tables, 104 vendors, 19,820 customers, 31,465 sales orders.

- Models know this set well. Replace names and numbers before use.
- **Add mess at the rates measured above**, not at invented ones: about 6% of suppliers with 2+ names, 80% of company numbers missing, zeros lost from numbers, names cut at 35 characters, renamed columns between periods.

## Why not the others
- **USAspending is tidier than expected.** 7.3-13.2% of company IDs have 2+ raw names, but only 2.0-8.4% after clean-up. One system already standardises it. Old records carry a D&B notice limiting bulk reuse.
- **North and West Northamptonshire have the best mess**: vendor names like "ALDERWOOD LLA LTD#7" and "OLYMPUS CARE SERVICES LIMITED#1 (DO NOT USE)", and two councils sharing old vendor numbers. But West's site forbids commercial use without written permission, and we found no licence for North. Usable only if they say yes; asking them needs the owner's OK.
- **Blocked by a NonCommercial licence:** Olist, SALT, CRMArena-Pro. **Business licence needed:** OpenSanctions.
- **Private people:** NC voter file, Enron.
- **Chicago and San Francisco payments** are too tidy.
- **Classic matching sets** cover products and papers, not companies, and their data licences are unclear.

## Decisions this needs in the plan
1. Report results by group ("same VAT group") and by legal firm separately.
2. Freeze a hand-checked answer key before any test, and publish its error rate.
3. Do not count duplicate removal as "right" for the ledger.

## Slips in this work
- We downloaded the OpenSanctions file whole (1.19 GB, twice) because the server ignored our size limit. That broke the 100 MB rule. We kept 30 MB and did not use it.
- The Contracts Finder date filter returned other dates than asked (a 2019 query gave 2019-11 to 2022-10). Check paging before the real pull.

## Could not check
- **SEC EDGAR, Exhibit 21:** HTTP 403. The SEC wants a contact address in each request, and we do not send the owner's.
- **SAM.gov, TED legal notice, NHTSA, Companies House licence page:** blocked or empty.
- **USAspending licence and subawards:** no licence text found; our custom download failed.
- **University of Leipzig matching sets:** the site did not answer.
- 311 data, JRC sets, most OCDS publishers, SBA PPP file: not opened.
- Whether the HC-One VAT group matches the legal group today.
- Whether other councils publish VAT or company numbers in their spend files. We opened about six of 145 catalogue hits.

Scripts and samples: work/06-messy-data/ (temporary; copy `scripts/` to the repository if you want to repeat this).
