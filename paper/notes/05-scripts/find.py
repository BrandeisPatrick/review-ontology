# search class/property local names + labels for plain business words
import sys,re,warnings,logging
warnings.filterwarnings("ignore"); logging.disable(logging.CRITICAL)
from rdflib import Graph,URIRef
from rdflib.namespace import RDF,RDFS,OWL,SKOS
fs=sys.argv[2:]; g=Graph()
for f in fs: g.parse(f,format={'ttl':'turtle','TTL':'turtle','rdf':'xml','owl':'xml'}[f.rsplit('.',1)[1]])
W=dict(customer='customer|client|buyer',supplier='supplier|vendor|seller|provider',person='^(natural)?person$|^human',org='^organi[sz]ation|legalentity|businessentity|legalperson|company',address='address',contract='contract|agreement',term='commitment|obligation|clause|duty|condition|termsandcond|term$',product='product$|^good|^item$|productmodel|productorservice|resourcespec|^offer|tradeitem',order='order$|purchaseorder',invoice='invoice|^claim$|bill$',payment='payment|settle',price='price|monetaryamount|unitprice',pricetime='valid(from|through|until)|effectivedate|pricespec|dateperiod|haseffective|startdate|enddate|hasbeginning',employee='employ|staff|worker',location='^(physical)?location|^place|site$|geolocation|facility',event='complain|incident|^event$|occurrence$|claim',document='document$|record$|contentexpression',prov='source|provenance|wasderived|recordedin|derivedfrom',same='sameas|identifier$|^id$|isidentifiedby|alias|identit')
terms=set()
for t in (OWL.Class,RDFS.Class,OWL.ObjectProperty,OWL.DatatypeProperty,RDF.Property):
    for s in g.subjects(RDF.type,t):
        if isinstance(s,URIRef): terms.add((s,'C' if t in(OWL.Class,RDFS.Class) else 'p'))
for k,p in W.items():
    h=sorted({x[1]+':'+re.split(r'[#/]',str(x[0]).rstrip('/'))[-1] for x in terms if re.search(p,re.split(r'[#/]',str(x[0]).rstrip('/'))[-1],re.I)},key=lambda x:(len(x)))
    print(f"{k} ({len(h)}):",', '.join(h[:int(sys.argv[1])]))
