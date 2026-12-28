"""Search of arXiv for the framework question, as run on 2026-12-27. Run it from an empty folder: it writes seen.json and log.json there.
A1, A2 and A5 failed that day (the site refused too many requests) and must be run again."""
import urllib.request,urllib.parse,time,re,json,xml.etree.ElementTree as ET,sys
Q=[
('A1','all:GraphRAG AND submittedDate:[202606010000 TO 202612312359]',200),
('A2','(ti:"graph" AND abs:"retrieval-augmented generation" AND (abs:"knowledge graph" OR abs:hypergraph)) AND submittedDate:[202606010000 TO 202612312359]',200),
('A3','(abs:LightRAG OR abs:HippoRAG OR abs:RAPTOR) AND submittedDate:[202506010000 TO 202612312359]',200),
('A4','(ti:GraphRAG OR ti:"graph RAG" OR ti:"graph-based RAG") AND submittedDate:[202401010000 TO 202605312359]',200),
('A5','(abs:"knowledge graph construction" AND abs:"large language model" AND (abs:enterprise OR abs:business OR abs:industrial)) AND submittedDate:[202501010000 TO 202612312359]',150),
('A6','(abs:"hypergraph" AND abs:"retrieval-augmented") AND submittedDate:[202401010000 TO 202612312359]',100),
('A7','(abs:"agent memory" AND abs:"knowledge graph") AND submittedDate:[202501010000 TO 202612312359]',150),
('A8','(abs:"schema" AND abs:"knowledge graph" AND abs:"retrieval-augmented" AND abs:"LLM") AND submittedDate:[202501010000 TO 202612312359]',150),
('A9','(abs:"GraphRAG" AND (abs:benchmark OR abs:evaluation OR abs:reproducib*)) AND submittedDate:[202501010000 TO 202612312359]',150),
]
ns={'a':'http://www.w3.org/2005/Atom','o':'http://a9.com/-/spec/opensearch/1.1/'}
seen={};log=[]
for k,q,n in Q:
    u='https://export.arxiv.org/api/query?'+urllib.parse.urlencode(dict(search_query=q,max_results=n,sortBy='submittedDate',sortOrder='descending'))
    for t in range(3):
        try:
            r=ET.fromstring(urllib.request.urlopen(u,timeout=40).read());break
        except Exception as e: print(k,e,file=sys.stderr);time.sleep(4);r=None
    if r is None: log.append((k,q,'ERR',0));continue
    tot=r.find('o:totalResults',ns).text;es=r.findall('a:entry',ns);new=0
    for e in es:
        i=e.find('a:id',ns).text.split('/abs/')[1];b=i.split('v')[0]
        if b not in seen:
            new+=1;seen[b]=dict(id=b,date=e.find('a:published',ns).text[:10],title=re.sub(r'\s+',' ',e.find('a:title',ns).text),abs=re.sub(r'\s+',' ',e.find('a:summary',ns).text),comment=(e.findtext('{http://arxiv.org/schemas/atom}comment') or ''),q=k)
    log.append((k,q,tot,len(es),new));print(k,tot,len(es),new);time.sleep(3)
json.dump(seen,open('seen.json','w'));json.dump(log,open('log.json','w'))
print(len(seen))
