from rdflib import Graph,RDF,RDFS,OWL,URIRef
import glob,re
def L(n,f,ns,fmt):
    g=Graph().parse(f,format=fmt); d={}
    for t,k in ((OWL.Class,'C'),(RDFS.Class,'C'),(OWL.ObjectProperty,'P'),(OWL.DatatypeProperty,'P'),(RDF.Property,'P')):
        for s in g.subjects(RDF.type,t):
            if isinstance(s,URIRef) and ns in str(s): d.setdefault(k,set()).add(re.split('[#/]',str(s))[-1])
    print('##',n,{k:sorted(v) for k,v in d.items()})
L('ORG','org/org.ttl','ns/org#','turtle');L('FOAF','foaf/foaf.rdf','foaf/0.1/','xml');L('vCard','vcard/vcard.ttl','vcard/ns#','turtle');L('PROV','provo/prov-o.ttl','ns/prov#','turtle')
L('DCT','dcterms/dcterms.ttl','dc/terms/','turtle');L('ODRL','odrl/odrl.ttl','ns/odrl/2/','turtle');L('CIDOC','cidoc/cidoc.rdfs','cidoc-crm','xml');L('DCAT','dcat/dcat3.ttl','ns/dcat#','turtle');L('SKOS','skos/skos.rdf','skos/core#','xml')
t=open('dolce-iso/Dolce.owl').read(); print('## DOLCE',sorted(set(re.findall(r'Declaration\(Class\(:?([^)]+)\)',t))))
g=Graph().parse('schemaorg/schemaorg-current-https.ttl'); 
for f,n in (('cbv/repo/releases/2.3.0/shacl/core-business-ap-SHACL.ttl','CBV'),('cpv/repo/releases/2.1.2/shacl/core-person-ap-SHACL.ttl','CPV'),('clv/repo/releases/2.1.1/shacl/*.ttl','CLV')):
    f=glob.glob('git/'+f)[0]; g=Graph().parse(f,format='turtle'); SH='http://www.w3.org/ns/shacl#'
    print('##',n,'profile classes',sorted({str(o) for o in g.objects(None,URIRef(SH+'targetClass'))}),'paths',sorted({str(o) for o in g.objects(None,URIRef(SH+'path')) if isinstance(o,URIRef)}))
import collections
for d in ('unit','quantitykinds'):
    c=collections.Counter(); b=0; import os
    for f in glob.glob('git/qudt/repo/src/main/rdf/vocab/'+d+'/*.ttl'):
        b+=os.path.getsize(f); s=open(f,encoding='utf-8').read(); c.update(re.findall(r'^(unit:\S+|quantitykind:\S+|cur:\S+)\s*$',s,flags=re.M) and ['x']*len(re.findall(r'^(?:unit|quantitykind|cur):\S+\s*$',s,flags=re.M)))
    print('QUDT',d,c,b,[os.path.basename(x) for x in glob.glob('git/qudt/repo/src/main/rdf/vocab/'+d+'/*')])
