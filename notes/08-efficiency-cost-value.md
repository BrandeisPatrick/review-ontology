# 08. Efficiency, cost and business value

Date: 2026-12-27. Reading and counting only. No model calls, no experiments.
Marks: **[opened]** = I read the source itself. **NOT CHECKED** = seen only in a search result or second hand. **[ours]** = our own sum or wording.

## 0. What this changes in the plan

1. **Do not score ontologies on "quality" metrics.** The structural scores (OQuaRE and similar) are inconsistently defined, and none says whether a business question gets answered. Use five measures (section A2).
2. **"The choice of ontology hardly matters" is a real possibility, so design the test to be able to show it.** OntologyBench: human-checked ontologies add 8.2 to 13.2 points; the solver's own AI-built ones add -2.4 to +3.0, none significant; correct joins and column mappings matter more than rich concepts. It does not test ready-made ontologies such as gist, FIBO or schema.org (word search of the full paper: no hits).
3. **Upkeep differs a lot and can be measured now, free.** From the public release files [ours]: gist lost 136 of its 270 names between v10.0.0 and v14.1.0 (50%), and v12 also changed the address of every term. FIBO's release-grade part lost 314 of 2,626 (12%) in under five years. schema.org lost 5 of 2,588 (0.2%) in six years.
4. **No trustworthy independent price for a business knowledge graph was found.** The best measured effort figure is tiny: 20.5 minutes per mapped activity, one author, ten activities. Give cost as a range and say so.
5. **Too few questions would make the test useless.** To have an 80% chance of seeing a 10-point gap between two ontologies we need about 150 questions; for a 5-point gap about 620. To claim a tie within 10 points: about 170; within 5 points: about 690 [ours, section D3].

---

## A. Measures

### A1. What exists

| Approach | What it gives | Problem for us | Source |
|---|---|---|---|
| ONTOCOM | Person-months from ontology size, a constant, an exponent and effort multipliers. Calibration set: size 35 to 10,000; effort 0.5 to 130 person-months | Calibrated on projects from about 2008, before language models. Constants not found in anything I could open. Sample later grew to 148 projects (NOT CHECKED) | Authors' slides [opened as page text] https://www.slideshare.net/slideshow/ontocom/7054887 ; 148-project abstract, NOT CHECKED: https://eprints.soton.ac.uk/351625/ |
| OQuaRE | 19 structural metrics mapped to a quality rating | "Harmonizing" paper: definitions conflict between papers, wiki and tool, sometimes with names swapped | [opened] https://www.scitepress.org/Papers/2022/110772/110772.pdf |
| OntoMetrics | Structural counts | Primary paper not opened. Same objection expected | NOT CHECKED |
| OOPS! | Catalogue of 41 modelling pitfalls; detects 33 | Looks only at the ontology's code, "without considering the ontology requirements or intended application context"; output needs manual review for false alarms | [opened] https://ceur-ws.org/Vol-4348/paper83.pdf (2026) |
| FOOPS! | Checks findability, access, reuse (FAIR) | Measures publishing hygiene, not usefulness | [opened] http://ceur-ws.org/Vol-2980/paper321.pdf |
| Competency questions | List of questions the ontology must answer; pass rate | Best fit for business readers. FIBO's own guide says every element should be used in at least one competency question | [opened] FIBO guide https://github.com/edmcouncil/fibo/blob/master/ONTOLOGY_GUIDE.md ; 2018 dataset of questions and queries https://arxiv.org/abs/1811.09529 |
| Coverage / "fit" | How far the ontology's terms match a body of text | The idea is old and sound: Brewster et al. 2004 count overlapping terms, and warn that precision and recall do not transfer simply | [opened] http://www.lrec-conf.org/proceedings/lrec2004/pdf/737.pdf |
| Ontology as a checker | Uses the ontology to catch wrong answers | On UniProt the curated ontology flagged more correct answers than data-derived or AI-made ones; on real agent answers its flags were "only marginally more precise than random flags" | [opened, abstract and introduction] https://arxiv.org/abs/2610.37809 |

**Reuse effort.** Evidence is thin and mixed.
- Uschold et al. 1998: reuse "is far from an automated process, and instead requires significant effort from the knowledge engineer". [opened] https://ksi.cpsc.ucalgary.ca/KAW/KAW98/uschold/
- Keet 2010: 52 participants, 18 ontologies, 24 hours. Groups starting from a foundational ontology (6 of 18) added more classes (not statistically significant) and significantly fewer new properties; the author judged the learning cost repaid. Groups chose their own arm, so it is not a randomised test. [opened] https://www.inf.unibz.it/krdb/wp-content/KRDB%20files/tech-reports/KRDB10-6.pdf (copying for commercial purposes not permitted; cite only)

**Mapping upkeep.** 521 commits in 35 open mapping projects: feature additions 44.4%, bug fixes 37.7% of the classifiable commits; address and namespace errors were the most common bug. [opened] https://ceur-ws.org/Vol-4292/UKG-paper2-long.pdf . A namespace change such as gist v12 falls in exactly that error class [our inference].

### A2. Recommended five measures

Do not blend them into one score. Call an ontology **efficient** if no other option gives at least as many right answers for less money. Show it as a cost-against-accuracy chart.

| # | Plain name | Formula | Unit | How a program gets it | Measured or estimated | Weakness |
|---|---|---|---|---|---|---|
| 1 | **Right answers** | correct ÷ all questions asked. Beside it: wrong answers given confidently ÷ all asked | % | Compare with a fixed answer key; "I cannot answer" is its own class | Measured | Only as good as the key and the question mix |
| 2 | **Data that fits** | filled cells in columns mapped to a stock term with the same or a close meaning ÷ filled cells in all in-scope columns. Beside it: number of home-made terms added | % and count | Read the mapping file; count non-empty cells | Cells measured; "close meaning" is judged, so check a sample blind | Rewards vague terms: "Thing" holds everything. Report exact and close matches apart |
| 3 | **Set-up bill** | model charges + (mapping rules × minutes per rule + repair rounds × minutes per round) × hourly cost | $ range | Tokens, rules and rounds from logs | Tokens, rules, rounds measured. Minutes and wage estimated | Not a human trial. Model effort may not track human effort |
| 4 | **Cost per right answer** | (model charges + computing charges for all questions) ÷ correct answers | $ per 100 right answers | Logs × that day's list price | Measured at stated prices | Prices move; also publish tokens |
| 5 | **Upgrade breakage** | terms our mapping uses that are gone in the later release ÷ terms our mapping uses, per year | % per year, and rules to edit | Compare two release files | Measured | Past is not future; misses changes of meaning |

The home-made baseline scores 0% on measure 5 by construction, because we control it. Say so: its upkeep is our own work, not free.

### A3. Upgrade breakage: first count [ours]

Counted from public git tags. "Lost" = class or property address present in the older release and absent in the newer one. "Name lost" ignores address changes.

| Ontology | From → to | Terms before | Lost addresses | Lost names |
|---|---|---|---|---|
| gist | v9.0.0 (2019-04) → v10.0.0 (2021-09) | 278 | 88 | 88 |
| gist | v10 → v11 (2022-04) | 270 | 32 | 32 |
| gist | v11 → v12 (2023-06) | 269 | **269 (all)** | 28 |
| gist | v12 → v13 (2024-07) | 246 | 76 | 76 |
| gist | v13 → v14 (2025-10) | 210 | 8 | 8 |
| gist | v14 → v14.1 (2026-04) | 211 | 0 | 0 |
| **gist, whole span** | v10.0.0 → v14.1.0 | 270 | all | **136 (50%)** |
| FIBO, release-grade files | 2021Q4 → 2022Q4 | 2,626 | 22 | 11 |
| FIBO, release-grade | 2022Q4 → 2023Q4 | 2,831 | 74 | 70 |
| FIBO, release-grade | 2023Q4 → 2024Q4 | 2,943 | 117 | 109 |
| FIBO, release-grade | 2024Q4 → 2025Q4 | 2,939 | 100 | 91 |
| FIBO, release-grade | 2025Q4 → 2026Q3 | 2,974 | 8 | 4 |
| **FIBO, release-grade, whole span** | 2021Q4 → 2026Q3 | 2,626 | **314 (12%)** | 281 (11%) |
| **schema.org** | 10.0 (2020-09) → 30.1 (2026-09) | 2,588 | **5 (0.2%)** | 5; 95 more marked "superseded" in 30.1 |

- Sources: https://github.com/semanticarts/gist , https://github.com/edmcouncil/fibo , https://github.com/schemaorg/schemaorg (tags and `data/releases`). gist's own notes confirm the v12 address change: https://github.com/semanticarts/gist/blob/v12.0.0/docs/ReleaseNotes.md . gist plans a major, breaking version about once a year and ships migration scripts for RDF data, not for queries: https://github.com/semanticarts/gist/blob/v14.1.0/docs/ChangeAndReleaseManagement.md , https://github.com/semanticarts/gist/blob/v14.1.0/docs/MajorVersionMigration.md
- Limits: schema.org's count includes list values. For FIBO, "release-grade" means files whose maturity label is Release; a term can drop out because its file was downgraded, not deleted. A user can also stay on an old version. FIBO with all files, drafts included, lost 746 addresses in 2022 alone.
- Method is in the appendix so the count can be repeated.

### A4. Turning set-up effort into money without false precision

| Input | Low | Middle | High | Source |
|---|---|---|---|---|
| US wage, database architect, per year, May 2025 | 86,240 (10th pct) | 139,500 (median) | 204,000 (90th pct) | [opened via fetch tool] https://www.bls.gov/ooh/computer-and-information-technology/database-administrators.htm |
| Per hour (÷ 2,080) [ours] | $41 | $67 | $98 | |
| Employer cost, × 1.43 [ours] | **$59** | **$96** | **$140** | Wages were 69.9% of private employer cost, $32.60 of $46.60, March 2026 [opened] https://fraser.stlouisfed.org/files/text/releases/ecec/ecec_20260612.txt |
| Outside contractor, "data architect", US federal ceiling rate, 976 listings, 460 vendors | $132 (25th pct) | $158 (median) | $187 (75th pct) | [opened, public data service] https://api.gsa.gov/acquisition/calc/v3/api/ceilingrates/?keyword=data%20architect (quartiles ours) |

- Federal listings with "ontologist" or "ontology developer" in the title are too few to use: $121, $180 and $175. Ceilings are maximum prices, not prices paid.
- **Only measured minutes found:** one author, already familiar with the catalogue, re-wrote ten mappings in 205 person-minutes: median 20.5, range 16 to 25. An open model then proposed the links at 0.79 precision and 0.93 recall. The kind of mapping differs from ours. [opened] https://arxiv.org/abs/2610.37242
- Worked example [ours]: 100 rules at 16 to 25 minutes, $59 to $187 an hour = **about $1,600 to $7,800**. Mapping time only. It leaves out meetings, access to data, clean-up, testing and approval, which practitioners describe as the hard part.
- Report wording to use: "between X and Y, driven mostly by the hourly rate and minutes per rule, which we did not measure". Round to two figures. Never print one number.
- Best cheap improvement: the owner takes the time while checking a random sample of about 20 rules. That is one reviewer, so label it so.

---

## B. Cost evidence: who paid

| Item | Number | Who made or paid | Worth |
|---|---|---|---|
| Neo4j "Total Economic Impact", 2021 | 3-year cost $1.00M present value, only licence ($330k a year) and half an administrator. ROI 417%. **No line for designing or building the model** | Neo4j paid Forrester; sells the database | Vendor-paid. Five interviews, blended into one imaginary firm. [opened] https://go.neo4j.com/rs/710-RRC-335/images/TEI%20of%20Neo4j%20FINAL.pdf |
| TigerGraph, same method | 3-year cost $3.47M, of which **79% is development staff** ($2.74M) and 21% fees; about six months of testing before production. ROI 600% | TigerGraph paid Forrester; sells the database | Vendor-paid, but useful against interest: people cost more than software. [opened] https://info.tigergraph.com/hubfs/Collateral/Forrester-TEI-TigerGraph.pdf |
| Stardog, same method | ROI 320%, $9.86M benefits | Stardog paid; sells the platform | Vendor-paid. Press release opened, study not. https://www.stardog.com/news/stardogs-enterprise-knowledge-graph-platform-delivers-up-to-320-percent-return-on-investment-according-to-independent-research-study |
| TheyBuyForYou (procurement graph, 2018-2020) | €3,279,240 total cost | EU public grant €2,925,693 | Independent record. Research project of many partners, not a company build. [opened] https://cordis.europa.eu/project/id/780247 |
| euBusinessGraph (company data, 2017-2019) | €3,601,500 total cost | EU public grant €3,099,900 | Same. [opened] https://cordis.europa.eu/project/id/732003 |
| NSF prototype open knowledge network, 2023 | $26.7M for 18 projects, about $1.5M each [average ours] | US public money | Independent record; research. [opened] https://www.nsf.gov/tip/updates/nsf-invests-first-ever-prototype-open-knowledge-network |
| "How much is a triple?", 2018 | $2 to $6 per hand-made fact; 1 to 15 cents if automated. Cyc: $120M | University of Mannheim | Independent, but the author calls many assumptions "questionable". [opened] https://ceur-ws.org/Vol-2180/ISWC_2018_Outrageous_Ideas_paper_10.pdf |
| CUAD contract labels | Over $2M estimated for 510 contracts, 9,283 pages, at an assumed $500 an hour | The Atticus Project | An estimate, not a bill. Shows the price of expert reading. [opened] https://arxiv.org/abs/2103.06268 |
| AI-built ontology, 2026 | Good open models "around $0.50 per unit"; chart runs from about $0.03 to $5. 2 to 55 minutes each | Two Hong Kong universities | Machine cost only, no human checking. [opened] https://arxiv.org/abs/2612.10226 |

"$10-20M and a team of 5 to 15" circulates in a vendor blog quoting a consultancy. Not usable.

---

## C. What businesses ask

### C1. Published sources of questions

| Source | Kind | Use |
|---|---|---|
| US audit office on spend analysis (GAO-04-870, 2004): what was spent, what was bought, from whom, by whom; suppliers "identical to each other but ... stored under different names" | Independent, US public domain | Spend, duplicates. [opened] https://www.gao.gov/assets/gao-04-870.pdf |
| EU eProcurement Ontology competency questions | Official list; mostly counts and totals | Spend, contracts, category trees. [opened] https://docs.ted.europa.eu/EPO/2.0.0/competency-questions.html |
| CUAD: 41 clause types, most phrased as questions | Lawyers | Contract text. [opened] https://arxiv.org/abs/2103.06268 |
| Basel Committee BCBS 239, 2013: exposure to one large borrower (para 46); by country or industry as of a date (50); single identifiers for legal entities, counterparties, customers (33) | Bank regulators | Ownership, time, joining. [opened] https://www.bis.org/publications/201301-guidelines-principles-effective-risk-data-aggregation-and-risk-reporting.pdf |
| FATF Recommendation 10: identify the beneficial owner, "understanding the ownership and control structure of the customer"; 25% given as an example threshold | Anti-money-laundering standard | Ownership chains. [opened, Hong Kong registry copy] https://www.cr.gov.hk/en/compliance/aml_cft/FATF/FATF_Recommendations.pdf |
| Beneficial-ownership query list (2023) | Practitioner blog | Shared owners, chains. [opened] https://world.hey.com/cos/bods-rdf-sparql-examples-for-various-beneficial-ownership-use-cases-284d6f73 |
| Insurance benchmark questions, Apache 2.0 | data.world, which sold a graph platform | Reporting, KPIs. [opened] https://github.com/datadotworld/cwd-benchmark-data |
| TPC-H: 22 reports, each with a stated "Business Question" | Database industry body | The plain-reporting control group. Check TPC terms before reuse. [opened] https://www.tpc.org/TPC_Documents_Current_Versions/pdf/TPC-H_v3.0.1.pdf |
| Manufacturing questions, incl. "Which suppliers have reject rates exceeding the plant baseline?" | Siemens software unit; sells such tools | Traceability. [opened] https://arxiv.org/abs/2608.24918 |
| US complaint database fields: product, issue, company, state, response | US regulator | Complaints. [opened] https://cfpb.github.io/api/ccdb/fields.html |

No independent ranked list of "top questions for a business knowledge graph" was found. Customer 360 lists found were all from vendors.

### C2. Eight question families

Wording is ours, in a manager's voice. **S** = the need is in a source above. **O** = our own addition, to be checked by a business reader.
Needs: J joining sources, D de-duplication, C contract text, T time, H hierarchy. "Plain" = do SQL or spreadsheets already serve it?

| Family and money at stake | Example questions | Needs | Plain? |
|---|---|---|---|
| **1. Routine reporting.** Monthly steering | How much did we sell by region last quarter? (S) / Who are our 100 largest-order customers? (S) / How many policies and claims do we have? (S) | T | **Yes. Do not bother** |
| **2. One view of the customer.** Cross-sell, service cost, bad debt | How many customers do we really have once duplicates are merged? (O) / What does this customer buy, owe and complain about, across all systems? (O) / Who are my best customers, counting the whole group? (S in part) | J D H | Partly: once records are merged, SQL is enough |
| **3. Spend.** Purchase price, supplier count | How much do we spend with each supplier under all its names? (S) / Where do we buy the same thing from several suppliers at different prices? (S) / What do we spend in this category, including sub-categories? (S) | J D H | Mostly yes after clean-up: GAO describes a data warehouse or spreadsheet |
| **4. Supplier risk.** Lost sales, stoppages | Which products stop if this supplier fails? (O) / Which suppliers miss quality or delivery targets? (S) / Which of our "different" suppliers share one parent? (S in part) | J D H T | No for chains; yes for simple scorecards |
| **5. Contract duties and renewals.** Unwanted renewals, missed rights | Which contracts renew in the next 90 days, and what notice must we give? (S) / Which contracts need consent if we sell this unit? (S) / Where did we pay more than the contract allows? (O) | C T J | No until terms are extracted; then a table serves the first two |
| **6. Ownership and exposure.** Fines, credit loss | Who ultimately owns or controls this customer? (S) / What is our total exposure to this group today? (S) / Do these two companies share an owner? (S) | J D H T | **No.** Chains of unknown length are the best case for a graph |
| **7. Product and traceability.** Recall cost, scrap | Which shipments contain this batch? (S) / What does this design change affect? (S) / Which products are the same item under different codes? (O) | J D H T | Partly; fixed-depth parts lists work in SQL |
| **8. Complaints and service.** Refunds, churn, regulator action | Which product and issue drive most complaints? (S) / Did we answer on time? (S in part) / Do complaints cluster on one supplier or batch? (O) | J T, free text | First two yes; third no |

**Do not bother when** the answer sits in one system, has a fixed number of joins, or is a total by a clean category. **The pattern to test:** value should appear where D, H and C meet J. Family 1 stays in the test as a control: if an ontology "helps" there, suspect the test.

### C3. How messy is real data? (for setting error rates honestly)

- US Postal Service, 2008: 9,560 potential duplicate suppliers, 3% of the supplier file. [opened] https://uspsoig.gov/sites/default/files/reports/2023-01/IS-AR-08-005.pdf
- Western Australia auditor: of 1,311 potential duplicates tested, only 93 were true (7%) [percentage ours]. Causes were changed names or bank details. [opened] https://audit.wa.gov.au/reports-and-publications/reports/management-of-supplier-master-files/what-did-we-find/
- So made-up test data needs **look-alikes that are not duplicates**, and we must count wrong merges as well as missed ones.
- Contracts: value lost averages 8.6% of contract value (9.2% in 2014), an estimate from a member body with Deloitte, which sells contract services. Interested parties. [opened] https://www2.deloitte.com/content/dam/Deloitte/us/Documents/Tax/us-tax-roi-of-contracting-excellence.pdf

---

## D. "Core business value" as a test

### D1. Definition to propose to the owner

*Core business value = extra right answers, compared with no ontology, on questions a spreadsheet cannot already answer (families 2 to 8), with family 1 shown separately.* It is a stand-in. We do not measure profit.

### D2. Weights we do not invent

1. **Main result: every family counts the same**, and every question counts the same within its family.
2. **Published-priority check.** A 2022 survey of over 150 companies scored use cases: data integration 294, relationship analysis 282, data aggregation 234, risk mitigation 194, asset inventory 172. Run by two bodies that promote graphs, on early adopters. Matching these to our families is our judgement, so fix it before any result. [opened, scores read from the chart page] https://zenodo.org/record/7804789
3. **Buyer-side check for families 3 and 4.** Deloitte's 2025 purchasing survey: 64% name supply-chain visibility and 61% supplier information sharing among the most effective risk strategies. [opened] https://www.deloitte.com/us/en/about/press-room/2025-chief-procurement-officer-survey.html
4. **All-weights check.** Try thousands of random weightings and report the share in which each ontology comes first. This is an established method (SMAA, 1998) made for cases where nobody states weights. [abstract opened] https://sal.aalto.fi/publications/abstracts/plah98.html
5. Always print the per-family table, so a reader can apply their own weights.

Proposed wording, numbers to be fixed in the plan before any run: name a winner only if it leads under equal weights **and** in at least 90% of random weightings **and** the gap is larger than the error margin. Otherwise report a tie.

### D3. When to conclude "the choice hardly matters"

Compare only the *ready-made* ontologies with each other here. Report the gain over no ontology separately.

Questions needed [ours; two ontologies on the same questions, assuming they disagree on 20% of them; one comparison, 80% chance of success]:

| Aim | 10 points | 5 points |
|---|---|---|
| See a gap this large | about 150 | about 620 |
| Claim a tie: any gap is smaller than this | about 170 | about 690 |

Error margin (95%) by number of questions, same assumption: 60 questions ±11 points; 100 ±9; 200 ±6; 311 ±5; 400 ±4.

- **Recommended rule:** with about 200 questions, call it a tie only if the error range between best and worst stays inside 10 points. Claim "within 5 points" only with about 700 questions. Fix this before the first run and do not move it.
- Several ontologies mean several comparisons, and questions from one data set resemble each other. Both push the numbers up. Measure the real disagreement rate in the first cheap stage, then set the final number.
- A small first stage can find large gaps. It cannot prove a tie.
- OntologyBench had 311 questions: its 8 to 13 point gains were clear, its gaps of 3 points or less were not (Table 24). https://arxiv.org/abs/2612.10226
- Repeated runs on the same questions do not replace more questions.

---

## E. When not to bother

| Evidence | Says | Interest |
|---|---|---|
| OntologyBench 2026 | On strong solvers, ontologies scoring below 0.50 **lowered** accuracy. Partly wrong joins hurt until join precision reached 0.80 | University authors. [opened] https://arxiv.org/abs/2612.10226 |
| dbt Labs 2026 | On questions its semantic layer covers: 98.2% and 100% right, against 90.0% and 84.1% for direct SQL (after adding some modelling). On questions needing too many joins the layer scored 0%, but said it could not answer | dbt sells the semantic layer; 11 questions only. [opened] https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026 |
| data.world 2023 | 16% to 54% with a graph; still only 36% to 39% on many-table questions | All three authors worked for data.world, which sells this; one model, one domain. [opened] https://arxiv.org/abs/2311.07509 |
| Hölsch et al. 2017 | A relational database beat Neo4j on analytical queries; Neo4j was faster on queries that do not filter on specific edge types | University of Konstanz; old versions. [opened] https://kops.uni-konstanz.de/server/api/core/bitstreams/21ae3491-e111-4cdd-baa7-39c04cc56798/content |
| Ontology comparison for text search, 2025 | Best graph set-ups got 18 of 20 right, plain search 12 of 20; graphs without the source text got 3 and 4 of 20 | 20 questions, one document. Too small to rely on. [opened] https://arxiv.org/abs/2511.05991 |
| Interviews with 19 practitioners, 2023 | "Was our knowledge graph successful? No. The reason for failure was more political." Users "preferred a table". People build "a knowledge graph of everything" with no use in mind | Academic; small sample. [opened] https://arxiv.org/abs/2304.01311 |
| Survey 2022, over 150 companies | That year's progress: 35.7% started a pilot, 15.6% put one into operation, 36.8% added uses, 11.9% no change. Biggest barriers: skills, then organisational inertia; vendor technology ranked last | Promoters of graphs. [opened] https://zenodo.org/record/7804789 |
| caBIG, US cancer data grid | About $350M spent by 2011; the review called it "overly complex and ambitious" and advised stopping most software work | **Second hand (Wikipedia); report itself not opened.** It was far more than an ontology project. https://en.wikipedia.org/wiki/CaBIG |

**Do not quote** "fewer than 15% of graph projects pass the pilot stage" or "67% of abandoned projects lacked skills". Both come from a vendor blog citing another vendor or an unnamed survey: https://atlan.com/know/ai-agent/knowledge-graph/enterprise-knowledge-graph-pitfalls.md

**Checklist for the report (our synthesis).** Skip the graph if any of these holds:
1. The questions are mostly family 1.
2. The real problem is duplicates in one system. Fix the records first.
3. Nobody is named to own the model after launch.
4. Nobody can list ten questions with a decision attached to each.
5. Joins and mappings cannot be checked by someone who knows the data.

---

## Could not check

- **ONTOCOM papers.** Springer returned "service unavailable", Southampton asks for an anti-bot check (not bypassed), the Berlin report server reset the connection. Formula form and calibration range come from the authors' slides; constants and the "up to 50% better prediction" claim are unverified.
- **OntoMetrics** paper; the 2014 OOPS! journal paper; the original OQuaRE papers (only the 2022 critique).
- **US wage pages.** The labour bureau refuses scripted downloads and its open data service had used up its daily quota for our shared address. One page was read through the fetch tool. Data scientist and data engineer wages not checked.
- **caBIG 2011 report**: the official link now redirects to a general page and the archive copy did not load.
- **Contract body's own reports** (WorldCC): links returned web pages, not the reports.
- **Complaint and product question lists** (Complaint Ontology Pattern; ProVoc) and the TheyBuyForYou and SME case-study papers: download refused.
- **OntologyBench cost per unit** was read from a chart and one sentence; no table of dollars found.
- **Cost of a normal company's graph project from an independent source: not found.** Say this in the report.
- **EKGF scores** were read from a page image. That survey is marked "All rights reserved": cite the numbers, do not copy the charts.
- **How pages were fetched.** My first download batch used a browser-style user agent, not a plain generic one; after the labour bureau's refusal I switched to a plain one. No login, key or terms were used.
- Licences of the ontologies are covered elsewhere. In the repositories the licence files say: gist CC BY 4.0, FIBO MIT, schema.org code Apache 2.0 (its terms page for the vocabulary not checked by me).

## Appendix: how upgrade breakage was counted

Python 3 with rdflib 7.6.0 on full git clones, 2026-12-27.
- **gist**: at each tag, parse the `gist*.ttl` or `.owl` ontology files, leaving out validation, media-type, prefix, deprecated and migration files. Collect every named class and property whose address contains "gist".
- **FIBO**: at each tag, parse every `.rdf` file outside `etc/`; keep files whose `hasMaturityLevel` is `Release` (150 to 159 files). Collect named classes and properties whose address contains "fibo/ontology". No file failed to parse in the all-files run.
- **schema.org**: read `schemaorg-all-https-types.csv` and `-properties.csv` in `data/releases/<version>`; "superseded" = `supersededBy` filled in.
- Lost addresses = older set minus newer set. Lost names = the same after cutting everything before the last `/` or `#`.
