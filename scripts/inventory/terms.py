import re,sys
from rdflib import Graph,RDF,RDFS,OWL,URIRef,Namespace
SK=Namespace("http://www.w3.org/2004/02/skos/core#")
def load(f):
    g=Graph()
    for fmt in ('turtle','xml'):
        try: g.parse(f,format=fmt); return g
        except Exception: g=Graph()
def lab(g,u):
    for p in (SK.prefLabel,RDFS.label):
        l=[o for o in g.objects(u,p) if getattr(o,'language',None) in (None,'en','en-us')]
        if l: return str(l[0])
    return ''
pat=re.compile(r'custom|client|buyer|supplier|vendor|seller|person|organi[sz]ation|address|contract|agreement|obligation|commitment|term\b|clause|product|good|order|invoice|payment|price|pricing|cost|employ|staff|location|place|site\b|event|complain|document|deriv|attribut|source|same|identi|valid|amount|monetar|money|currency|start|end',re.I)
T=(OWL.Class,RDFS.Class,OWL.ObjectProperty,OWL.DatatypeProperty,RDF.Property)
for name,f,ns in [("gist","git/gist/repo/ontologies/gistCore.ttl","gist/"),("BFO","git/bfo/repo/21838-2/owl/bfo-core.ttl","BFO_"),("gUFO","gufo/gufo.ttl","gufo#"),("DUL","dul/DUL.owl","DUL.owl#")]:
    g=load(f); print("##",name)
    for t in T:
        print(str(t).split('#')[1],', '.join(sorted({(lab(g,s) if name=='BFO' else str(s).split('/')[-1].split('#')[-1]) for s in g.subjects(RDF.type,t) if isinstance(s,URIRef) and ns in str(s)})))
g=load("git/cco/repo/src/cco-iris/CommonCoreOntologiesMerged.ttl"); print("## CCO matches")
print('; '.join(sorted({lab(g,s)+' ['+str(s).split('/')[-1]+']' for t in T for s in g.subjects(RDF.type,t) if isinstance(s,URIRef) and re.search(r'custom|client|buyer|supplier|vendor|seller|^person$|organi[sz]ation|address|contract|agreement|obligation|commitment|commerc|product|order|invoice|bill|payment|purchas|sale|price|financ|employ|event|complain|document|deriv|same|designat|money|currency|\bcost',lab(g,s),re.I)})))
g=load("git/dbpedia/repo/ontology/ontology.ttl"); print("## DBpedia matches")
print('; '.join(sorted({str(s).split('/')[-1] for t in T for s in g.subjects(RDF.type,t) if isinstance(s,URIRef) and re.search(r'custom|client|buyer|supplier|vendor|seller|^person$|^organisation$|address|contract|agreement|obligation|^product|order|invoice|payment|price|cost$|employ|complain|^document|currency|^event$|subsidiary',str(s).split('/')[-1],re.I)})))
g=load("schemaorg/schemaorg-current-https.ttl"); print("## schema.org check")
names={str(s).split('/')[-1] for t in T for s in g.subjects(RDF.type,t)}
for w in "customer buyer seller supplier provider Person Organization PostalAddress Contract Legislation Permit Product Order Invoice PaymentMethod PaymentChargeSpecification PayAction MoneyTransfer price PriceSpecification UnitPriceSpecification priceValidUntil validFrom validThrough Offer EmployeeRole employee worksFor Place location Event ComplaintAction Complaint CriticReview Review DigitalDocument CreativeWork isBasedOn sdPublisher citation sameAs identifier duns leiCode taxID vatID globalLocationNumber Service ServiceChannel paymentDueDate totalPaymentDue acceptedOffer orderNumber WarrantyPromise termsOfService termDuration Claim Role MerchantReturnPolicy eligibleQuantity OrderItem ParcelDelivery obligation Agreement subOrganization parentOrganization vendor".split(): print(w,'Y' if w in names else '-',end='; ')
print()
for w in ("customer","seller","ComplaintAction","sameAs","Contract","Obligation","PayAction","Agreement"): print(w,[str(o)[:180] for o in g.objects(URIRef("https://schema.org/"+w),RDFS.comment)],[str(o).split('/')[-1] for o in g.objects(URIRef("https://schema.org/"+w),URIRef("https://schema.org/isPartOf"))])
print([n for n in sorted(names) if re.search('contract|agreement|complain|obligat|invoice',n,re.I)])
