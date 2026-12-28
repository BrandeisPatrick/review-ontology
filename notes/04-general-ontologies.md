# 04. General ontologies: what exists, how big, what they can name

Date: 2026-12-27. Raw counts: `04-general-counts.csv`. Licences: `../licences/general.md`.
Method: I downloaded each release file and counted it with a script (rdflib; plain text matching for SUMO, OpenCyc, YAGO's taxonomy and the ISO DOLCE file). No AI model was called. "Tokens" means characters divided by 4, an estimate.

## Main findings

1. **schema.org is the only practical one that names most everyday sales things.** It has customer, seller, product, order, invoice, payment and price. It has no class for a contract or an obligation. SUMO names these too, but its business files are under the GPL and in a format most graph tools do not load.
2. **gist is the opposite.** It has contract, contract term, commitment and obligation. It has no customer, supplier or invoice, and price must be built from parts. The two fill each other's gaps.
3. **The ISO-backed foundations (BFO, DOLCE) name no business thing at all.** Common Core, built on BFO, has 1,437 classes but no customer, order or invoice.
4. **Size differs about 18 times between the two best candidates.** Names plus English definitions take about 5,300 tokens for gist and 92,800 for schema.org. If an AI model must read the ontology with every document, this drives cost. "Same effort" in the test needs a rule for this.
5. **This is a bad moment to adopt Common Core.** Its README says large changes come in 3.0 (due by 2026-12-31) and 4.0 (due 2027-06-30), and: "It is the recommendation of the CCO Governance Board that users wait to update following 4.0 release." (https://github.com/CommonCoreOntology/CommonCoreOntologies)
6. **I found no independent, named company that says it runs on gist, BFO or Common Core.** What exists is seller or maker text. Named use of schema.org inside a company: IBM Research (below).

## Counts

| Ontology | Version | Classes | Object props | Data props | Annotation props | Other props | Triples | Terms with a definition | File KB | Tokens, raw file | Tokens, names + definitions |
|---|---|---|---|---|---|---|---|---|---|---|---|
| schema.org | 30.1 | 939 | 0 | 0 | 0 | 1,538 | 17,515 | 100.0% | 1,088 | 272,027 | 92,809 |
| gist core | 14.1.0 | 96 | 66 | 50 | 4 | 0 | 2,317 | 100.0% | 141 | 35,285 | 5,282 |
| BFO 2020 core | HEAD 2026-12-23 | 36 | 40 | 0 | 0 | 0 | 1,014 | 100.0% | 109 | 27,312 | 3,275 |
| CCO merged incl. BFO | v2.2 | 1,437 | 177 | 11 | 24 | 0 | 13,875 | 100.0% | 1,994 | 498,619 | 62,282 |
| CCO Agent module | v2.2 | 109 | 41 | 0 | 2 | 0 | 1,225 | 91.4% | 107 | 26,810 | 4,952 |
| DOLCE+DnS Ultralite (DUL) | 4.6 (in file) | 82 | 125 | 5 | 0 | 0 | 2,146 | 92.0% | 289 | 72,261 | 16,643 |
| gUFO | 1.0.0 | 49 | 40 | 7 | 0 | 0 | 764 | 100.0% | 101 | 25,262 | 12,195 |
| PROV-O | REC 2013 | 30 | 44 | 6 | 17 | 0 | 1,146 | 86.3% | 68 | 17,198 | 3,353 |
| W3C ORG | REC 2014 | 9 | 31 | 2 | 1 | 1 | 748 | 100.0% | 84 | 19,457 | 3,005 |
| FOAF | 0.99 | 13 | 33 | 27 | 1 | 1 | 631 | 100.0% | 44 | 11,052 | 1,147 |
| vCard | Note 2014 | 62 | 51 | 33 | 0 | 0 | 882 | 79.5% | 32 | 8,045 | 2,257 |
| SKOS | REC 2009 | 4 | 17 | 1 | 10 | 0 | 252 | 100.0% | 28 | 7,241 | 869 |
| DCMI Terms | 2020-01-20 | 22 | 0 | 0 | 0 | 55 | 700 | 100.0% | 47 | 11,958 | 1,512 |
| DCAT | 3 | 9 | 28 | 9 | 0 | 0 | 1,695 | 100.0% | 200 | 45,670 | 1,138 |
| OWL-Time | current ns | 20 | 33 | 25 | 0 | 0 | 1,296 | 98.7% | 101 | 25,141 | 2,382 |
| QUDT schema | 3.5.5 | 67 | 57 | 52 | 46 | 1 | 2,150 | 48.0% | 119 | 29,933 | 7,517 |
| SOSA (ns file) | w3.org/ns | 13 | 21 | 2 | 0 | 0 | 345 | 100.0% | 27 | 6,831 | 1,275 |
| SOSA+SSN (ns files) | w3.org/ns | 19 | 36 | 2 | 0 | 0 | 813 | 100.0% | 50 | 12,510 | 1,836 |
| CIDOC CRM | 7.1.3 | 76 | 0 | 0 | 0 | 309 | 4,556 | 98.2% | 736 | 176,149 | 107,020 |
| DBpedia ontology | snapshot 2026-09-15 | 763 | 1,137 | 1,820 | 0 | 0 | 31,917 | 24.6% | 1,310 | 317,343 | 32,219 |
| EU Core Business | 2.3.0 | 4 | 5 | 5 | 0 | 0 | 146 | 100.0% | 7 | 1,906 | 297 |
| EU Core Person | 2.1.2 | 3 | 4 | 5 | 0 | 0 | 137 | 100.0% | 7 | 1,818 | 223 |
| EU Core Location | 2.1.1 | 1 | 4 | 4 | 0 | 0 | 122 | 100.0% | 5 | 1,394 | 172 |
| EU CCCEV | 2.2.0 | 10 | 19 | 6 | 0 | 0 | 266 | 100.0% | 24 | 6,144 | 760 |
| YAGO 4.6 schema | 4.6 | 53 | 0 | 0 | 0 | 0 | 5,536 | 1.9% | 117 | 29,256 | - |
| ODRL | 2.2 | 26 | 46 | 4 | 0 | 8 | 2,157 | 100.0% | 91 | 22,742 | 1,635 |
| KBpedia upper (KKO) | 2.50 | 170 | 149 | 27 | 17 | 0 | 5,327 | 98.6% | 374 | 93,562 | 23,188 |
| DOLCE (ISO/IEC 21838-3 OWL file) | ed.1 2023 | 57 | 57 | 0 | 0 | - | - | - | 37 | 9,343 | - |
| SUMO Merge.kif only | HEAD 2026-12-27 | 719 | - | - | - | 406 | - | 99.6% | 673 | 168,417 | - |
| SUMO Merge + Mid-level | HEAD 2026-12-27 | 2,463 | - | - | - | 746 | - | 99.8% | 1,872 | 468,094 | - |
| SUMO all 84 top-level kif files | HEAD 2026-12-27 | 9,694 | - | - | - | 1,923 | - | 97.6% | 25,059 | 6,264,874 | - |
| YAGO 4.6 taxonomy | 4.6 (files 2026-08-03) | 206,333 | - | - | - | - | 3,199,992 | - | 218,444 | 54,611,080 | - |
| Wikidata properties | list page fetched 2026-12-27 | - | - | - | - | 14,136 | - | 99.2% | - | - | 356,203 |
| OpenCyc | file says Version 2.0.0, copyright 2001-2012 | 119,941 | 18,014 | - | 2 | - | - | - | 252,122 | 63,030,522 | - |
| KBpedia reference concepts | 2.50 (2020) | 58,026 | - | - | - | - | - | - | 40,612 | 10,153,191 | - |
| PROTON (top + extension) | 3.0, 2012-02 | 512 | 134 | 55 | - | - | 3,281 | - | 202 | 50,612 | - |
| FRAPO | 1.1, 2013-03-25 | 88 | 42 | 70 | - | - | 1,107 | - | 70 | 17,657 | - |

How to read this:
- Only terms in the ontology's own namespace are counted. "-" means not counted or not applicable, not zero.
- schema.org does not split its properties into object and data types. By their ranges: 714 point to things, 582 to values, 241 to either, 1 has none. Another 546 entries are fixed values in lists.
- A definition here means a comment, definition, description or scope note in any language. Its quality was not judged. The low DBpedia figure (24.6%) is real; the QUDT and YAGO figures may be low because they use other fields.
- For SUMO, "other props" are relations found by pattern, so a lower bound.
- QUDT's units (2,945) and quantity kinds (1,247) are in separate files.
- Raw files hold many languages and layout, so the last column is the fairer prompt size.

## What each can name out of the box

Every schema.org, gist, Common Core and DBpedia name below was checked against the downloaded file by script. The yes / partly / no verdicts are my judgement. A second person should re-mark them before they go in the report.

| Business thing | schema.org 30.1 | gist 14.1.0 | CCO 2.2 (with BFO) | W3C + EU Core stack (1) | SUMO + MILO | DBpedia ontology | Wikidata properties (2) |
|---|---|---|---|---|---|---|---|
| customer | **yes** `customer` | **no** only in examples; `hasParty` is generic | **no** "purchaser" appears only inside a definition | **no** | **yes** `customer` | **no** | **no** |
| supplier | **partly** `seller`, `provider` | **no** | **partly** `Contractor Role` | **no** | **partly** `Selling`, `manufacturer` | **no** | **no** only `P5995` kit supplier (sport) |
| person | **yes** `Person` | **yes** `Person` | **yes** `Person` | **yes** `person:Person` | **yes** `Human` | **yes** `Person` | **yes** an item, not a property |
| organisation | **yes** `Organization` | **yes** `Organization` | **yes** `Commercial Organization` | **yes** `org:FormalOrganization`, `legal:LegalEntity` | **yes** `Organization` | **yes** `Organisation`, `Company` | **yes** an item; `P1454` legal form |
| address | **yes** `PostalAddress` | **yes** `PhysicalAddress`, `ElectronicAddress` | **partly** `Email Address`; no postal address found | **yes** `locn:Address` | **partly** `PostalPlace`, `workAddress` | **yes** `address` | **yes** `P6375` street address |
| contract | **no** nearest: `WarrantyPromise`, `Permit` | **yes** `Contract`, `Agreement` | **partly** `Act of Contract Formation` (the act, not the contract) | **partly** `odrl:Agreement` (usage rights) | **yes** `Contract`, `PurchaseContract` | **no** `contractor` is for buildings | **no** |
| contract term / obligation | **no** only `paymentDueDate`, `WarrantyPromise` | **yes** `ContractTerm`, `Commitment`, `ContingentObligation` | **partly** `Process Requirement`, `Process Prohibition`, `Action Permission` | **partly** `odrl:Duty`, `odrl:Prohibition` | **yes** `confersObligation`, `holdsObligation` | **no** | **no** |
| product | **yes** `Product` | **yes** `ProductSpecification`, `CatalogItem` | **partly** `Material Artifact` | **no** | **yes** `Product` | **partly** `product` (property) | **yes** `P1056` product produced |
| order | **yes** `Order`, `OrderItem` | **partly** build from `Commitment` + `Offer` | **no** | **no** | **yes** `PurchaseOrder` | **no** `order` is a biology term | **no** |
| invoice | **yes** `Invoice` | **no** | **no** | **no** `AccountingDocument` is annual accounts | **yes** `Invoice` | **no** | **no** |
| payment | **yes** `PayAction`, `PaymentMethod` | **partly** `Transaction` | **partly** `Act of Purchasing`, `Act of Repayment` | **no** | **partly** `Payment` (in the GPL finance file) | **no** | **no** |
| price | **yes** `price`, `PriceSpecification` | **partly** `Magnitude` + `UnitOfMeasure` | **partly** `Financial Value` | **no** | **yes** `price` | **yes** `price` | **yes** `P2284` price |
| price change over time | **yes** `validFrom`, `validThrough`, `priceValidUntil` | **partly** `startDateTime`, `endDateTime` on a self-made price record | **partly** BFO time regions; heavy | **partly** `dct:valid`, OWL-Time; no price to attach to | **partly** `holdsDuring` | **no** | **yes** `P580`/`P582`/`P585` as qualifiers |
| employee | **yes** `employee`, `EmployeeRole` | **partly** `Assignment`, `TemporalRelation` | **yes** `Act of Employment`, `Organization Member Role` | **partly** `org:Membership`, `org:Post`, `org:reportsTo` | **yes** `employs` | **partly** `employer`, `numberOfEmployees` | **yes** `P108` employer |
| location | **yes** `Place` | **yes** `GeoLocation`, `hasPhysicalLocation` | **yes** `Facility`, `Geospatial Region` | **yes** `dct:Location` | **yes** `GeographicArea`, `located` | **yes** `Place` | **yes** `P159` headquarters location |
| event / complaint | **partly** `Event`; complaint only as `Review` | **partly** `Event`; no complaint | **partly** `Planned Act`; no complaint | **partly** `prov:Activity`, `org:ChangeEvent`; no complaint | **partly** `Process`; no complaint class found | **partly** `Event`; no complaint | **partly** `P793` significant event |
| document | **yes** `DigitalDocument` | **yes** `FormattedContent`, `Content` | **yes** `Document Content Entity` | **yes** `foaf:Document` | **yes** `Text` | **yes** `Document` | **partly** as a source, `P248` |
| provenance of a fact | **partly** `isBasedOn`, `sdPublisher` (documents only) | **partly** `isBasedOn`, `isRecordedAt` | **partly** `is about`, `Descriptive Information Content Entity` | **yes** `prov:wasDerivedFrom`, `prov:wasAttributedTo` | **partly** `containsInformation` | **no** | **yes** `P248` stated in, `P854` reference URL |
| duplicate / same-as | **partly** `sameAs` (link to a reference page), `identifier` | **partly** `isIdentifiedBy`, `ID` | **partly** `designates` | **partly** `skos:exactMatch`, `prov:alternateOf` | **no** none found by name | **no** | **yes** `P2888` exact match, `P460` said to be the same as |
| **Total yes / partly / no** | 13 / 4 / 2 | 8 / 8 / 3 | 5 / 11 / 3 | 6 / 6 / 7 | 12 / 6 / 1 | 6 / 3 / 10 | 10 / 2 / 7 |

(1) An assembled set, not one product: W3C ORG + PROV-O + SKOS + ODRL + OWL-Time + Dublin Core + the EU Core Business, Person and Location vocabularies.
(2) Properties only. Persons and organisations are items in Wikidata; I did not open those items.

Complaint is missing everywhere. Duplicate / same-as is mostly left to `owl:sameAs`, which belongs to the OWL language and works with any of them.

The smaller ones, by what they do name:

| Ontology | Useful business terms | Missing |
|---|---|---|
| W3C ORG | `Organization`, `OrganizationalUnit`, `Membership`, `Post`, `Site`, `reportsTo` | everything about trade |
| FOAF | `Person`, `Organization`, `Document`, `mbox`, `phone` | address, trade; still has ICQ and MSN chat ids |
| vCard | `Address`, `Individual`, `Organization`, `hasEmail`, `hasTelephone` | trade |
| PROV-O | `Entity`, `Activity`, `Agent`, `wasDerivedFrom`, `wasAttributedTo`, `generatedAtTime` | business things (by design) |
| SKOS | `Concept`, `prefLabel`, `altLabel`, `exactMatch`, `closeMatch` | business things (by design) |
| Dublin Core | `creator`, `issued`, `valid`, `source`, `replaces` | trade |
| DCAT 3 | `Dataset`, `Distribution`, `DataService` | anything but data catalogues |
| OWL-Time | `Instant`, `Interval`, before/after relations | business things (by design) |
| QUDT | units, quantity kinds | business things (by design) |
| SOSA / SSN | `Observation`, `Sensor`, `Sample` | trade; fits machines and sensors |
| ODRL 2.2 | `Agreement`, `Duty`, `Permission`, `Prohibition`, `Party` | made for usage rights, not sales contracts |
| CIDOC CRM | `E96_Purchase`, `E97_Monetary_Amount`, `E21_Person`, `E74_Group`, `E31_Document` | built for museums; customer, invoice, contract absent |
| DUL | `Contract`, `Person`, `Organization`, `Role`, `Event`, `Place` | product, price, order, invoice |
| BFO, DOLCE, gUFO | object, process, role, quality, event | every business thing |
| YAGO 4.6 | `Person`, `Organization`, `Corporation`, `Product`, `Event`, `worksFor`, `price`, `address` | customer, order, invoice, contract |

## Who makes it, who pays, who sells, who uses it

| Ontology | Version and date | Maker and money | Who sells around it | Formats seen | Named real use, with source |
|---|---|---|---|---|---|
| schema.org | 30.1, 2026-09-16 (https://schema.org/docs/releases.html) | Sponsors: Google, Yahoo, Microsoft, Yandex (https://schema.org/docs/terms.html) | search engines gain from the markup | Turtle read | IBM Research built its internal research graph "by reusing and extending the Schema.org" (https://arxiv.org/abs/2207.05188, IBM authors). Google Cloud's Knowledge Graph Search API "uses standard schema.org types" (https://docs.cloud.google.com/enterprise-knowledge-graph/docs/overview). On the web: 51% of 2.4 billion pages carry structured data, all vocabularies counted (https://www.uni-mannheim.de/dws/news/wdc-json-ld-microdata-rdfa-data-corpus-2024-published). |
| gist | 14.1.0, April 2026; tag dated 2026-04-17 (https://www.semanticarts.com/gist/) | Semantic Arts, a US consultancy | **Semantic Arts** sells ontology design, deployment and training; most industry extensions go to clients only | Turtle; README says also RDF/XML and JSON-LD | The client page lists 11 financial firms and many others, such as Morgan Stanley and Broadridge, but does not say which use gist (https://www.semanticarts.com/clients/). The Morgan Stanley case page never says the ontology is gist. Seller text only. |
| BFO 2020 | ISO/IEC 21838-2; repository active to 2026-12-23, last OWL release tag 2024-01-29 (https://github.com/BFO-ontology/BFO-2020) | BFO group, linked to NCOR; funder not verified | consultants, NOT CHECKED | OWL, Turtle | Named as a US defence and intelligence "baseline standard" by the gistBFO paper (https://doi.org/10.3233/FAIA250495) and the Common Core README. I could not open the memo itself. |
| Common Core | 2.2, 2026-08-13 | CUBRC, Inc., started 2010 "under an IARPA Knowledge Discovery and Dissemination grant" (https://arxiv.org/abs/2404.17758) | CUBRC; others NOT CHECKED | Turtle | "Widely used in defense and intelligence sectors", per its own authors (same paper). No named company found. IEEE is reviewing it as a standard (README). |
| DOLCE (ISO) | ISO/IEC 21838-3, ed. 1, 2023 | NOT CHECKED | none seen | OWL functional syntax | none found |
| DUL | file says 4.6 | Aldo Gangemi (in file) | none seen | RDF/XML | none found |
| gUFO | 1.0.0, 2021-11 | universities in Brazil and the Netherlands (https://arxiv.org/abs/2603.20948) | none seen | Turtle | The paper claims industry use; I did not trace a company. |
| SUMO | no release numbers; repository changed 2026-12-27 | Articulate Software; README also credits Infosys 2017-2020 | Articulate Software, NOT CHECKED | SUO-KIF, a logic language few graph tools read | none found |
| PROV-O | W3C Recommendation 2013-04-30 | W3C | many tools, NOT CHECKED | Turtle | none traced |
| W3C ORG | W3C Recommendation 2014-01-16 | W3C (https://www.w3.org/TR/vocab-org/) | none seen | Turtle | none traced |
| vCard | W3C Note 2014-05-22 | W3C | none seen | Turtle | none traced |
| FOAF | 0.99; copyright 2000-2014 | two individuals, Brickley and Miller | none seen | RDF/XML | none traced |
| SKOS | W3C Recommendation 2009-08-18 (https://www.w3.org/2004/02/skos/) | W3C | taxonomy tool sellers, NOT CHECKED | RDF/XML | none traced |
| Dublin Core terms | 2020-01-20 | DCMI | none seen | Turtle | none traced |
| DCAT | 3, W3C Recommendation 2024-08-22 | W3C | data catalogue sellers, NOT CHECKED | Turtle | none traced |
| OWL-Time | Candidate Recommendation Draft 2022-11-15; the file is from 2017 | W3C and OGC | none seen | Turtle | none traced |
| QUDT | 3.5.5, 2026-12-14 | QUDT.org, a US 501(c)(3) charity; began in a NASA project (https://www.qudt.org/) | NOT CHECKED | Turtle | NASA origin only |
| SOSA / SSN | 2017 Recommendation in force; 2023 Edition still a Working Draft, 2026-12-04 (https://www.w3.org/TR/vocab-ssn-2023/) | W3C and OGC | none seen | Turtle | none traced |
| CIDOC CRM | 7.1.3 is the official release; 7.4 (August 2026) is a draft (https://cidoc-crm.org/versions-of-the-cidoc-crm) | museum community group | none seen | RDFS, OWL | outside business |
| Wikidata | live; 14,136 properties on 2026-12-27 | Wikimedia Foundation and volunteers | none seen | web, JSON, RDF | IBM Research also reused Wikidata entities and relations (same paper) |
| YAGO | **4.6, August 2026, replaces 4.5** (https://yago-knowledge.org/downloads/yago-4-6) | Télécom Paris | none seen | Turtle | none found |
| DBpedia | ontology snapshot 2026-09-15 (https://github.com/dbpedia/ontology-tracker) | DBpedia Association | NOT CHECKED | Turtle, OWL | none traced |
| EU Core vocabularies | Business 2.3.0 (May 2026), Person 2.1.2, Location 2.1.1, CCCEV 2.2.0 (https://github.com/SEMICeu) | European Commission | none seen | Turtle, SHACL | OpenCorporates offered company data in version 1.00 in 2012 (https://interoperable-europe.ec.europa.eu/collection/registered-organization-vocabulary/news/over-43-million-companies-des). Current use NOT CHECKED. |
| OpenCyc | discontinued early 2017 | Cycorp | Cycorp sells the full Cyc | OWL | dead: do not use |
| KBpedia | 2.50, 2020 | Cognonto | Cognonto, NOT CHECKED | N3 | none found |
| PROTON | 3.0, files dated 2012-02 (old copy; Ontotext's own link gave no file) | Ontotext | Ontotext sells GraphDB | N3 | none found |
| FRAPO | 1.1, 2013-03-25 (old copy) | NOT CHECKED; made for research funding and administration | none seen | N3 | none found |

## Which deserve an in-depth test

| Pick | Why | Honest reasons against |
|---|---|---|
| **1. schema.org**, cut to a business subset | Highest coverage in the table (13 yes, 4 partly, 2 no). Plain names. Regular releases. Large everyday use. | No contract or obligation. Loose rules, so it catches few errors. Too big to paste whole (about 93,000 tokens). ShareAlike licence. Made for web pages; Google and the other sponsors decide. |
| **2. gist** | Small (216 terms), made for companies, strong on contracts and commitments. | No customer, supplier, invoice; price must be built. So extra set-up hours, which must be counted. One consultancy owns it and sells the help. No independent proof of benefit found. |
| **3. Common Core on BFO**, cut to its agent, event and document parts | Tests the "strict, standard-backed" school that consultants and defence buyers push. | 5 yes, 11 partly, 3 no. Codes instead of names (`ont00000443`), so names must be mapped first. Its own board says wait for 4.0. May lose for reasons that are already plain on paper. |
| **4. Optional: the W3C + EU Core set** | Tests "assemble small standards". Best for company registers, addresses and sources of facts. | No product, order, invoice, payment or price. It would fail sales questions by design, so it only makes sense if the data are about companies and people. |

My advice: take 1 and 2 for certain. Take 3 only if the budget allows a third arm; if a domain ontology (finance, retail) needs the slot, give it the slot and report Common Core on paper.

SUMO scores well on paper (12 yes, 6 partly, 1 no) but is a poor test arm. The business part is under the GPL, and it is written in a logic language that normal graph databases do not load. Report it as a finding, not an arm.

**Only a foundation layer, not usable alone by a business:** BFO, DOLCE, DUL, gUFO, PROV-O, SKOS, Dublin Core, OWL-Time, QUDT, SOSA/SSN, vCard, FOAF, DCAT, ODRL.
**Leave out:** OpenCyc (dead), PROTON (copy from 2012, no newer one found), KBpedia (last release 2020), CIDOC CRM (museums), YAGO and DBpedia (made for encyclopaedia facts).

## What this changes in the plan

- **Give every arm the same helper layer.** No main candidate records well where each fact came from. If one arm gets PROV-O and `owl:sameAs`, all arms must, including the home-made one. Otherwise the test measures the helper, not the ontology.
- **Fix one prompt-size rule in advance.** Either the same token limit for each arm, or each arm cut to the same number of terms by the same written rule. Report the uncut size too.
- **Count the extension work.** Missing terms (customer in gist, contract in schema.org) must be added by the same rule and timed. That time is part of the answer to "what does it cost".
- **A paper score is not a result.** The table shows words, not value. The home-made baseline can score 19 of 19 on it by design.
- **Pin versions:** schema.org 30.1, gist 14.1.0, Common Core 2.2. All three may change during the project.

## Registries searched

| Registry | Result |
|---|---|
| LOV, https://lov.linkeddata.es | Down: connection reset, page and data dump |
| A partial LOV copy inside https://github.com/dbpedia/ontology-tracker (`ontologies/`) | Opened: 647 vocabulary folders. A script looked for classes named customer, supplier, contract, invoice, order, purchase order, payment, price, product, employee, obligation, complaint or agreement. Only two vocabularies had more than two of these: **schema.org** (an old copy) and **FRAPO** (supplier, contract, invoice, purchase order, payment). No one had a complaint class. The age of the copy is unknown |
| archive.org copies of LOV and PROTON | Blocked by this session's network policy |
| Archivo, https://archivo.dbpedia.org | Certificate does not match the site name; I did not bypass it. Its file server also dropped the connection |
| OBO Foundry registry | Opened: 269 entries. I did not go through them; its focus is biomedicine |
| BARTOC, https://bartoc.org | Connection closed |
| prefix.cc | Returned a bot check page only |
| W3C, SEMIC, ISO 21838 pages, GitHub | Opened. ISO lists parts 2 to 5 of the top-level ontology standard; parts 4 and 5 were not opened |

So this is the well-known ones, plus ODRL, KBpedia, PROTON and FRAPO, plus a name search of an old partial LOV copy. It is **not** a full sweep of today's registries. The name search supports the main finding: broad ready-made business coverage is rare.

## Could not check

- A full sweep of today's registries (see above). A newer or lesser-known general ontology for business could be missing. The name search would also miss other spellings and languages.
- Whether a newer PROTON than the 2012 copy exists. It has 512 classes, including `Contract`, `Order`, `Offer` and `PostalAddress`; what `Order` means there was not read.
- The 2024 US defence memo on BFO and Common Core: links returned 403 or 404.
- Any independent, named company running on gist, BFO or Common Core. Not found is not proof that none exists.
- Yahoo's graph being "aligned with schema.org": a search summary says so; the slides link now goes to a search page.
- Who funds BFO, DOLCE, gUFO and CIDOC CRM, and who sells services around most of them.
- How well AI models already know each vocabulary. This could favour schema.org and Wikidata, and the test should control for it.
- Whether the downloaded gist and Common Core repository files are identical to the packaged release files. I used the files at the release tags.
- The OpenCyc copy comes from an unofficial mirror. Another copy there was corrupt.
