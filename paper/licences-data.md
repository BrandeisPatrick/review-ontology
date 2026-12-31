# Data licences (checked 2026-12-27)

Only what we read ourselves is quoted. "NOT FOUND" means we looked and saw no licence. This is not legal advice.

## Recommended sets

| Data | Licence, as written | Where it is written | What we must do |
|---|---|---|---|
| Trafford supplier spend | "UK Open Government Licence (OGL)" | data.gov.uk record https://www.data.gov.uk/dataset/expenditure-exceeding-500-gbp-supplier-spend (licence field, read through the catalogue API) | Name the source, link the licence |
| Trafford contracts register | "UK Open Government Licence (OGL)" | https://ckan.publishing.service.gov.uk/api/3/action/package_show?id=trafford-council-contracts-register | Same |
| Contracts Finder | "http://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/" | field `license` in each API answer, https://www.contractsfinder.service.gov.uk/Published/Notices/OCDS/Search | Same |
| Find a Tender | "Notice data is available under the Open Government Licence" | https://www.find-tender.service.gov.uk/Developer/Documentation | Same |
| Companies House company data | "Creative Commons Attribution" (no version given) | https://www.data.gov.uk/dataset/4462e41a-7413-4359-97f5-420b6ca5f9c0/basic-company-data . The download page itself states no licence; Companies House's own licence page returned 403 | Name the source; confirm the terms before publishing |
| GLEIF | "provided under the CC0 licence, see CC0 1.0 Universal" | https://www.gleif.org/en/meta/lei-data-terms-of-use | Nothing required; name it anyway |
| CUAD | `cc-by-4.0`; the maker's page says "CC BY 4.0" | https://huggingface.co/datasets/theatticusproject/cuad , https://www.atticusprojectai.org/cuad | Name the source |
| AdventureWorks | "MIT License." Copyright (c) Microsoft Corporation | https://raw.githubusercontent.com/microsoft/sql-server-samples/master/license.txt | Keep the notice with any copy |

**The Open Government Licence v3.0** lets us "exploit the Information commercially and non-commercially". It "does not cover: personal data in the Information".
Text: https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/ . Required line if the maker gives none:
"Contains public sector information licensed under the Open Government Licence v3.0."

## Runner-ups and extra sources

| Data | Licence, as written | Where |
|---|---|---|
| Payment practices, gender pay gap, modern slavery registry | "All content is available under the Open Government Licence v3.0, except where otherwise stated" | footer of each site: https://check-payment-practices.service.gov.uk/ , https://gender-pay-gap.service.gov.uk/viewing/download , https://modern-slavery-statement-registry.service.gov.uk/download |
| CQC care directory | "Our data is made available under the Open Government Licence" | https://www.cqc.org.uk/about-us/transparency/using-cqc-data |
| City of York payments | "Open Government Licence 2.0 (United Kingdom)" | https://data.yorkopendata.org/dataset/all-payments-to-suppliers |
| CFPB complaints | `CC0` | field `license` in the API answer, https://www.consumerfinance.gov/data-research/consumer-complaints/search/api/v1/ . The narratives archive page does not repeat it |
| Online Retail II | "Creative Commons Attribution 4.0 International (CC BY 4.0)" | https://archive.ics.uci.edu/dataset/502/online+retail+ii |
| Contoso V2 data | "MIT License, Copyright (c) 2024 SQLBI" | LICENSE in https://github.com/sql-bi/Contoso-Data-Generator-V2-Data |
| ContractNLI | "Our dataset is released under CC BY 4.0" | https://stanfordnlp.github.io/contract-nli/ . One Hugging Face copy (kiddothe2b) says CC BY-NC-SA 4.0: use the original |
| ACORD | "Creative Commons Attribution 4.0 (CC BY 4.0), allowing both commercial and non-commercial use" | README of TheAtticusProject/acord |
| LEDGAR in LexGLUE | `cc-by-4.0` | https://huggingface.co/datasets/coastalcph/lex_glue |
| San Francisco payments | "Open Data Commons Public Domain Dedication and License" | https://data.sfgov.org/api/views/n9pm-xkyq.json |
| NYC City Record | "Public Domain" | https://data.cityofnewyork.us/api/views/qyyg-4tf5.json |
| PPP loans | "U.S. Government Works" | https://data.sba.gov/dataset/ppp-foia |
| Splink demo sets | MIT License | LICENSE in moj-analytical-services/splink_datasets |
| Raha / Baran repository | Apache License 2.0 | LICENSE.md in BigDaMa/raha (rights in the source data not stated) |
| Spider 2.0 / BEAVER / EnterpriseBench | MIT | LICENSE files; Hugging Face tag for EnterpriseBench |
| BI-Bench (ankush31089) | Apache License 2.0 | LICENSE in the repository |

## Blocked, limited or unclear for a business report

| Data | Problem |
|---|---|
| West Northamptonshire files | Site says "Commercial use of this material may only be made with the express, written permission of West Northamptonshire Council" (https://www.westnorthants.gov.uk/your-council/copyright-statement) |
| North Northamptonshire files | No licence found for the files |
| Olist | CC BY-NC-SA 4.0: NonCommercial |
| SALT (SAP) | CC BY-NC 4.0: NonCommercial |
| CRMArena-Pro (Salesforce) | CC BY-NC 4.0: NonCommercial |
| OpenSanctions pairs | "OpenSanctions is free for non-commercial users. Businesses must acquire a data license to use the dataset" |
| BIRD | CC BY-SA 4.0: ShareAlike, so a set we derive must carry the same licence |
| TPC-H / TPC-DI | Own licence agreement (v2.2) with rules on publishing results |
| USAspending | No licence found. The FPDS notice limits "D&B Open Data" (names, addresses) in bulk for award notices dated before 4/4/2022: https://fpds.gov/help/DnB.htm |
| Chicago | "See Terms of Use": read before use |
| Instacart | Maker's page is gone; a third party's re-upload is labelled CC0, which proves nothing |
| Enron | No licence; private mail of real people |
| KramaBench, CleanML, WDC Products, DeepMatcher data | No licence found for the data |
| SEC EDGAR, SAM.gov, TED notice, NHTSA, NC voter, JRC, 311 | Terms NOT CHECKED |

## Companies House follow-up on December 30, 2026

The [Basic Company Data catalogue](https://www.data.gov.uk/dataset/4462e41a-7413-4359-97f5-420b6ca5f9c0/basic-company-data) identifies Creative Commons Attribution. Its [generic licence link](https://opendefinition.org/licenses/cc-by/) points to an overview of 4.0 and full texts for several versions. The catalogue itself does not state a version. The footer licence for the web page cannot resolve this.

[Companies House guidance for data products](https://www.gov.uk/guidance/companies-house-data-products) and [the copyright statement, sections 2.2 and 3](https://www.gov.uk/government/publications/companies-house-accreditation-to-information-fair-traders-scheme/public-task-copyright-and-crown-copyright) distinguish public register information from guidance. The provider does not impose additional use restrictions on the register information. Users remain responsible for privacy and third-party rights. Attribute Companies House, avoid Crown insignia, and keep the version and applicable rights open for review before sharing or provider transmission. This records published guidance. No redistribution permission has been inferred.

## Registry metadata check on December 31, 2026

The [UK catalogue API](https://data.gov.uk/api/action/package_show?id=basic-company-data) and [publishing service](https://ckan.publishing.service.gov.uk/api/3/action/package_show?id=basic-company-data) returned the same catalogue ID and generic `cc-by` identifier. Neither response gave a version, a custom licence or a versioned resource licence. A [third-party index](https://open-data.org.uk/dataset/data_gov_uk/4462e41a-7413-4359-97f5-420b6ca5f9c0) labels it 4.0. That label alone cannot establish the terms of the original files. Retain the version and third-party rights check before affected transfers. No permission inferred and no data transmitted to a model provider.

## Two Companies House products

December 31, 2026. The [name lookup](../work/scripts/v2_data/build_corpus.py) reads a bulk names file. Its [catalogue](https://www.data.gov.uk/dataset/4462e41a-7413-4359-97f5-420b6ca5f9c0/basic-company-data) lists CC BY without a version. The [company collector](../work/scripts/v2_data/pull_company_records.py) instead reads the JSON company URI service. The [record builder](../work/scripts/v2_data/measure_corpus.py) uses those fields. The [URI catalogue](https://www.data.gov.uk/dataset/5a33338a-e142-4f05-9458-ca7283f410b3/company-identifiers-uris) cites sections 47 and 50 of the Copyright, Designs and Patents Act and Schedule 1 of the Database Regulations. A bulk licence cannot by itself establish the terms for these records.

The [product guidance](https://www.gov.uk/guidance/companies-house-data-products) distinguishes both routes and permits software use of the URI data. The [reuse statement](https://www.gov.uk/government/publications/companies-house-accreditation-to-information-fair-traders-scheme/public-task-copyright-and-crown-copyright) leaves third-party copyright checks with the user. Attribute Companies House. The [privacy guidance](https://www.gov.uk/guidance/your-personal-information-on-the-companies-house-register) explains why an office address can be residential. Check applicable rights and privacy before provider use. No external sharing decision follows from the catalogue.

## Provider handling before any use of study records

December 31, 2026. The [Companies House FAQ](https://resources.companieshouse.gov.uk/infoAndGuide/faq/publicDataProduct.shtml) does not settle the bulk licence version. Keep the separate URI terms and third-party checks above. Check any intended payload against both the source rights and the actual receiving service. Local masking and public access to an underlying record do not settle this.

Anthropic's [commercial retention guidance](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data) describes deletion of standard API inputs and outputs within 30 days, with exceptions. Its [model and feature guidance](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention) distinguishes API arrangements, workspace settings and features that store data. The named covered-model list checked today does not include Haiku 5.5. This does not establish zero retention for a particular account. The organization settings, account-specific terms and permission to process these records or questions externally are unverified. Do not send study content, including token-count requests, until those points are resolved. No transfer was made in this review.
