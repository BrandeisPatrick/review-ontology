import sys,re,logging; logging.disable(50)
from collections import Counter
from rdflib import Graph,URIRef,Namespace,Literal
from rdflib.namespace import RDF,RDFS,OWL,SKOS
D=sys.argv[1]
g=Graph(); g.parse(D+'/schemaorg/data/releases/30.1/schemaorg-current-https.ttl',format='turtle'); S=Namespace('https://schema.org/')
N="Thing Person Organization LocalBusiness Corporation PostalAddress ContactPoint Place Country Product ProductModel ProductGroup IndividualProduct SomeProducts Service Offer AggregateOffer Demand OfferCatalog PriceSpecification UnitPriceSpecification CompoundPriceSpecification PaymentChargeSpecification DeliveryChargeSpecification MonetaryAmount Order OrderItem Invoice OrderStatus PaymentMethod PaymentStatusType ParcelDelivery Role OrganizationRole EmployeeRole Occupation Event Action TradeAction BuyAction SellAction OrderAction PayAction Review Rating Complaint ComplainAction DigitalDocument CreativeWork PropertyValue QuantitativeValue Brand Audience BusinessEntityType MerchantReturnPolicy WarrantyPromise Claim Legislation Contract Agreement".split()
cl=[S[n] for n in N if (S[n],RDF.type,RDFS.Class) in g]; print('missing',[n for n in N if (S[n],RDF.type,RDFS.Class) not in g])
biz=[c for c in cl if c not in (S.CreativeWork,S.Legislation,S.Thing)]
P={p for c in biz for p in g.subjects(S.domainIncludes,c)}|set(g.subjects(S.domainIncludes,S.Thing))
card=sum(len(str(t).split('/')[-1])+len(str(next(g.objects(t,RDFS.comment),'')))+6+sum(len(str(o).split('/')[-1])+1 for p in(S.domainIncludes,S.rangeIncludes) for o in g.objects(t,p)) for t in set(cl)|P)
print('schema business slice: classes',len(cl),'props',len(P),'card tokens',card//4)
for w in('complain','sameAs','isBasedOn','validFrom','validThrough','customer','provider','seller','supplier','worksFor','employee','contract','identifier','subjectOf','sdPublisher','citation','referencesOrder','paymentDueDate','termsOfService','duns','leiCode','taxID','vatID'):
    print(w,(S[w],RDF.type,RDF.Property) in g,[str(o).split('/')[-1] for o in g.objects(S[w],S.domainIncludes)][:8])
print([str(s).split('/')[-1] for s in g.subjects(RDF.type,RDFS.Class) if re.search('contract|agreement|obligation|complain|incident|supplier|customer|employee|provenance',str(s).split('/')[-1],re.I)])
g=Graph(); g.parse(D+'/fiboprod/fibo-prod.ttl',format='turtle')
def ns(s):
    s=str(s); m=re.search(r'(spec\.edmcouncil\.org/fibo/ontology/[A-Z]+|www\.omg\.org/spec/[A-Za-z]+)',s); return m.group(1) if m else s.rsplit('/',1)[0][:50]
for t in(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty,OWL.NamedIndividual): print(t.split('#')[1],Counter(ns(s) for s in g.subjects(RDF.type,t) if isinstance(s,URIRef)).most_common(14))
want='Customer Supplier Contract Agreement Person LegalEntity BusinessEntity Organization Employee Employment Address PhysicalAddress Price Product Payment PaymentObligation ContractualCommitment Commitment ContractualElement Duty Location Document Occurrence Claim Good PurchaseOrder Invoice Order Complaint'.split()
for w in want: print(w,[str(s) for s in set(g.subjects(RDF.type,OWL.Class)) if isinstance(s,URIRef) and str(s).rstrip('/').split('/')[-1]==w])
