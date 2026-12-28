"""Count terms in ontology files. usage: count.py manifest.tsv out.csv
manifest: name <tab> version <tab> namespace-prefixes(| separated, or *) <tab> file[|file...]
Only terms whose URI starts with the namespace are counted as own terms; * = all URIs."""
import sys, csv, os, time, traceback
from rdflib import Graph, RDF, RDFS, OWL, URIRef, Namespace
SKOS=Namespace("http://www.w3.org/2004/02/skos/core#"); DCT=Namespace("http://purl.org/dc/terms/")
S1="https://schema.org/"; S2="http://schema.org/"
DEFP=[SKOS.definition,RDFS.comment,DCT.description,URIRef("http://purl.org/dc/elements/1.1/description"),
 URIRef("http://purl.obolibrary.org/obo/IAO_0000115"),URIRef("http://purl.obolibrary.org/obo/IAO_0000600"),SKOS.scopeNote,
 URIRef(S1+"description"),URIRef("http://www.w3.org/ns/prov#definition"),URIRef("http://purl.org/vocab/vann/usageNote"),
 URIRef("http://qudt.org/schema/qudt/plainTextDescription"),URIRef("http://qudt.org/schema/qudt/informativeReference")]
STRICT=DEFP[:-2]
def load(files):
    g=Graph()
    for f in files:
        fmt={'ttl':'turtle','rdf':'xml','owl':'xml','rdfs':'xml','nt':'nt'}[f.rsplit('.',1)[1]]
        try: g.parse(f,format=fmt)
        except Exception:
            alt='turtle' if fmt=='xml' else 'xml'; g.parse(f,format=alt)
    return g
def main(man,out):
    rows=[]
    for line in open(man):
        if not line.strip() or line.startswith('#'): continue
        name,ver,ns,files=line.rstrip('\n').split('\t'); files=files.split('|'); t=time.time()
        try: g=load(files)
        except Exception as e:
            print(name,'FAILED',repr(e)[:200],file=sys.stderr); rows.append(dict(name=name,version=ver,note='parse failed: '+repr(e)[:120])); continue
        nss=ns.split('|'); own=lambda u: isinstance(u,URIRef) and (ns=='*' or any(str(u).startswith(n) for n in nss))
        inst=lambda *ts:{s for t in ts for s in g.subjects(RDF.type,t) if own(s)}
        cl=inst(OWL.Class,RDFS.Class); op=inst(OWL.ObjectProperty); dp=inst(OWL.DatatypeProperty); ap=inst(OWL.AnnotationProperty)
        rp=inst(RDF.Property)-op-dp-ap
        known={OWL.Class,RDFS.Class,OWL.ObjectProperty,OWL.DatatypeProperty,OWL.AnnotationProperty,RDF.Property,OWL.Ontology,RDFS.Datatype}
        other={s for s,o in g.subject_objects(RDF.type) if own(s) and o not in known and not str(o).startswith(str(OWL))}-cl-op-dp-ap-rp
        ind={s for s in g.subjects(RDF.type,OWL.NamedIndividual) if own(s)}|other; ind-=cl|op|dp|ap|rp
        # schema.org style: object vs datatype by rangeIncludes
        terms=cl|op|dp|ap|rp
        defd={t for t in terms if any((t,p,None) in g for p in STRICT)}
        dep={t for t in terms if (t,OWL.deprecated,None) in g}
        ax=sum(1 for _ in g.triples((None,RDFS.subClassOf,None)))+sum(1 for _ in g.triples((None,RDFS.subPropertyOf,None)))+sum(1 for _ in g.triples((None,RDFS.domain,None)))+sum(1 for _ in g.triples((None,RDFS.range,None)))+sum(1 for _ in g.triples((None,OWL.disjointWith,None)))+sum(1 for _ in g.triples((None,OWL.equivalentClass,None)))+sum(1 for _ in g.triples((None,OWL.inverseOf,None)))
        restr=sum(1 for _ in g.triples((None,RDF.type,OWL.Restriction)))
        size=sum(os.path.getsize(f) for f in files); chars=sum(len(open(f,encoding='utf-8',errors='replace').read()) for f in files)
        rows.append(dict(name=name,version=ver,classes=len(cl),object_props=len(op),datatype_props=len(dp),annotation_props=len(ap),other_rdf_props=len(rp),individuals=len(ind),deprecated_terms=len(dep),triples=len(g),logical_statements=ax,owl_restrictions=restr,terms_total=len(terms),terms_with_definition=len(defd),pct_defined=round(100*len(defd)/len(terms),1) if terms else '',file_bytes=size,chars=chars,approx_tokens=chars//4,files=';'.join(os.path.basename(f) for f in files)[:300],note=''))
        r=rows[-1]; print(name,ver,{k:r[k] for k in ('classes','object_props','datatype_props','annotation_props','other_rdf_props','individuals','deprecated_terms','triples','pct_defined','file_bytes','approx_tokens')},round(time.time()-t,1),'s',flush=True)
    keys=['name','version','classes','object_props','datatype_props','annotation_props','other_rdf_props','individuals','deprecated_terms','triples','logical_statements','owl_restrictions','terms_total','terms_with_definition','pct_defined','file_bytes','chars','approx_tokens','files','note']
    with open(out,'w',newline='') as f:
        w=csv.DictWriter(f,keys); w.writeheader(); w.writerows(rows)
main(sys.argv[1],sys.argv[2])
