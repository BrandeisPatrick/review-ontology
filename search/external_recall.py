#!/usr/bin/env python3
"""External recall test. Usage: external_recall.py 01_included_studies.csv unique.json
Included studies of Alzahrani, Saleh, Bedewi 2026 (Zenodo 10.5281/zenodo.23599268, CC BY 4.0) looked up in our de-duplicated set by DOI or by title inside the reference."""
import csv,json,re,sys,collections
n=lambda t:re.sub(r"[^a-z0-9]","",t.lower())
R=list(csv.DictReader(open(sys.argv[1],encoding="utf-8-sig"))); U=json.load(open(sys.argv[2]))
D={d for u in U for d in u["dois"].split(";") if d}; T=[n(u["title"]) for u in U if len(n(u["title"]))>=30]
def hit(r):
    f=n(r["full_reference"]); return bool(r["doi"].strip()) and r["doi"].lower().strip() in D or any(t in f for t in T)
c=collections.Counter(r["primary_domain"] for r in R); h=collections.Counter(r["primary_domain"] for r in R if hit(r))
for k,v in c.most_common(): print(f"{k}: {h[k]}/{v}")
print("all",sum(h.values()),"/",len(R)); print("effect isolated:",collections.Counter(r["ontology_effect_isolated"] for r in R))
for r in R:
    if r["primary_domain"]=="Finance & Business": print(hit(r),r["ontology_effect_isolated"],r["effect_direction"],r["full_reference"][:230])
