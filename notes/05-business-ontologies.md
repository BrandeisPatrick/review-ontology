# 05. Business and industry ontologies: inventory

Date: 2026-12-27. Helper notes, plain words. Raw counts: `05-business-counts.csv`. Scripts used for the counts: `05-scripts/`. Licences: `../licences/business.md`.
"Opened" = I read the file or page. "NOT CHECKED" = I only saw a search summary.

## 1. What matters for the plan

1. **No single open ontology names all 19 plain business things we asked about.** Best by name: ePO 14 of 19, Schema.org 13, FIBO 13, UN/CEFACT 12, gist 8. The names are the evidence, the yes/partly/no is my own judgement (section 3).
2. **The gaps are complementary.** Schema.org has order, invoice and price validity but **no contract class**. FIBO and gist have contracts and contract terms but **no order and no invoice**. ePO has both sides, but is written for public buying.
3. **None has a class for a customer complaint, and none fully covers "where does this fact come from" or "these two records are the same".** These are exactly the messy-data needs. For the test, give every arm the same small add-on (W3C PROV-O for source, `owl:sameAs` or a match table for duplicates), or the test measures the add-on and not the ontology.
4. **Whole FIBO does not fit in a prompt; its normal-business part does.** Whole production file: about 1.85 million rough tokens. As a short list (name, definition, from/to): 135,000. The parts a normal business would use: 40,000. gist: 5,600. So "FIBO" in a test must mean a named slice, fixed before the run.
5. **There is a large real graph already filled with one of these ontologies.** The EU Publications Office answers public queries on procurement notices in ePO. My read-only count on 2026-12-27 gave 5,568,804 `epo:Contract` records, 3,491,326 `epo:Buyer`, 8,521,809 `epo:Lot`, and **no** `epo:Order`, `epo:Invoice` or `epo:Item` in the reply (https://publications.europa.eu/webapi/rdf/sparql). Good for contract and supplier questions, not for order-to-cash. The reuse licence of the notices was not checked.
6. **Managers are now offered these as install buttons.** Collate Ontology Studio (November 2026) lists 16 packs, among them FIBO, HL7 FHIR, GS1, IOF, W3C ORG, ODRL and PROV-O (https://docs.getcollate.io/ai-2-0/how-to-guides/ontology/studio/library, opened). It has no Schema.org, gist or ePO pack. Its ISA-95 and HR packs are its own short starters, not the standards.
7. **I found no study that compares ready-made business ontologies head to head.** Nearest: a small Tokyo study (section 6). One search, so not proof of absence.
8. **I found no independent measurement of business benefit for any item here.** Named users exist; measured gains come from sellers or are missing.

## 2. Size, for the ones I downloaded

Counted with rdflib 7.6.0. Classes and properties include terms borrowed from other vocabularies when the file declares them. "Defined" = share of classes and properties with a human definition or comment. "Tokens, file" = characters / 4 of the file as published. "Tokens, short list" = name + first English definition + domain, range and parent, / 4: roughly what you would put in a prompt. These are estimates, not a tokenizer count.

| Ontology | Classes | Properties | Triples | Defined | File KB | Tokens, file | Tokens, short list |
|---|---|---|---|---|---|---|---|
| **FIBO, whole production file** (2026 Q3) | 2,395 (2,225 own) | 869 | 116,089 | 91% | 7,232 | 1,851,121 | 135,069 |
| FIBO, BE business entities | 209 | 93 | 8,488 | 88% | 951 | 243,265 | 11,140 |
| FIBO, FND foundations | 453 | 302 | 13,164 | 91% | 1,267 | 324,573 | 23,799 |
| FIBO, FND/Agreements only (agreements, contracts) | 55 | 32 | 763 | 97% | 87 | 22,394 | 3,157 |
| **FIBO, normal-business part** (BE + FND + FBC products and services) | 764 | 437 | 23,532 | 91% | 2,392 | 612,065 | 40,093 |
| OMG Commons 1.3 (needed with FIBO: organisation, document, location) | 171 | 207 | 3,900 | 98% | 322 | 82,515 | 11,658 |
| **gist 14.1.0** | 96 | 116 | 2,317 | 100% | 137 | 35,285 | 5,616 |
| **Schema.org 30.1, whole** | 1,016 (939 own) | 1,692 (1,538 own) | 17,515 | 92% (own terms 100%) | 1,062 | 272,027 | 98,449 |
| **Schema.org, business slice** (56 classes picked by hand) | 56 | 443 | - | - | - | - | 25,918 |
| **ePO 5.2.0, all 14 modules** | 378 | 844 | 6,944 | 99.5% | 483 | 123,787 | 44,618 |
| ePO 5.2.0, core only | 150 | 617 | 3,815 | 99% | 252 | 64,615 | 30,034 |
| UN/CEFACT Buy-Ship-Pay D23B | 541 | 2,892 | 109,490 (with code lists) | 100% | 8,559 | 2,191,129 | 90,752 |
| GoodRelations 1.0 | 37 | 102 | 1,834 | 92% | 182 | 46,618 | 14,257 |
| GS1 Web Vocabulary 1.19 | 56 | 558 | 18,796 | 100% | 1,243 | 318,415 | 26,479 |
| Valueflows 1.1.1 (REA idea) | 69 | 111 | 1,801 | 83% | 89 | 22,348 | 4,783 |
| IOF Core | 93 | 91 | 4,345 | 100% | 455 | 115,860 | 8,157 |
| IOF Supply Chain | 126 | 19 | 3,879 | 99% | 350 | 89,010 | 5,699 |
| IOF Core + Supply Chain + Maintenance + Certification, with BFO and Commons parts | 289 | 206 | 10,833 | 100% | 1,021 | 259,804 | 20,238 |
| Common Core Ontologies (modules) | 1,401 | 149 | 12,988 | 100% | 1,144 | 292,933 | 61,186 |
| HL7 FHIR R5 RDF | 1,076 | 3,240 | 88,428 | 100% | 5,894 | 1,509,055 | 144,358 |
| SAREF 4.1.1 / SAREF4INMA 2.1.1 | 32 / 26 | 72 / 26 | 1,324 / 390 | 95% / 98% | 98 / 37 | 25,114 / 9,558 | 3,851 / 2,632 |
| LKIF core | 208 | 117 | 2,393 | 89% | 279 | 71,441 | 12,621 |
| ODRL 2.2 | 29 | 58 | 2,157 | 97% | 88 | 22,742 | 1,795 |
| W3C ORG 0.8 | 9 | 34 | 748 | 100% | 82 | 19,457 | 3,075 |
| EU Core Business Vocabulary 2.3.0 (file only; it leans on ORG and others) | 4 | 10 | 146 | 100% | 7 | 1,906 | 349 |
| DPROD / DPROD contracts (data products, not products) | 4 / 6 | 14 / 20 | 200 / 351 | 100% | 12 / 24 | 3,278 / 6,256 | 749 / 1,780 |
| GS1 EPCIS 2.0 + CBV | 26 | 74 | 1,765 | 100% | 126 | 32,386 | 6,591 |
| ISA-95 / DIN EN 62264-2 pattern (HSU Hamburg) | 11 | 12 | 179 | 48% | 20 | 5,269 | 201 |
| Product Types Ontology (dump) | 1,002 | 0 | 17,029 | 0% (label and Wikipedia link only) | 1,365 | 349,501 | 10,365 |

Not RDF, so counted with a different script. "Classes" here are tables or record types, "properties" are fields.

| Model | Types | Fields | Defined | File KB | Tokens, short list |
|---|---|---|---|---|---|
| Microsoft Common Data Model, core/applicationCommon | 888 | 12,775 | 72% | 44,699 | 189,671 |
| Cloud Information Model (Salesforce and others) | 346 | 2,346 | 53% | 1,424 | 39,746 |
| UBL 2.4 (common parts + 93 document schemas) | 1,520 | 7,537 | 65% | 6,266 | 296,565 |
| B2MML 0700 (ISA-95 as XML) | 769 | 4,327 | 1% | 1,002 | 26,402 |
| Open Contracting Data Standard, release schema (1.2 draft) | 32 | 250 | 100% | 116 | 10,407 |

Limits of the counts: a few FIBO classes in the production file (71) sit under a technical "owlapi" address and look like export leftovers. "Defined" says a text exists, not that it is good. The Schema.org slice is my own pick of 56 classes with all their properties; another picker would get another number.

## 3. Which plain business things can each one name?

Real class or property names as proof. Judged by one reader from names and definitions, not tested on data. "Partly" = only as a role, a general class or an identifier field. A customer as a property on an order counts as "yes" for Schema.org and UN/CEFACT.

| Plain business thing | Schema.org 30.1 | FIBO (BE+FND+FBC products, plus OMG Commons) | gist 14.1.0 | ePO 5.2.0 | UN/CEFACT D23B | GoodRelations 1.0 | GS1 WebVoc 1.19 | Valueflows 1.1.1 | IOF Core + Supply Chain |
|---|---|---|---|---|---|---|---|---|---|
| customer | yes: customer (property) | yes: Customer | partly: Organization + hasParty | yes: Buyer | yes: buyerParty (property) | partly: eligibleCustomerTypes | no: none | partly: receiver (role) | yes: Customer |
| supplier | yes: seller, provider (properties) | yes: Supplier | partly: offersToProvide | yes: Seller, Contractor | yes: sellerParty (property) | yes: BusinessEntity + offers | partly: seller | partly: provider (role) | yes: Supplier |
| person | yes: Person | yes: Person | yes: Person | yes: foaf:Person | yes: ContactPerson | no: not its own class | no: none | yes: Person | yes: Person |
| organisation | yes: Organization | yes: Organization, LegalEntity (Commons) | yes: Organization | yes: org:Organization | yes: TradeParty | yes: BusinessEntity | yes: Organization | yes: Organization | yes: Organization |
| address | yes: PostalAddress | yes: PhysicalAddress | yes: PhysicalAddress | partly: ContactPoint, hasAddressURL | yes: TradeAddress | no: none | yes: PostalAddress | yes: mappableAddress | no: none |
| contract | no: no class | yes: Contract | yes: Contract, Agreement | yes: Contract | yes: Contract | no: none | no: none | partly: Agreement | yes: Agreement |
| contract term / obligation | no: no class | yes: ContractualElement, PaymentObligation | yes: ContractTerm, Commitment | yes: ContractTerm, ContractAmendment | yes: Clause, PaymentTerms | partly: WarrantyPromise | no: none | yes: Commitment, clauseOf | partly: RequirementSpecification |
| product | yes: Product | yes: Product, Good | yes: ProductSpecification, CatalogItem | yes: Item | yes: TradeProduct | yes: ProductOrService | yes: Product | yes: ResourceSpecification | yes: MaterialProduct |
| order | yes: Order | no: no class | no: no class | yes: Order | partly: buyerOrderDocument (a reference) | no: none | no: none | partly: Agreement + Commitment | yes: PurchaseOrder |
| invoice | yes: Invoice | no: no class | no: no class | yes: Invoice | partly: ExchangedDocument + type code | no: none | no: none | partly: Claim | no: none |
| payment | partly: PaymentMethod, paymentStatus | yes: Payment | partly: Transaction | yes: PaymentInformation, RemittanceAdvice | yes: PaymentMeans, AdvancePayment | partly: PaymentMethod | partly: paymentTerms, paymentLink | partly: EconomicEvent + settles | no: none |
| price | yes: UnitPriceSpecification | yes: Price | partly: Magnitude; no price class | yes: Price | yes: TradePrice | yes: UnitPriceSpecification | yes: PriceSpecification | no: no price class | no: none |
| price change over time | yes: validFrom / validThrough | partly: hasEffectiveDate is for contracts, not prices | partly: startDateTime (generic) | yes: hasPriceValidity | partly: priceListDocument | yes: validFrom / validThrough | yes: validFrom / validThrough | partly: Proposal hasBeginning / hasEnd | no: none |
| employee | yes: employee, EmployeeRole | yes: Employee, Employment | partly: isMemberOf, Assignment | no: only a head count property | no: EmployerIdentity only | no: none | no: none | no: none | no: none |
| location | yes: Place | yes: Location (Commons) | yes: GeoLocation | yes: dcterms:Location | yes: LogisticsLocation | yes: Location | yes: Place | yes: currentLocation, SpatialThing | yes: Facility, GeospatialLocation |
| event / complaint | partly: Event (concert, lecture); no complaint | partly: Occurrence; no complaint | partly: Event; no complaint | partly: ReviewRequest; no general complaint | partly: SupplyChainEvent; no complaint | no: none | no: none | partly: EconomicEvent; no complaint | partly: Event; no complaint |
| document | yes: DigitalDocument | yes: Document (Commons) | yes: FormattedContent | yes: Document | yes: ExchangedDocument | no: none | partly: referencedFile | no: none | partly: BillOfLading, PackingList |
| provenance of a fact | partly: isBasedOn (CreativeWork only) | partly: hasDataSource (Commons), isEvidencedBy | partly: isBasedOn, isRecordedAt | no: none found | no: none found | no: none | no: provenanceStatement is about goods | no: none | no: Traceability is about goods |
| duplicate / same-as | partly: sameAs (a web page), identifier | partly: hasAlias, Identifier | partly: isIdentifiedBy, ID | partly: hasAlias, adms:Identifier | partly: PersonIdentity | partly: hasDUNS, vatID, GTIN | partly: GTIN / GLN ids | no: none | partly: Identifier |
| **yes / partly / no** | **13 / 4 / 2** | **13 / 4 / 2** | **8 / 9 / 2** | **14 / 3 / 2** | **12 / 5 / 2** | **6 / 4 / 9** | **6 / 4 / 9** | **6 / 8 / 5** | **8 / 4 / 7** |

Checked by name only, not scored: UBL 2.4 has CustomerParty, SupplierParty, Contract, Clause, OrderLine, InvoiceLine, Payment, Price, PriceList, DocumentReference. Microsoft CDM has Account, Contact, Contract, Order, Invoice, Product, PriceList, Lead, Opportunity and Case (the nearest thing to a complaint in the whole list). OCDS has Contract, Award, Transaction, Amendment, Organization, Document. TM Forum's open TMF651 file has Agreement and AgreementTermOrCondition.

## 4. The inventory: alive or dead, who runs it, who earns from it

### Open and alive

"Member-paid", "donor-funded" and the seller column are general knowledge unless a link stands next to them.

| Item | Version, last release | Maintainer and money | Who sells services around it | Named real use (and how strong the evidence is) |
|---|---|---|---|---|
| **FIBO** | tag master_2026Q3, 2026-10-15; last commit 2026-12-22 | EDM Council, a member-paid association ("hosted and sponsored by", README, opened); also an OMG standard | EDM Council (membership); MakoLab runs the infrastructure; graph vendors and consultancies such as Graphwise and Capco | Deutsche Bank: talk by its data architect, April 2016, on tagging incoming market data with FIBO (http://fibo2016.dataversity.net/sessionPop.cfm?confid=101&proposalid=8934, opened; ten years old, does not say "production"). Refinitiv/LSEG "reuses part of" it (https://graphwise.ai/blog/the-power-of-ontologies-and-knowledge-graphs-practical-examples-from-the-financial-industry/, a vendor, opened). Contributor list on https://spec.edmcouncil.org/fibo/ names Citigroup, Goldman Sachs, Wells Fargo, State Street: contributing is not using. I found no named 2025-2026 bank in production |
| **gist** | 14.1.0, 2026-04-17 | Semantic Arts, a consultancy | Semantic Arts itself; most extensions "available only to our clients" | "Morgan Stanley, Amgen, Verizon, and others" on https://www.semanticarts.com/gist/ (the seller's own claim). Its Morgan Stanley case page reports tagging of documents rising from 0.5% to 25% (https://www.semanticarts.com/morgan-stanley-case-study/, read through a fetch tool): again the seller's number, and the page text does not say gist was used. No independent evaluation found |
| **Schema.org** | 30.1, 2026-09-15 | Search-engine companies as "Sponsors", W3C community group | SEO agencies | IBM Research built an internal research graph by "reusing and extending the Schema.org" (https://arxiv.org/pdf/2207.05188, opened). Main use is web pages, not company data |
| **ePO** | 5.2.0, 2025-10-21 (5.3.0-rc.1, 2026-10-27) | Publications Office of the EU, public money | consultancies under EU contracts (names NOT CHECKED) | The EU's own tender data, see 1.5. Strongest evidence of real use here, but one user and public sector. TED itself serves notices in ePO v3 and v4 (https://data.ted.europa.eu/, opened), so the live data lags the 5.2 files |
| **IOF** | Release_202604, tagged 2026-12-22 | Open Applications Group (OAGi); NIST involved (NOT CHECKED) | consultants, tool vendors (NOT CHECKED) | No named company in production found; demonstrators only (NOT CHECKED). Core, Supply Chain, Maintenance, Certification are now "Released" (README, opened) |
| **GS1 Web Vocabulary** | 1.19, 2026-11-23 | GS1, member-paid | GS1 offices, product-data vendors | No named company using it for an internal graph found |
| **Valueflows** (REA) | 1.1.1, December 2026 | a few volunteers | nobody of size | hREA, Bonfire, the EU project Reflow, by its own "used for" page. Community economy projects, no ordinary company found |
| **OCDS** | 1.1.5 (2020-08-20) stable; 1.2 still a draft branch | Open Contracting Partnership, a donor-funded NGO | small civic-tech firms | "implemented by over 50 governments" (its own page, https://www.open-contracting.org/data-standard, opened) |
| **EU Core Business Vocabulary** | 2.3.0, 2026-06-09 | European Commission (SEMIC) | consultancies under EU contracts | Building block, not a full model. No named company checked |
| **HL7 FHIR RDF** | R5 | HL7, member-paid | health IT vendors | Health care only. Out of scope for a general business test |
| **SAREF, SAREF4INMA** | 4.1.1 (issued 2024-10-31); 2.1.1 (2025-04-25) | ETSI, member-paid | device makers | Devices and factories, not customers or contracts |
| **DPROD** | draft 2026-06-01, last commit 2026-12-17 | EDM Council's EKGF | data catalogue vendors | Describes data products and data contracts. Not a business ontology in our sense |
| **ODRL, W3C ORG, PROV-O** | 2.2; 0.8; 2013 | W3C, stable | none in particular | Add-ons: permissions, organisation charts, source of a fact |
| **OMG Commons, MVF** | Commons 1.3, June 2026; MVF files dated 2025-11 | OMG, whose assets EDM Association (the new name of EDM Council) acquired, reported 2025-10-01 (https://www.isa.org/web/acom/article/edm-association-acquires-object-management-group) | as FIBO | Building blocks under FIBO and IOF. SBVR 1.5 (2019, NOT CHECKED) is a way of writing business rules, not a ready vocabulary |
| **Apache Ossie** (formerly Open Semantic Interchange) | ontology part 0.3.0.dev0, "DRAFT version"; incubating since 2026-06-22 (https://incubator.apache.org/projects/ossie.html, opened) | Apache Incubator; started by Snowflake, Salesforce, dbt Labs (NOT CHECKED) | the same vendors | A file format for writing your own concepts and metrics. It ships **no** customer or invoice model, only small examples (one from SAP). A possible container for our home-made baseline, not a contender |
| **UBL** | 2.5 OASIS Standard, 2026-08-12 per a vendor article (https://rtcsuite.com/ubl-2-5-becomes-an-oasis-standard-the-syntax-layer-behind-en-169312026/, opened); I counted 2.4 | OASIS | e-invoicing vendors | Peppol invoices use UBL 2.1 (same article). Very real use, but XML documents, no official OWL found |
| **UN/CEFACT Buy-Ship-Pay** | D23B on the site | UN Economic Commission for Europe | trade-software vendors | Named use not found. No licence statement found |
| **LKIF core** | licence updated 2026-02-23, the content is much older | one academic | none | Legal theory. Has Contract and Obligation, but no money, product or invoice |
| **O*NET / ESCO** | O*NET 31.1, November 2026; ESCO not downloaded | US Labor Department / European Commission | HR vendors | Lists of jobs and skills, not a model of a company. O*NET is open (CC BY 4.0) and has Turtle files. ESCO asks for an e-mail address |

### Dead, frozen or paper only

| Item | Finding |
|---|---|
| GoodRelations | "V 1.0, Release 2011-10-01". Schema.org credits it for `validFrom` and other price terms, so its best part lives on there |
| eClassOWL | Based on ECLASS 5.1.4, "FOR RESEARCH PURPOSES ONLY, not for commercial applications" |
| Product Types Ontology | Site still answers. Wikipedia-based product types with labels only |
| The Enterprise Ontology (Edinburgh, 1990s) | A page of terms (https://www.aiai.ed.ac.uk/project/enterprise/enterprise/ontology.html). Made with IBM, Lloyd's Register, Logica and Unilever. No current OWL file found |
| TOVE (Toronto, 1990s) | Papers per topic (https://eil.mie.utoronto.ca/theory/enterprise-modelling/tove/). No maintained download found |
| REA as OWL | Several academic versions in papers, no maintained file found. Valueflows is the living version |
| Cloud Information Model (Salesforce and others) | Last commit 2021-12-15 |
| Microsoft Common Data Model on GitHub | Last commit 2025-01-22. README says the online schema store was to shut down by "end of March '24". The tables live on inside Microsoft's own products |
| Financial Regulation Ontology (FRO) | Site says "open source ontology", page last changed 2024-03. No repository or licence found |
| ISA-95 in OWL | Only a small academic pattern (last commit 2021-12-17, 11 classes) |
| CRM ontologies (CURIE-O, O-CREAM-v2 and others) | Papers. No downloadable file found (one search) |

### Closed or paid

| Item | Finding |
|---|---|
| ACORD (insurance) | Members only; Reference Architecture by subscription (acord.org, opened). No OWL file found |
| ECLASS | Licence or membership. Price list from December 2020: single release EUR 700 (up to 50 staff) to EUR 45,870 (over 100,000). Current prices not found |
| UNSPSC | Free PDF, Excel for members (NOT CHECKED). A code list, not an ontology |
| TM Forum SID | Page blocked. Its open APIs (TMF632, TMF651) are Apache 2.0 JSON |
| OAGi connectSpec, HR Open | No readable licence found |
| BIAN (banking) | Not closed as far as I can see: the public repository has an Apache 2.0 LICENSE file and release 14.0.0 (last commit 2026-02-12). But it holds API files, not an ontology in OWL. Terms of the member portal not read |
| Palantir Ontology | A product feature. The documented export is a JSON file, with the warning "You should not depend on the exported JSON schema as it may change over time" (https://palantir.com/docs/foundry/ontology-manager/export-import/, opened). A white paper is quoted as claiming native RDF and OWL export; a user asked for proof in September 2026 and no official answer is on the page |
| Microsoft Fabric IQ ontology | Still preview (page updated 2026-10-16). Can import RDF, Turtle and OWL into an empty item and export RDF or Turtle (https://learn.microsoft.com/en-us/fabric/iq/ontology/overview, opened). So an open ontology chosen today is not locked out |
| Snowflake Business Ontology | Announced 2026-11-03, "expected to be available in public preview soon" (InfoWorld, opened). You define your own concepts |
| SAP, ServiceNow | SAP's HANA Cloud graph engine speaks RDF and SPARQL (NOT CHECKED). No open model found for either |

## 5. Which 3 or 4 to test in depth

My proposal: **Schema.org slice, gist, FIBO normal-business part, and ePO as the fourth if the test data has contracts and purchases.** Next to them the two baselines: no ontology, and a small home-made one.

| Pick | Why | Honest reasons against |
|---|---|---|
| **1. Schema.org, business slice** | Free, alive, 13 of 19 things named, the only general one here with order + invoice + price validity. Language models have probably seen a lot of it (not measured) | Built for web pages. No contract class at all. `sameAs` means "a web page about this", not "same record". Loose rules, so it catches few errors. A published slice falls under ShareAlike. Any win may come from the model already knowing it: test with the names hidden or note it |
| **2. gist 14.1.0** | Smallest serious one (96 classes, about 5,600 tokens), every term defined, made for companies, has contract, contract term, commitment, event | Owned by a consultancy that sells its use. No customer, order, invoice or price class, so someone must add them, and that work must be counted in the hours. No independent proof of benefit found |
| **3. FIBO, normal-business part** | The name a manager will hear most. Best defined for parties, ownership, contracts and obligations. MIT licence, quarterly releases | Made for finance. No order, no invoice. Even the cut part is 7 times gist. Cutting it out is work and a judgement call. Definitions are long and legal. Named-user evidence is old or from sellers |
| **4. ePO 5.2.0** | The most things named (14 of 19), covers contract to order to invoice to payment, and there is real public data already in it | Public buying only: seller side, marketing and complaints are thin. Words like "lot" and "procedure" are noise for a private firm. EUPL licence. The live data uses older versions. Few outside the EU have heard of it |

If only three fit the budget: drop ePO for general company data; drop FIBO if the test data is purchasing and supply rather than contracts or finance.

Not picked, and why: **UN/CEFACT** covers a lot but has 2,892 properties and no licence statement I could find. **IOF** needs a philosophy layer (BFO) and lacks price, payment, invoice and address. **Valueflows** is a clean idea (promise, event, resource) but has no price class, a ShareAlike licence and no ordinary business user. **GS1** is about product labels. **FHIR** is health care only. **Collate's packs, Fabric IQ and Palantir** are tools: mention them in the report as places where the choice will be made.

## 6. One nearby study worth reading in full

Kondo and others, ISWC 2025 companion (https://ceur-ws.org/Vol-4085/paper41.pdf, opened): 19 investment confirmation documents, 11 fields, a small open model, Schema.org extended and aligned to FIBO in the prompt. Correct fields: 66.2% plain wording, 78.6% with the ontology, 78.9% with plain-language rules and no ontology, 81.4% with both. So **plain rules gave as much as the ontology**. The best single variant wrote the rules as plain comments (83.8%), the formal rule language gave the least of the four rule styles (79.6%). Three of the authors work at a company, Trust Co., Ltd. Small sample, documents edited by the authors. It does not compare ontologies with each other.
For our design: add "same number of words of plain guidance, no ontology" to the thinking on baselines, or a win may only show that more guidance helps.

## 7. Could not check

- Pages that refused access: tmforum.org (SID licence and version), unspsc.org and undp.org/unspsc, iso.org (ISO/IEC 15944-4), oracle.com enterprise ontologies, the 2026 gist and gUFO paper at sagepub.com. I did not try to get around this.
- GitHub release pages and star counts: the programme interface is not enabled for these repositories in this session. Dates come from git tags and commits.
- ESCO: needs an e-mail address and accepting a privacy statement. Needs the owner's yes.
- Whether ISO/IEC 15944-4 is free to download: sources disagree, the ISO list did not load in a readable form.
- Licence of the EU tender notices, of UN/CEFACT, of GS1 EPCIS, and of OASIS UBL; the terms of BIAN's member portal.
- Who actually pays for ePO work, IOF work and FIBO work, in amounts.
- Any outcome number for any company using these. None found from a neutral source.
- Set-up hours for each ontology: no trustworthy source found; our own test has to measure it.
- The Linked Open Vocabularies registry: its interface answered "not found" twice, so no systematic registry sweep was done.
- FIBO file used: "master/latest" production file. I read it as the 2026 Q3 state, because AboutFIBOProd in git says 20261001; the file itself carries no quarter.
- Token numbers are characters divided by 4. A real tokenizer can differ by a good margin, more so for web addresses.
