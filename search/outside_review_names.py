#!/usr/bin/env python3
"""Which ready-made ontologies did the 174 studies use? Usage: outside_review_names.py 12_extraction_and_quality_sheet.xlsx (field F6 Ontology; Zenodo 10.5281/zenodo.23599268, CC BY 4.0)"""
import openpyxl,re,sys
R=list(openpyxl.load_workbook(sys.argv[1],read_only=True)["Extraction_and_QA"].iter_rows(values_only=True)); D=[dict(zip(R[0],r)) for r in R[1:]]
print("studies",len(D))
for k in ["FIBO|Financial Industry Business","schema\\.org","GoodRelations","gist","BFO|Basic Formal","DOLCE","UFO|Unified Foundational","SUMO","IOF|Industrial Ontolog\\w+ Foundry","GS1|EPCIS","REA","FIGI","ArchiMate","PROV|PROV-O","FOAF","SNOMED","Gene Ontology|\\bGO\\b","IFC|BOT|Brick"]:
    f=0 if k in("REA","gist","IOF|Industrial Ontolog\\w+ Foundry") else re.I
    x=[r["study_id"] for r in D if re.search(r"(?<![A-Za-z])("+k+r")(?![A-Za-z])",str(r["F6 Ontology"]),f)]; print(k,len(x)," ".join(x[:12]))
