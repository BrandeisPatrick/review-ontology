import sys,re
from rdflib import Graph,RDF,RDFS,OWL,URIRef
for name,fs in (('PROTON',sys.argv[1].split('|')),('FRAPO',sys.argv[2].split('|'))):
    g=Graph()
    for f in fs:
        for fmt in ('xml','turtle','nt'):
            try: g.parse(f,format=fmt); break
            except Exception as e: pass
    ns='ontotext.com/proton' if name=='PROTON' else 'frapo'
    c=lambda t:{s for s in g.subjects(RDF.type,t) if isinstance(s,URIRef) and ns in str(s)}
    print(name,len(g),'classes',len(c(OWL.Class)),'op',len(c(OWL.ObjectProperty)),'dp',len(c(OWL.DatatypeProperty)))
    for p in ('license','rights','versionInfo','modified','date','publisher'):
        for s,q,o in g:
            if str(q).lower().endswith(p) and not str(s).startswith('_'): print('  ',p,str(o)[:160]); 
    print('  ',sorted({re.split('[#/]',str(x))[-1] for x in c(OWL.Class) if re.search('person|organi|company|customer|supplier|contract|order|invoice|payment|price|product|address|employ|agreement|document|event|location$|offer',str(x).split('/')[-1],re.I)}))
