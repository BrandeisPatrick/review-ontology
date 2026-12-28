#!/usr/bin/env python3
"""Look for existing reviews 2018-2026 (OpenAlex, title words). Writes trial/reviews_candidates.csv and trial/reviews_hits.csv"""
import urllib.request,urllib.parse,json,time,csv,os
H=os.path.dirname(os.path.abspath(__file__))
RV='("systematic review" OR "literature review" OR survey OR "mapping study" OR "state of the art" OR "systematic mapping" OR overview)'
Q={"enterprise knowledge graph reviews":f'title.search:("knowledge graph" OR "knowledge graphs"),title_and_abstract.search:{RV} AND ("enterprise knowledge graph" OR "enterprise knowledge graphs" OR "business value" OR "corporate knowledge")',
"business ontology reviews":f'title.search:(ontology OR ontologies OR ontological) AND {RV},title_and_abstract.search:(enterprise OR business OR finance OR "supply chain" OR "e-commerce" OR company)',
"upper ontology reviews":f'title.search:("upper ontologies" OR "upper ontology" OR "foundational ontologies" OR "foundational ontology" OR "top-level ontologies" OR "top-level ontology"),title_and_abstract.search:(review OR survey OR comparison OR comparing)',
"ontology evaluation reviews":f'title.search:(ontology OR ontologies) AND (quality OR evaluation OR assessment) AND {RV}',
"ontology cost reviews":f'title.search:(ontology OR ontologies),title_and_abstract.search:{RV} AND ("cost estimation" OR "return on investment" OR "cost-benefit" OR "development cost")',
"ontology + LLM reviews":f'title.search:(ontology OR ontologies OR "semantic layer") AND ("language models" OR LLM OR RAG OR "retrieval-augmented") AND {RV}'}
rows=[];hits=[]
for k,f in Q.items():
    u="https://api.openalex.org/works?"+urllib.parse.urlencode({"filter":f+",publication_year:2018-2026","per-page":25,"sort":"cited_by_count:desc","select":"doi,title,publication_year,cited_by_count,type"})
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"research-script/1.0"}),timeout=25)); hits.append([k,d["meta"]["count"],u]); print("##",k,d["meta"]["count"])
    for w in d["results"]: rows.append([k,w["title"],w["publication_year"],w["doi"],w["cited_by_count"],w["type"]]); print("  ",w["publication_year"],w["cited_by_count"],(w["title"] or "")[:130],w["doi"])
    time.sleep(1.3)
for n,h,r in(("candidates",["topic","title","year","doi","cited_by","type"],rows),("hits",["topic","hits","url"],hits)):
    with open(f"{H}/trial/reviews_{n}.csv","w",newline="") as f: x=csv.writer(f); x.writerow(h); x.writerows(r)
