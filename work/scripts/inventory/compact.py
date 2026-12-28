"""compact size: English name + definition per class/property (chars/4), to estimate prompt cost."""
import csv,re,sys
from rdflib import Graph,RDF,RDFS,OWL,URIRef,Namespace
sys.path.insert(0,'../scripts')
SK=Namespace("http://www.w3.org/2004/02/skos/core#"); DCT=Namespace("http://purl.org/dc/terms/"); S=Namespace("https://schema.org/")
def en(os): 
    os=[o for o in os if getattr(o,'language',None) in (None,'en','en-US','en-us')]; return str(os[0]) if os else ''
def load(files):
    g=Graph()
    for f in files:
        try: g.parse(f,format='turtle' if f.endswith(('ttl','n3')) else 'xml')
        except Exception: g.parse(f,format='xml' if f.endswith('ttl') else 'turtle')
    return g
out=[]
for line in open('../scripts/manifest.tsv'):
    n,v,ns,fs=line.rstrip('\n').split('\t')
    if 'ISO 21838-3' in n or 'YAGO' in n: continue
    g=load(fs.split('|')); nss=ns.split('|')
    T={s for t in (OWL.Class,RDFS.Class,OWL.ObjectProperty,OWL.DatatypeProperty,RDF.Property) for s in g.subjects(RDF.type,t) if isinstance(s,URIRef) and (ns=='*' or any(str(s).startswith(x) for x in nss))}
    a=b=noen=0
    for t in T:
        loc=re.split('[#/]',str(t))[-1]; lab=en(list(g.objects(t,SK.prefLabel))+list(g.objects(t,RDFS.label)))
        name=lab if re.match(r'(ont|BFO_|P\d|E\d)',loc) else loc
        d=en(list(g.objects(t,SK.definition))+list(g.objects(t,URIRef("http://www.w3.org/ns/prov#definition")))+list(g.objects(t,RDFS.comment))+list(g.objects(t,DCT.description)))
        if not d: noen+=1
        a+=len(name)+2; b+=len(name)+2+len(re.sub(r'\s+',' ',d))+2
    out.append((n,v,len(T),a//4,b//4,noen)); print(out[-1],flush=True)
csv.writer(open('../compact.csv','w')).writerows(out)
