# Licences: business and industry ontologies

Read on 2026-12-27. "Quoted from" is the file or page I opened. Commit = the state I downloaded.
Not legal advice. Flags: SA = ShareAlike (a changed version must carry the same licence), NC = non-commercial, MEMBER = paid or members only, NONE = no licence statement found.

## Open, can be used in a business report and in a test

| Item | Licence, as written | Quoted from | Flag |
|---|---|---|---|
| FIBO | "The MIT License (MIT) Copyright (c) 2020 Enterprise Data Management Council" | https://github.com/edmcouncil/fibo/blob/master/LICENSE (commit c1a1fc127f) | none. "FIBO is a trademark of EDM Council, Inc." (README) |
| OMG Commons 1.3 (FIBO and IOF build on it) | "Permission is hereby granted, free of charge ... See https://opensource.org/licenses/MIT" | `dct:license` in https://www.omg.org/spec/Commons/20250801/ ttl files | MIT for the ttl files. The PDF specification has its own OMG terms |
| gist 14.1.0 | "Attribution 4.0 International" | https://github.com/semanticarts/gist LICENSE.txt, tag v14.1.0 | Attribution; README asks that gist terms stay in the gist namespace |
| IOF Release_202604 | "Creative Commons Attribution 4.0 International (CC BY 4.0) Copyright (c) 2022, 2023, 2024, 2025, 2026 Open Applications Group" | https://github.com/iofoundry/ontology/blob/master/LICENSE (commit 6031d1cbad) | Changed: the tag Release_202603 still has "MIT License Copyright (c) 2022 Industrial Ontologies Foundry" |
| Common Core Ontologies | "BSD 3-Clause License Copyright (c) 2017, CUBRC, INC" | https://github.com/CommonCoreOntology/CommonCoreOntologies LICENSE | none |
| GS1 Web Vocabulary 1.19 | "Licensed under the Apache License, Version 2.0" | `schema:license` in https://ref.gs1.org/voc/ and LICENSE in https://github.com/gs1/WebVoc | The same text warns about possible third-party patents |
| GoodRelations 1.0 | "available under the Creative Commons Attribution 3.0 Unported license" | `dc:rights` in http://purl.org/goodrelations/v1.owl | Attribution sentence is prescribed |
| EU Core Business / Person / Location / Public Organisation / CCCEV | "All material in this repository is published under the licence CC-BY 4.0, unless explicitly otherwise mentioned" | README of https://github.com/SEMICeu/Core-Business-Vocabulary and sister repos | none |
| DPROD | "Creative Commons Attribution 4.0 International (CC BY 4.0) Copyright (c) 2024-2026 Enterprise Knowledge Graph Forum, EDM Council, Inc." | https://github.com/EKGF/dprod LICENSE | none |
| SAREF 4.1.1, SAREF4INMA 2.1.1 | `dcterms:license <https://forge.etsi.org/etsi-software-license>`; that address leads to a page saying "licensed under the terms of the BSD-3-Clause LICENSE" | the ttl files at https://saref.etsi.org/core/v4.1.1/ and https://forge.etsi.org/index.php/legal-matters | none |
| HL7 FHIR R5 RDF | "We dedicate the FHIR specification to the public domain using CC0 1.0" | https://hl7.org/fhir/R5/license.html | FHIR name and logo are trademarks; medical code lists inside have their own licences |
| LKIF core | "Attribution 4.0 International" (README: "20260223 - Updated License to CC BY 4.0") | https://github.com/RinkeHoekstra/lkif-core LICENSE | none |
| W3C ORG 0.8 | `dct:license <http://www.opendatacommons.org/licenses/pddl/1.0/>` | https://www.w3.org/ns/org.ttl | none |
| ODRL 2.2 | `dct:license <https://www.w3.org/Consortium/Legal/2002/ipr-notice-20021231#Copyright/>` | https://www.w3.org/ns/odrl/2/ODRL22.ttl | W3C document terms, read them before publishing a changed copy |
| OCDS schema | "Copyright (c) 2014-2017 Open Contracting Partnership Licensed under the Apache License, Version 2.0" | https://github.com/open-contracting/standard LICENSE | none |
| Apache Ossie (formerly OSI) | Apache License, Version 2.0 (file headers) | https://github.com/apache/ossie | Draft, incubating |
| Microsoft Common Data Model | "under the Creative Commons Attribution 4.0 International Public License ... any code in the repository under the MIT License" | https://github.com/microsoft/CDM README | No rights to Microsoft names or logos |
| Cloud Information Model | "This project is licensed under the terms of the Apache 2.0 license" | https://github.com/cloudinformationmodel/cloudinformationmodel README | Dead project |
| TM Forum Open APIs (JSON, built on the SID; TMF632, TMF651) | Apache License Version 2.0 | LICENSE in https://github.com/tmforum-apis/TMF651_AgreementManagement | The SID model itself: see below |
| B2MML 0700 (ISA-95 in XML) | "Permission to use, copy, modify, or redistribute this Work ... for any purpose and without fee or royalty is hereby granted provided MESA International is acknowledged" | https://github.com/MESAInternational/B2MML-BatchML LICENSE | Prescribed attribution sentence |
| ISA-95 / DIN EN 62264-2 pattern (HSU Hamburg) | "MIT License Copyright (c) 2019 ConstantinHildebrandt" | https://github.com/hsu-aut/Industrial-Standard-Ontology-Design-Patterns | none |
| BIAN public repository (API files, not OWL) | Apache License Version 2.0 | https://github.com/bian-official/public LICENSE | Terms of the member portal not read |
| O*NET 31.1 database | `"license": "https://creativecommons.org/licenses/by/4.0/"` | https://www.onetcenter.org/database.html | Attribution |

## Open, but with a string attached

| Item | Licence, as written | Quoted from | Flag |
|---|---|---|---|
| Schema.org 30.1 | Vocabulary: "The Sponsors' copyrights in the schema are licensed to website publishers and other third parties under the Creative Commons Attribution-ShareAlike License (version 3.0)". Repository: Apache License 2.0 | https://schema.org/docs/terms.html ; https://github.com/schemaorg/schemaorg LICENSE | SA. Two different statements. If we publish a changed copy or a cut-down slice, CC BY-SA 3.0 is the careful reading |
| ePO 5.2.0 | "the reuse of the Ontology is authorised under the European Union Public Licence v1.2" ; README: documents CC BY 4.0, "source code and other scripts" EUPL v1.2 | `dcterms:license` in ePO_core.ttl ; https://github.com/OP-TED/ePO | SA-like: EUPL asks that changed versions stay under EUPL or a compatible licence |
| Valueflows 1.1.1 | "Attribution-ShareAlike 4.0 International" | https://github.com/valueflows/valueflows LICENSE.txt | SA |
| Product Types Ontology | "all ontology class definitions provided in here are available under the very same license" (CC BY-SA 3.0, from Wikipedia) | http://www.productontology.org/ | SA |

## Closed, restricted or unclear: leave out of the test

| Item | What I read | Source | Flag |
|---|---|---|---|
| eClassOWL 5.1.4 | "It may be used FOR RESEARCH PURPOSES ONLY, not for commercial applications." | http://www.heppnetz.de/projects/eclassowl/ | NC |
| ECLASS | "it is necessary to obtain a license via our Shop or become a member of ECLASS e.V."; price list valid from 2020-12-01: single release EUR 700 (up to 50 staff) to EUR 45,870 (over 100,000) | https://eclass.eu/en/eclass-standard/prices ; https://www.eclass.eu/fileadmin/Redaktion/pdf-Dateien/Sonstige_Dateien/ecl-prices_en-V10.1.pdf | MEMBER / paid. Prices are 6 years old |
| ACORD | "Once you join the proper ACORD membership or participation program, you will need to set up an account"; Reference Architecture by subscription | https://www.acord.org/standards-architecture/acord-data-standards ; .../reference-architecture | MEMBER |
| ESCO | Download needs an e-mail address and acceptance of a privacy statement, so I did not download it. The site's general notice is CC BY 4.0 (search snippet, NOT CHECKED) | https://esco.ec.europa.eu/en/use-esco/download | needs the owner's yes |
| GS1 EPCIS 2.0 + CBV | The LICENSE file is only a disclaimer about patents, no copyright licence | https://github.com/gs1/EPCIS | NONE |
| UN/CEFACT Buy-Ship-Pay vocabulary D23B | No licence in the JSON-LD file or on the About page; page footer only links "Terms and Conditions of Use" | https://vocabulary.uncefact.org/about | NONE found |
| TM Forum SID, UNSPSC, ISO/IEC 15944-4, ISA-95 text, connectSpec, HR Open | Pages blocked or without a readable licence | see "Could not check" in notes/05-business-ontologies.md | unclear |
| UBL 2.4 / 2.5 | Free download from OASIS; OASIS IPR text not read | https://docs.oasis-open.org/ubl/ | NOT CHECKED |
| Palantir, Microsoft Fabric IQ, SAP, ServiceNow, Snowflake | Product features under contract | vendor pages | closed |
