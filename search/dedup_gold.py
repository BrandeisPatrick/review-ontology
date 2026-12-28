#!/usr/bin/env python3
"""Usage: dedup_gold.py full.json [full2.json ...] tag. Merges by DOI, then by normalised title; checks gold.csv."""
import json,re,sys,csv,os,collections
H=os.path.dirname(os.path.abspath(__file__)); *F,tag=sys.argv[1:]; R=[r for f in F for r in json.load(open(f))]
nt=lambda t:re.sub(r"[^a-z0-9]","",t.lower()); par=list(range(len(R)))
def find(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
seen={}
for i,r in enumerate(R):
    ks=[("d",r["doi"])] if r["doi"] else []
    t=nt(r["title"])
    if len(t)>=25: ks.append(("t",t[:120]))
    elif t: ks.append(("ty",t,str(r["year"])))
    for k in ks:
        if k in seen: par[find(i)]=find(seen[k])
        else: seen[k]=i
G=collections.defaultdict(list)
for i,r in enumerate(R): G[find(i)].append(r)
U=[]
for g in G.values():
    b=max(g,key=lambda r:(len(r["abstract"])>0,bool(r["doi"]),len(r["abstract"]))); b=dict(b); b["sources"]=";".join(sorted({r["source"] for r in g})); b["dois"]=";".join(sorted({r["doi"] for r in g if r["doi"]})); U.append(b)
U.sort(key=lambda r:(nt(r["title"]),r["doi"]))
json.dump(U,open(os.path.join(os.path.dirname(F[0]),f"{tag}_unique.json"),"w"))
with open(f"{H}/trial/{tag}_unique.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["title","year","doi","type","sources","has_abstract"]); [w.writerow([u["title"],u["year"],u["doi"],u["type"],u["sources"],int(bool(u["abstract"]))]) for u in U]
c=collections.Counter(r["source"] for r in R); only=collections.Counter(u["sources"] for u in U if ";" not in u["sources"])
print(tag,"records",len(R),"unique",len(U),"dups",len(R)-len(U),"no abstract",sum(not u["abstract"] for u in U)); print("by source",dict(c)); print("found by one source only",dict(only))
rows=[]
for g in csv.DictReader(open(f"{H}/gold.csv")):
    s=sorted({r["source"] for r in R if (g["doi"] and r["doi"]==g["doi"]) or nt(r["title"])==nt(g["title"])}); rows.append({**g,"found_by":";".join(s),"found":int(bool(s))})
with open(f"{H}/trial/{tag}_gold.csv","w",newline="") as f: w=csv.DictWriter(f,rows[0].keys()); w.writeheader(); w.writerows(rows)
for st in "AB":
    for fr in ("S1","S2"):
        x=[r for r in rows if r["set"]==st and r["for"]==fr]
        if x: print("gold",st,fr,sum(r["found"] for r in x),"/",len(x))
for r in rows: print(r["found"],r["set"],r["for"],r["title"][:70],"|",r["found_by"])
