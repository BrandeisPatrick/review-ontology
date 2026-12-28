from rdflib import Graph,URIRef,Namespace
SK=Namespace("http://www.w3.org/2004/02/skos/core#")
g=Graph().parse("git/gist/repo/ontologies/gistCore.ttl"); N="https://w3id.org/semanticarts/ns/ontology/gist/"
for w in "Agreement Contract ContractTerm Commitment ContingentObligation Offer Transaction ProductSpecification ProductCategory CatalogItem PhysicalIdentifiableItem Address PhysicalAddress Assignment TemporalRelation Determination ReferenceValue Magnitude isRecordedAt isBasedOn providesOrderFor FormattedContent ID exponentOfUSDollar isIdentifiedBy".split(): print("gist",w,'|',str(g.value(URIRef(N+w),SK.definition))[:230])
g=Graph().parse("git/cco/repo/src/cco-iris/CommonCoreOntologiesMerged.ttl"); N="https://www.commoncoreontologies.org/"
for w in "ont00000684 ont00000443 ont00000485 ont00000506 ont00001226 ont00000175 ont00000608 ont00001073 ont00002039 ont00001334 ont00000010".split(): print("cco",w,g.value(URIRef(N+w),URIRef("http://www.w3.org/2000/01/rdf-schema#label")),'|',str(g.value(URIRef(N+w),SK.definition))[:260])
import re
R=URIRef("http://www.w3.org/2000/01/rdf-schema#label")
print(sorted({str(o)+' '+str(s).split('/')[-1] for s,o in g.subject_objects(R) if re.search(r'directive|postal|zip|mailing|artifact$|regulat|require|permission|prohibit|obligat|source|reliab|derived|timestamp|interval contains',str(o),re.I)})[:60])
