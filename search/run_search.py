#!/usr/bin/env python3
"""Run one search round over all sources in parallel. Usage: run_search.py S2 R1 [outdir_full]
Writes trial/<S>_<R>_records.csv (no abstracts), trial/<S>_<R>_hits.csv (URL + hit count), and full records with
abstracts to outdir_full (kept out of the repository because abstracts may be copyrighted)."""
import csv,json,re,sys,time,os,urllib.parse,urllib.request,concurrent.futures as cf,xml.etree.ElementTree as ET
from datetime import datetime,timezone
H=os.path.dirname(os.path.abspath(__file__)); S,R=sys.argv[1:3]; FULL=sys.argv[3] if len(sys.argv)>3 else "/tmp"
CFG=json.load(open(f"{H}/strings.json")); Q=CFG[S][R]; Y0,Y1=CFG["window"]
UA={"User-Agent":"research-script/1.0"}; HITS=[]; START=time.time(); LIMIT=55
def get(u,tries=4,wait=3):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429,503) or k==tries-1 or time.time()-START>LIMIT: raise
            time.sleep(wait*(k+1))
def log(src,q,url,hits,got,note=""): HITS.append(dict(search=S,round=R,source=src,query=q,url=url,hits=hits,fetched=got,note=note,run_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")))
def rec(src,i,doi,title,year,abs_="",kind=""):
    return dict(source=src,id=i or "",doi=(doi or "").lower().replace("https://doi.org/",""),title=re.sub(r"\s+"," ",re.sub(r"<[^>]+>","",title or "")).strip(),year=year or "",type=kind or "",abstract=re.sub(r"\s+"," ",abs_ or "").strip())
def many(f,pause=1.2):
    def g(q):
        out=[]
        for x in ([q] if isinstance(q,str) else q):
            try: out+=f(x)
            except Exception as e: log(f.__name__,x,"","","",f"FAILED: {e!r}")
            time.sleep(pause)
        return out
    return g
def oaf(q):
    p=q.split("|||"); return f"title_and_abstract.search:{q}" if len(p)==1 else f"title.search:{p[0]},title_and_abstract.search:{p[1]}"
def openalex(q):
    out=[];page=1;n=None;u0=None
    while page<=25 and time.time()-START<LIMIT:
        u="https://api.openalex.org/works?"+urllib.parse.urlencode({"filter":f"{oaf(q)},publication_year:{Y0}-{Y1}","per-page":200,"page":page,"select":"id,doi,title,publication_year,type,abstract_inverted_index"})
        u0=u0 or u; d=json.loads(get(u)); n=d["meta"]["count"]
        for w in d["results"]:
            ab=w.get("abstract_inverted_index") or {}; pos=sorted((p,t) for t,ps in ab.items() for p in ps)
            out.append(rec("openalex",w["id"],w["doi"],w["title"],w["publication_year"]," ".join(t for _,t in pos),w["type"]))
        if page*len(d["results"] or [0])>=n or not d["results"] or len(out)>=n: break
        page+=1; time.sleep(1.1)
    log("OpenAlex",q,u0,n,len(out)); return out
def semanticscholar(q):
    out=[];tok=None;n=None;u0=None
    while True:
        p={"query":q,"fields":"title,year,abstract,externalIds","year":f"{Y0}-{Y1}"}; 
        if tok: p["token"]=tok
        u="https://api.semanticscholar.org/graph/v1/paper/search/bulk?"+urllib.parse.urlencode(p); u0=u0 or u
        d=json.loads(get(u,tries=9,wait=2)); n=d["total"]
        for w in d["data"]:
            x=w.get("externalIds") or {}; out.append(rec("semanticscholar",w["paperId"],x.get("DOI") or (f"10.48550/arxiv.{x['ArXiv']}" if x.get("ArXiv") else ""),w["title"],w["year"],w["abstract"]))
        tok=d.get("token")
        if not tok or time.time()-START>LIMIT: break
        time.sleep(2)
    log("Semantic Scholar",q,u0,n,len(out)); return out
def arxiv(q):
    out=[];st=0;n=1;u0=None;A="{http://www.w3.org/2005/Atom}"
    while st<n and time.time()-START<LIMIT:
        u="https://export.arxiv.org/api/query?"+urllib.parse.urlencode({"search_query":q,"start":st,"max_results":300}); u0=u0 or u
        r=ET.fromstring(get(u)); n=int(r.find("{http://a9.com/-/spec/opensearch/1.1/}totalResults").text)
        for e in r.findall(A+"entry"):
            i=e.find(A+"id").text.split("/abs/")[-1]; b=re.sub(r"v\d+$","",i); d=e.find("{http://arxiv.org/schemas/atom}doi")
            out.append(rec("arxiv",b,f"10.48550/arxiv.{b}",e.find(A+"title").text,e.find(A+"published").text[:4],e.find(A+"summary").text,"preprint"))
        st+=300; time.sleep(3)
    log("arXiv",q,u0,n,len(out)); return out
def dblp(blocks):
    f=" && ".join(f'REGEX(STR(?title), "{b}", "i")' for b in blocks)
    q=f'PREFIX dblp: <https://dblp.org/rdf/schema#> SELECT ?pub ?title ?year ?doi WHERE {{ ?pub dblp:title ?title . ?pub dblp:yearOfPublication ?year . OPTIONAL {{ ?pub dblp:doi ?doi }} FILTER({f}) }} LIMIT 10000'
    u="https://sparql.dblp.org/sparql?"+urllib.parse.urlencode({"query":q}); b=json.loads(get(u))["results"]["bindings"]; v=lambda x,k:x.get(k,{}).get("value","")
    out={v(x,"pub"):rec("dblp",v(x,"pub"),v(x,"doi"),v(x,"title").rstrip("."),v(x,"year")) for x in b if Y0<=int(v(x,"year")[:4])<=Y1}; log("DBLP (SPARQL)"," AND ".join(blocks),u,len(out),len(out),"title only"); return list(out.values())
def crossref(qs):
    out=[]
    for q in qs:
        if time.time()-START>LIMIT: log("Crossref",q,"","","","skipped: time"); continue
        u="https://api.crossref.org/works?"+urllib.parse.urlencode({"query.bibliographic":q,"filter":f"from-pub-date:{Y0},until-pub-date:{Y1}","rows":100,"select":"DOI,title,issued,abstract,type"})
        try: d=json.loads(get(u))["message"]
        except Exception as e: log("Crossref",q,u,"","",f"failed: {e}"); continue
        for w in d["items"]: out.append(rec("crossref",w["DOI"],w["DOI"],(w.get("title") or [""])[0],(w.get("issued",{}).get("date-parts") or [[""]])[0][0],re.sub(r"<[^>]+>"," ",w.get("abstract","")),w.get("type")))
        log("Crossref",q,u,d["total-results"],len(d["items"]),"ranked, any-word match; first 100 kept"); time.sleep(1.5)
    return out
def github(qs):
    out=[]
    for q in qs:
        u="https://api.github.com/search/repositories?"+urllib.parse.urlencode({"q":q,"per_page":50}); d=json.loads(get(u))
        out+=[rec("github",w["html_url"],"",w["full_name"],w["created_at"][:4],w["description"] or "","repository") for w in d["items"]]
        log("GitHub repositories",q,u,d["total_count"],len(d["items"]),"first 50 kept"); time.sleep(3)
    return out
def zenodo(qs):
    out=[]
    for q in qs:
        u="https://zenodo.org/api/records?"+urllib.parse.urlencode({"q":q,"size":25}); d=json.loads(get(u))
        out+=[rec("zenodo",w["links"].get("self_html",""),w.get("doi"),w["metadata"]["title"],w["metadata"].get("publication_date","")[:4],re.sub(r"<[^>]+>"," ",w["metadata"].get("description",""))[:3000],w["metadata"]["resource_type"]["type"]) for w in d["hits"]["hits"]]
        log("Zenodo",q,u,d["hits"]["total"],len(d["hits"]["hits"]),"first 25 kept"); time.sleep(2)
    return out
dblp1=lambda q: dblp(q) if isinstance(q[0],str) else sum((dblp(x) for x in q),[])
Q={k:v for k,v in Q.items() if k[0]!="_" and v}
F=dict(openalex=many(openalex),semanticscholar=many(semanticscholar,2),arxiv=many(arxiv,3),dblp=dblp1,crossref=crossref,github=github,zenodo=zenodo); ALL=[]
only=sys.argv[4].split(",") if len(sys.argv)>4 else list(Q)
with cf.ThreadPoolExecutor(8) as p:
    fs={p.submit(F[k],Q[k]):k for k in Q if k in only and k in F}
    for f in cf.as_completed(fs):
        try: ALL+=f.result()
        except Exception as e: log(fs[f],str(Q[fs[f]]),"","","",f"FAILED: {e!r}")
tag=f"{S}_{R}"+("" if len(sys.argv)<5 else "_"+"-".join(only))
json.dump(ALL,open(f"{FULL}/{tag}_full.json","w"))
for name,rows in (("records",[{k:v for k,v in r.items() if k!="abstract"} for r in ALL]),("hits",sorted(HITS,key=lambda h:h["source"]))):
    with open(f"{H}/trial/{tag}_{name}.csv","w",newline="") as f:
        w=csv.DictWriter(f,rows[0].keys()); w.writeheader(); w.writerows(rows)
for h in sorted(HITS,key=lambda h:h["source"]): print(h["source"],"|",str(h["query"])[:60],"| hits",h["hits"],"| got",h["fetched"],"|",h["note"])
print("total",len(ALL),"sec",round(time.time()-START))
