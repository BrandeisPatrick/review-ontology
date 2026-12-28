#!/usr/bin/env python3
"""Draw 100 records with a fixed seed from trial/<tag> unique set; fill missing abstracts from OpenAlex by DOI. Usage: sample.py unique.json out.json"""
import json,random,sys,urllib.request,urllib.parse,re,concurrent.futures as cf
U=json.load(open(sys.argv[1])); random.seed(20261227); S=random.sample(U,100)
def fill(r):
    if r["abstract"] or not r["doi"]: return r
    try:
        w=json.load(urllib.request.urlopen(urllib.request.Request("https://api.openalex.org/works/https://doi.org/"+urllib.parse.quote(r["doi"])+"?select=abstract_inverted_index",headers={"User-Agent":"research-script/1.0"}),timeout=20))
        pos=sorted((p,t) for t,ps in (w.get("abstract_inverted_index") or {}).items() for p in ps); r["abstract"]=" ".join(t for _,t in pos); r["filled"]=1
    except Exception as e: pass
    return r
with cf.ThreadPoolExecutor(4) as p: S=list(p.map(fill,S))
json.dump(S,open(sys.argv[2],"w"),indent=1); print(len(U),"->",len(S),"without abstract:",sum(not r["abstract"] for r in S))
