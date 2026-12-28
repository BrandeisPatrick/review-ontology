import subprocess,sys,csv,io,re,os,json
from concurrent.futures import ProcessPoolExecutor
import logging; logging.disable(logging.CRITICAL)
from rdflib import Graph,RDF,OWL,RDFS,URIRef,Literal
R='work/08-efficiency-cost-value/repos/'
def git(repo,*a): return subprocess.run(['git','-C',R+repo,*a],capture_output=True).stdout
def terms_from(graphs,ns):
    s=set();dep=set()
    for g in graphs:
        for t in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty,RDFS.Class,RDF.Property):
            for x in g.subjects(RDF.type,t):
                if isinstance(x,URIRef) and ns in str(x): s.add(str(x))
        for x,o in g.subject_objects(OWL.deprecated):
            if isinstance(x,URIRef) and str(o).lower() in('true','1'): dep.add(str(x))
    return s,dep&s
def gist(tag):
    names=[n for n in git('gist','ls-tree','-r','--name-only',tag).decode().split('\n') if re.search(r'gist[A-Za-z]*\.(ttl|owl)$',n) and not re.search(r'Validation|MediaTypes|Prefix|Deprecated|migration|test',n,re.I)]
    gs=[]
    for n in names:
        b=git('gist','show',f'{tag}:{n}')
        g=Graph()
        for f in('turtle','xml'):
            try: g=Graph(); g.parse(data=b,format=f); break
            except Exception: g=Graph()
        gs.append(g)
    return terms_from(gs,'gist')
def so(rel):
    s=set();sup=set()
    for k in('types','properties'):
        for pat in('schemaorg-all-https-','schemaorg-all-http-','all-layers-'):
            b=git('schemaorg','show',f'HEAD:data/releases/{rel}/{pat}{k}.csv').decode('utf8','replace')
            if b: break
        for r in csv.DictReader(io.StringIO(b)):
            i=re.sub('^https?://schema.org/','',r['id']);s.add(i)
            if r.get('supersededBy'): sup.add(i)
    return s,sup
def fibo(tag):
    d=f'{R}fibo_{tag}'
    if not os.path.isdir(d): git('fibo','worktree','add','--detach',d,tag)
    gs=[];bad=0
    for root,ds,fs in os.walk(d):
        ds[:]=[x for x in ds if x not in('etc','.git','.github')]
        for f in fs:
            if f.endswith('.rdf'):
                g=Graph()
                try:g.parse(os.path.join(root,f),format='xml');gs.append(g)
                except Exception:bad+=1
    return terms_from(gs,'fibo/ontology')+(bad,)
def rep(name,vs,fn):
    with ProcessPoolExecutor(4) as ex: data=list(ex.map(fn,vs))
    print('##',name);print('from|to|terms_from|terms_to|removed_iri|removed_localname|added|deprecated_in_to')
    loc=lambda S:{re.split(r'[/#]',x)[-1] for x in S}
    for (a,A),(b,B) in zip(zip(vs,data),list(zip(vs,data))[1:]):
        print(a,b,len(A[0]),len(B[0]),len(A[0]-B[0]),len(loc(A[0])-loc(B[0])),len(B[0]-A[0]),len(B[1]),*(('unparsed',B[2]) if len(B)>2 else ()),sep='|')
w=sys.argv[1]
if w=='gist': rep('gist',['v9.0.0','v10.0.0','v11.0.0','v12.0.0','v13.0.0','v14.0.0','v14.1.0'],gist)
if w=='so': rep('schema.org',['10.0','12.0','14.0','15.0','22.0','23.0','26.0','28.0','28.1','29.0','29.4','30.0','30.1'],so)
def fiboprod(tag):
    d=f'{R}fibo_{tag}';gs=[];tot=0;levels={}
    for root,ds,fs in os.walk(d):
        ds[:]=[x for x in ds if x not in('etc','.git','.github')]
        for f in fs:
            if f.endswith('.rdf'):
                p=os.path.join(root,f);raw=open(p,encoding='utf8',errors='replace').read();tot+=1
                m=re.search(r'hasMaturityLevel rdf:resource="[^"]*?([A-Za-z]+)"',raw);lv=m.group(1) if m else 'none'
                levels[lv]=levels.get(lv,0)+1
                if lv=='Release':
                    g=Graph();g.parse(p,format='xml');gs.append(g)
    return terms_from(gs,'fibo/ontology')+(str(levels),)
if w=='fiboprod': rep('FIBO (files marked maturity level Release only)',['master_2021Q4','master_2022Q4','master_2023Q4','master_2024Q4','master_2025Q4','master_2026Q3'],fiboprod)
if w=='fibo': rep('FIBO (all modules incl. development)',['master_2021Q4','master_2022Q4','master_2023Q4','master_2024Q4','master_2025Q4','master_2026Q3'],fibo)
