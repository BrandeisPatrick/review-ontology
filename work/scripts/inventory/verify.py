from rdflib import Graph,URIRef,RDF,RDFS,Namespace
import re
def names(f,fmt='turtle'):
    g=Graph().parse(f,format=fmt); s=set()
    for a in g.subjects(RDF.type,None):
        if isinstance(a,URIRef): s.add(re.split('[#/]',str(a))[-1])
    for a,l in g.subject_objects(RDFS.label): s.add(str(l))
    return s
chk={
'schema.org':(names('schemaorg/schemaorg-current-https.ttl'),"customer seller provider Person Organization PostalAddress WarrantyPromise paymentDueDate Product Order OrderItem Invoice PayAction PaymentMethod price PriceSpecification validFrom validThrough priceValidUntil employee EmployeeRole Place Event Review DigitalDocument isBasedOn sdPublisher sameAs identifier Permit Offer".split()),
'gist':(names('git/gist/repo/ontologies/gistCore.ttl'),"Person Organization Address PhysicalAddress ElectronicAddress Contract Agreement ContractTerm Commitment ContingentObligation ProductSpecification CatalogItem Offer Transaction Magnitude UnitOfMeasure Assignment TemporalRelation GeoLocation hasPhysicalLocation Event FormattedContent Content isBasedOn isRecordedAt isIdentifiedBy ID hasParty startDateTime endDateTime ReferenceValue".split()),
'cco':(names('git/cco/repo/src/cco-iris/CommonCoreOntologiesMerged.ttl'),["Person","Organization","Commercial Organization","Contractor Role","Email Address","Act of Contract Formation","Process Requirement","Process Regulation","Action Permission","Process Prohibition","Material Artifact","Act of Purchasing","Act of Repayment","Financial Value","Act of Employment","Organization Member Role","Facility","Geospatial Region","Planned Act","Act","Document Content Entity","Material Copy of a Document","designates","Measurement Unit of Currency","Descriptive Information Content Entity","is about"]),
'dbpedia':(names('git/dbpedia/repo/ontology/ontology.ttl'),"Person Organisation Company address product price employer numberOfEmployees Place Event Document contractAward contractor".split()),
'odrl':(names('odrl/odrl.ttl'),"Agreement Duty Permission Prohibition Party compensate obligation".split()),
}
for k,(s,l) in chk.items(): print(k,'MISSING:',[x for x in l if x not in s],'of',len(l))
import glob
t=''.join(open(f,encoding='utf-8',errors='replace').read() for f in ('git/sumo/repo/Merge.kif','git/sumo/repo/Mid-level-ontology.kif'))
for w in "Human Organization customer manufacturer PostalPlace workAddress Contract confersObligation holdsObligation Product PurchaseOrder orderFor Invoice Payment price holdsDuring employs located GeographicArea Process containsInformation Selling Text TextDocument authors Employee Complaining equal synonymousExternalConcept".split(): 
    if not re.search(r'^\((?:instance|subclass|documentation) '+w+r'\s',t,re.M): print('SUMO missing',w)
