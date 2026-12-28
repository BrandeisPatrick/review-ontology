import sys,os,glob,csv,re,warnings,logging
warnings.filterwarnings("ignore"); logging.disable(logging.CRITICAL)
from rdflib import Graph,URIRef,BNode,Literal
from rdflib.namespace import RDF,RDFS,OWL,SKOS
D=sys.argv[1]; out=sys.argv[2]
def u(s): return URIRef(s)
DEFS=[RDFS.comment,SKOS.definition,u("http://purl.obolibrary.org/obo/IAO_0000115"),u("http://purl.org/dc/elements/1.1/description"),u("http://purl.org/dc/terms/description"),
 u("https://spec.industrialontologies.org/ontology/annotation/naturalLanguageDefinition"),u("https://spec.industrialontologies.org/ontology/core/meta/AnnotationVocabulary/naturalLanguageDefinition"),SKOS.scopeNote,u("http://www.w3.org/ns/prov#definition")]
def G(p): return sorted(sum([glob.glob(os.path.join(D,x),recursive=True) for x in p],[]))
def fibo(*m): return [f for x in m for f in G([f"fibo/{x}/**/*.rdf"]) if not re.search(r'/(All|Metadata|About)[^/]*$',f)]
S={
"FIBO production quickstart (whole, incl. reference data)":G(["fiboprod/fibo-prod.ttl"]),
"FIBO git all modules (dev+release)":fibo("BE","BP","CAE","DER","FBC","FND","IND","LOAN","MD","SEC","ACTUS"),
"FIBO BE (business entities)":fibo("BE"),
"FIBO FND (foundations)":fibo("FND"),
"FIBO FND/Agreements only":fibo("FND/Agreements"),
"FIBO FBC/ProductsAndServices only":fibo("FBC/ProductsAndServices"),
"FIBO BE+FND+FBC-ProductsAndServices (normal business part)":fibo("BE","FND","FBC/ProductsAndServices"),
"gist 14.1.0 core":G(["gist1410/ontologies/gistCore.ttl"]),
"GoodRelations 1.0":G(["goodrel/v1.owl"]),
"GS1 Web Vocabulary 1.19":G(["gs1ref/voc.ttl"]),
"Valueflows 1.1.1 (REA)":G(["vf/mkdocs/docs/assets/all_vf.TTL"]),
"IOF Core":G(["iof/core/Core.rdf"]),
"IOF SupplyChain":G(["iof/supplychain/SupplyChain.rdf"]),
"IOF Core+SupplyChain+Maintenance+Certification+BFO+Commons":G(["iof/core/Core.rdf","iof/supplychain/SupplyChain.rdf","iof/maintenance/Maintenance.rdf","iof/certification/Certification.rdf","iof/cache/bfo/2020/bfo.rdf","iof/cache/CMNS/*.rdf"]),
"IOF all modules (excl. cache)":G(["iof/core/Core.rdf","iof/supplychain/*.rdf","iof/maintenance/*.rdf","iof/certification/*.rdf","iof/biopharma/*.rdf","iof/productionplanning/*.rdf","iof/productservicesystem/*.rdf"]),
"ISA-95 / DIN EN 62264-2 ODP (HSU Hamburg)":G(["isoodp/DIN EN 62264-2/DINEN62264.owl"]),
"SAREF core 4.1.1":G(["sarefcore/saref.ttl"]),
"SAREF4INMA 2.1.1 (industry)":G(["saref4inma/s.ttl"]),
"ePO 5.2.0 core":G(["epo/implementation/ePO_core/owl_ontology/ePO_core.ttl"]),
"ePO 5.2.0 all modules":[f for f in G(["epo/implementation/*/owl_ontology/*.ttl"]) if 'restrictions' not in f],
"ePO 5.2.0 all modules + restrictions":G(["epo/implementation/*/owl_ontology/*.ttl"]),
"EU Core Business Vocabulary 2.3.0":G(["cbv/releases/2.3.0/voc/*.ttl"]),
"EU Core Person Vocabulary 2.1.2":G(["cpv/releases/2.1.2/voc/*.ttl"]),
"EU Core Location Vocabulary 2.1.1":G(["clv/releases/2.1.1/voc/*.ttl"]),
"EU Core Public Organisation Vocabulary 2.1.2":G(["cpov2/releases/2.1.2/voc/*.ttl"]),
"DPROD (develop 20260601)":G(["dprod/ontology/dprod/dprod-ontology.ttl"]),
"DPROD contracts":G(["dprod/dprod-contracts/dprod-contracts.ttl"]),
"ODRL 2.2":G(["odrl/odrl22.ttl"]),
"W3C ORG 0.8":G(["org/org.ttl"]),
"W3C RegOrg":G(["rov/regorg.ttl"]),
"PROV-O":G(["prov/prov-o.ttl"]),
"vCard":G(["vcard/vcard.ttl"]),
"LKIF core (all modules)":G(["lkifgit/*.owl"]),
"Schema.org 30.1 (current, whole)":G(["schemaorg/data/releases/30.1/schemaorg-current-https.ttl"]),
"HL7 FHIR R5 RDF":G(["fhir/fhir.ttl"]),
"UN/CEFACT Buy-Ship-Pay web vocabulary D23B (incl. code lists)":G(["uncefact/v.jsonld"]),
"OMG Commons 1.3":G(["commons13/*.ttl"]),
"GS1 EPCIS 2.0 + CBV":G(["y_gs1_EPCIS/Ontology/EPCIS.ttl","y_gs1_EPCIS/Ontology/CBV.ttl"]),
"Common Core Ontologies (modules)":G(["x_CommonCoreOntology_CommonCoreOntologies/src/cco-modules/*.ttl"]),
"Product Types Ontology (dump)":G(["pto2/dump.rdf"]),
}
SK=len(sys.argv)>3 and sys.argv[3].split('|')
rows=[]
for n,fs in S.items():
    if SK and not any(k in n for k in SK): continue
    if not fs: print("NOFILE",n); continue
    g=Graph(); bad=0; size=0
    for f in fs:
        size+=os.path.getsize(f)
        fmt={'ttl':'turtle','TTL':'turtle','rdf':'xml','owl':'xml','jsonld':'json-ld'}[f.rsplit('.',1)[1]]
        ok=False
        for ff in [fmt,'turtle','xml']:
            try: g.parse(f,format=ff); ok=True; break
            except Exception as e: err=str(e)[:100]
        if not ok: bad+=1; print("BAD",f,err)
    def iri(*t): return {s for x in t for s in g.subjects(RDF.type,x) if isinstance(s,URIRef) and not str(s).startswith(('http://www.w3.org/2002/07/owl','http://www.w3.org/1999/02','http://www.w3.org/2000/01','http://www.w3.org/2001/XMLSchema'))}
    c=iri(OWL.Class,RDFS.Class); op=iri(OWL.ObjectProperty); dp=iri(OWL.DatatypeProperty); ap=iri(OWL.AnnotationProperty)-op-dp
    rp=iri(RDF.Property)-op-dp-ap; con=iri(SKOS.Concept); ni=iri(OWL.NamedIndividual)-c-op-dp-ap
    if 'Schema.org' in n:
        c={x for x in c}
    terms=c|op|dp|rp
    d=sum(1 for t in terms if any((t,p,None) in g for p in DEFS))
    ttl=g.serialize(format='turtle')
    chars=sum(len(open(f,encoding='utf-8',errors='replace').read()) for f in fs)
    # compact card: name: first definition
    card=0; names=0
    def loc(t): return re.split(r'[#/]',str(t).rstrip('/#'))[-1]
    for t in terms:
        l=loc(t); names+=len(l)+1
        best=''
        for p in DEFS:
            v=[o for o in g.objects(t,p) if isinstance(o,Literal) and (o.language is None or o.language.lower().startswith('en'))]
            if v: best=str(v[0]); break
        dom=','.join(loc(o) for o in g.objects(t,RDFS.domain) if isinstance(o,URIRef)); ran=','.join(loc(o) for o in g.objects(t,RDFS.range) if isinstance(o,URIRef)); sup=','.join(loc(o) for o in g.objects(t,RDFS.subClassOf) if isinstance(o,URIRef))
        card+=len(l)+len(best)+len(dom)+len(ran)+len(sup)+6
    r=dict(ontology=n,files=len(fs),unparsed_files=bad,bytes=size,classes=len(c),object_properties=len(op),datatype_properties=len(dp),other_rdf_properties=len(rp),annotation_properties=len(ap),named_individuals=len(ni),skos_concepts=len(con),triples=len(g),terms=len(terms),terms_with_definition=d,pct_defined=round(100*d/max(1,len(terms)),1),tokens_file_chars_div4=chars//4,tokens_turtle_chars_div4=len(ttl)//4,tokens_card_chars_div4=card//4,tokens_names_only_div4=names//4)
    rows.append(r); print({k:v for k,v in r.items() if k not in('unparsed_files',)},flush=True)
with open(out,'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
