"""Search of OpenAlex for the framework question, as run on 2026-12-27. Run it from an empty folder: it writes oa.json and oalog.json there.
B1 had 601 hits and only 200 were taken: for the rest, raise the pages in f() from (1,2) to (1..7)."""
import urllib.request,urllib.parse,json,concurrent.futures as c
Q=[('B1','GraphRAG','2026-06-01'),('B2','"graph retrieval-augmented generation" framework','2026-06-01'),('B3','"knowledge graph construction" LLM retrieval-augmented','2026-06-01'),('B4','LightRAG','2025-06-01'),('B5','HippoRAG','2025-06-01'),('B6','"knowledge graph" RAG enterprise','2026-01-01'),('B7','hypergraph retrieval-augmented generation','2025-01-01'),('B8','"temporal knowledge graph" agent memory','2025-06-01')]
def f(a):
    k,q,d=a
    out=[];tot=None
    for p in (1,2):
        u='https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':f'title_and_abstract.search:{q},from_publication_date:{d}','per-page':100,'page':p,'select':'id,doi,title,publication_date,cited_by_count,primary_location,abstract_inverted_index'})
        try: r=json.load(urllib.request.urlopen(u,timeout=25))
        except Exception as e: return k,q,d,str(e),out
        tot=r['meta']['count'];out+=r['results']
        if len(r['results'])<100: break
    return k,q,d,tot,out
seen={};log=[]
with c.ThreadPoolExecutor(4) as ex:
    for k,q,d,t,o in ex.map(f,Q):
        n=0
        for w in o:
            key=(w['title'] or '').lower().strip()
            if key and key not in seen:
                n+=1;ii=w.pop('abstract_inverted_index') or {}
                pos=sorted((p,x) for x,ps in ii.items() for p in ps);w['abs']=' '.join(x for _,x in pos);seen[key]=w
        log.append((k,q,d,t,len(o),n));print(k,q,d,t,len(o),n)
json.dump(seen,open('oa.json','w'));json.dump(log,open('oalog.json','w'));print(len(seen))
