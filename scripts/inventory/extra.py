import re,sys,collections,glob,os
from rdflib import Graph,RDF,RDFS,OWL,URIRef,Namespace
S=Namespace("https://schema.org/"); SH=Namespace("http://www.w3.org/ns/shacl#")
g=Graph().parse("schemaorg/schemaorg-current-https.ttl")
DT={S[x] for x in "Text Number Integer Float Date DateTime Time Boolean URL CssSelectorType XPathType PronounceableText".split()}
o=d=b=n=0
for p in set(g.subjects(RDF.type,RDF.Property)):
    r=set(g.objects(p,S.rangeIncludes)); a=bool(r-DT); c=bool(r&DT)
    if a and c:b+=1
    elif a:o+=1
    elif c:d+=1
    else:n+=1
print("schema.org props: object-only",o,"datatype-only",d,"both",b,"none",n)
print("schema.org pending:",sum(1 for t in g.subjects(S.isPartOf,URIRef("https://pending.schema.org"))),"supersededBy",len(set(g.subjects(S.supersededBy,None))), "partOf",collections.Counter(str(x) for x in g.objects(None,S.isPartOf)))
t=open("dolce-iso/Dolce.owl",encoding='utf-8',errors='replace').read()
print("DOLCE ISO decl",{k:len(set(re.findall(r'Declaration\('+k+r'\(([^)]+)\)',t))) for k in ("Class","ObjectProperty","DataProperty","AnnotationProperty","NamedIndividual")},"comments",len(re.findall(r'AnnotationAssertion\((?:rdfs:comment|skos:definition)',t)),"axiom lines",len([l for l in t.splitlines() if re.match(r'(SubClassOf|Equivalent|Disjoint|SubObject|Inverse|ObjectProperty|Functional|Transitive|Symm|Asym|Refl|Irr)',l)]),"bytes",os.path.getsize("dolce-iso/Dolce.owl"),"annotation kinds",collections.Counter(re.findall(r'AnnotationAssertion\((\S+)',t)))
g=Graph().parse("yago46-schema/x/yago-schema.ttl")
print("YAGO schema: sh:path distinct",len(set(g.objects(None,SH.path))),"NodeShapes",len(set(g.subjects(RDF.type,SH.NodeShape))),"rdfs:Class",len(set(g.subjects(RDF.type,RDFS.Class))),"subClassOf",len(list(g.triples((None,RDFS.subClassOf,None)))))
print(sorted({str(x).split('/')[-1] for x in g.subjects(RDFS.subClassOf,None)})[:90])
print(sorted({str(x).split('/')[-1] for x in g.objects(None,SH.path)}))
subs=set();n=0;tr=0
for l in open("yago46-tax/x/yago-taxonomy.ttl",encoding='utf-8',errors='replace'):
    if l.startswith('@') or not l.strip(): continue
    tr+=1
    if 'rdfs:subClassOf' in l: n+=1; subs.add(l.split(None,1)[0])
print("YAGO taxonomy lines",tr,"subClassOf",n,"classes",len(subs))
c=collections.Counter()
seen=set()
for l in open("opencyc-lfs/x/opencyc.owl",encoding='utf-8',errors='replace'):
    for k in re.findall(r'<(owl:Class|owl:ObjectProperty|owl:DatatypeProperty|owl:AnnotationProperty|rdf:Description|rdf:Property) rdf:about',l): c[k]+=1
print("OpenCyc PARTIAL (truncated file)",c)
def kif(files):
    sub=set();inst=0;rel=set();doc=set();ax=0;tot=0;cls=set()
    for f in files:
        s=open(f,encoding='utf-8',errors='replace').read(); tot+=os.path.getsize(f)
        s=re.sub(r'"(?:[^"\\]|\\.)*"','"STR"',s); s=re.sub(r';[^\n]*','',s)
        dep=0
        for ch in s:
            if ch=='(':
                if dep==0: ax+=1
                dep+=1
            elif ch==')': dep-=1
        for a,b in re.findall(r'^\(subclass\s+([^\s()?]+)\s+([^\s()?]+)',s,flags=re.M): cls.add(a);cls.add(b)
        for a in re.findall(r'^\(instance\s+([^\s()?]+)\s+[^\s()?]*(?:Predicate|Relation|Function)\s*\)',s,flags=re.M): rel.add(a)
        for a in re.findall(r'^\(subrelation\s+([^\s()?]+)',s,flags=re.M): rel.add(a)
        for a in re.findall(r'^\(documentation\s+([^\s()?]+)\s+English(?:Written)?Language',s,flags=re.M): doc.add(a)
    return dict(files=len(files),classes=len(cls),relations=len(rel),top_level_statements=ax,pct_doc=round(100*len(doc&(cls|rel))/len(cls|rel),1),bytes=tot,tokens=tot//4)
r="git/sumo/repo/"
print("SUMO Merge",kif([r+"Merge.kif"])); print("SUMO Merge+Mid",kif([r+"Merge.kif",r+"Mid-level-ontology.kif"])); print("SUMO all top-level kif",kif(sorted(glob.glob(r+"*.kif"))))
import html
s=open("wd-props/stats.html",encoding='utf-8').read(); print("Wikidata P-ids",len(set(re.findall(r'title="Property:(P\d+)"',s))))
t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s))); i=t.find('Property:'); print(t[i-600:i+300])
