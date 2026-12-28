# own-namespace counts: only IRIs minted by the ontology itself
import sys,re,glob,os,csv,logging,warnings; logging.disable(50); warnings.filterwarnings('ignore')
from rdflib import Graph,URIRef
from rdflib.namespace import RDF,RDFS,OWL,SKOS
D=sys.argv[1]
S={'FIBO production':(['fiboprod/fibo-prod.ttl'],'edmcouncil.org/fibo'),'gist 14.1.0':(['gist1410/ontologies/gistCore.ttl'],'semanticarts'),'GoodRelations':(['goodrel/v1.owl'],'purl.org/goodrelations'),
'Schema.org 30.1':(['schemaorg/data/releases/30.1/schemaorg-current-https.ttl'],'https://schema.org/'),'GS1 WebVoc 1.19':(['gs1ref/voc.ttl'],'gs1.org/voc'),'Valueflows 1.1.1':(['vf/mkdocs/docs/assets/all_vf.TTL'],'valueflows'),
'IOF Core+SupplyChain':(['iof/core/Core.rdf','iof/supplychain/SupplyChain.rdf'],'industrialontologies'),'ePO 5.2.0 all modules':([os.path.relpath(f,D) for f in glob.glob(D+'/epo/implementation/*/owl_ontology/*.ttl') if 'restrictions' not in f],'data.europa.eu/a4g'),
'CCO (Common Core Ontologies)':([os.path.relpath(f,D) for f in glob.glob(D+'/x_CommonCoreOntology_CommonCoreOntologies/src/cco-modules/*.ttl')],'commoncoreontologies')}
w=csv.writer(open(sys.argv[2],'w',newline='')); w.writerow(['ontology','own_namespace_contains','own_classes','own_object_properties','own_datatype_properties','own_rdf_properties','own_annotation_properties','own_pct_with_definition'])
DEF=[RDFS.comment,SKOS.definition,URIRef("https://spec.industrialontologies.org/ontology/annotation/naturalLanguageDefinition"),URIRef("http://purl.org/dc/terms/description"),SKOS.scopeNote]
for n,(fs,k) in S.items():
    if not fs: print('nofile',n); continue
    g=Graph()
    for f in fs: g.parse(os.path.join(D,f),format='xml' if f.endswith(('rdf','owl')) else 'turtle')
    q=lambda *t:{s for x in t for s in g.subjects(RDF.type,x) if isinstance(s,URIRef) and k in str(s)}
    c,o,d,r,a=q(OWL.Class,RDFS.Class),q(OWL.ObjectProperty),q(OWL.DatatypeProperty),q(RDF.Property),q(OWL.AnnotationProperty)
    r-=o|d|a; al=c|o|d|r
    row=[n,k,len(c),len(o),len(d),len(r),len(a),round(100*sum(any((t,p,None) in g for p in DEF) for t in al)/max(1,len(al)),1)]; print(row); w.writerow(row)
