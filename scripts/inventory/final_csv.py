import csv
base=list(csv.DictReader(open('../counts-raw.csv'))); comp={(r[0]):r for r in csv.reader(open('../compact.csv'))}
F=['name','version','classes','object_props','datatype_props','annotation_props','other_rdf_props','individuals','deprecated_terms','triples','logical_statements','owl_restrictions','terms_total','terms_with_definition','pct_defined','file_bytes','approx_tokens_raw_file','approx_tokens_names_only','approx_tokens_names_plus_english_definition','source_file','count_method','note']
notes={'schema.org':'By range: 714 props point to things, 582 to values, 241 to both, 1 has no range (split computed from rangeIncludes). 546 enumeration members. No OWL object/datatype split in the file.',
'CCO merged incl. BFO':'Terms have opaque ids (ont00000443); names come from rdfs:label. 350 individuals are mostly units and currencies.',
'DBpedia ontology':'Labels in many languages; most terms have no English description.',
'YAGO 4.6 schema':'SHACL file: 57 rdfs:Class of which 53 matched the counted namespaces, 55 shapes, 156 distinct property paths.',
'QUDT schema':'Schema only. Separate files: 2945 units (3.16 MB) and 1247 quantity kinds (1.28 MB).',
'CIDOC CRM':'309 properties include the inverse of most properties.',
'DCMI Terms':'All 55 properties are plain rdf:Property.','EU Core Business':'Own new terms only; the profile also reuses W3C ORG, legal, locn, foaf, adms, dct, skos (12 non-datatype classes in its SHACL file).',
'SOSA (ns file)':'2017 Recommendation file still served at the namespace; 2023 Edition is a W3C Working Draft of 2026-12-04.',
'gist core':'Core file only; sub-files gistMediaTypes etc. not counted.'}
out=[]
for r in base:
    if r['name']=='DOLCE ISO 21838-3': continue
    c=comp.get(r['name']); src=r['files']
    out.append({**{k:r.get(k,'') for k in F},'approx_tokens_raw_file':r['approx_tokens'],'approx_tokens_names_only':c[3] if c else '','approx_tokens_names_plus_english_definition':c[4] if c else '','source_file':src,'count_method':'rdflib','note':notes.get(r['name'],'')})
def add(**k): out.append({f:k.get(f,'') for f in F})
add(name='DOLCE (ISO/IEC 21838-3 OWL file)',version='ed.1 2023',classes=57,object_props=57,datatype_props=0,annotation_props=0,file_bytes=37374,approx_tokens_raw_file=9343,source_file='Dolce.owl',count_method='text match on OWL functional syntax',note='Class names are codes such as APO, NPED, SAG; 118 rdfs:comment lines; about 382 axiom lines.')
add(name='SUMO Merge.kif only',version='HEAD 2026-12-27',classes=719,other_rdf_props=406,logical_statements=5723,pct_defined=99.6,file_bytes=673671,approx_tokens_raw_file=168417,source_file='Merge.kif',count_method='text match on SUO-KIF',note='other_rdf_props = relations and functions found by pattern, a lower bound; logical_statements = all top-level statements.')
add(name='SUMO Merge + Mid-level',version='HEAD 2026-12-27',classes=2463,other_rdf_props=746,logical_statements=15990,pct_defined=99.8,file_bytes=1872376,approx_tokens_raw_file=468094,source_file='Merge.kif;Mid-level-ontology.kif',count_method='text match on SUO-KIF',note='Same method and limits.')
add(name='SUMO all 84 top-level kif files',version='HEAD 2026-12-27',classes=9694,other_rdf_props=1923,logical_statements=224811,pct_defined=97.6,file_bytes=25059496,approx_tokens_raw_file=6264874,source_file='*.kif',count_method='text match on SUO-KIF',note='Same method and limits.')
add(name='YAGO 4.6 taxonomy',version='4.6 (files 2026-08-03)',classes=206333,triples=3199992,logical_statements=232531,file_bytes=218444322,approx_tokens_raw_file=54611080,source_file='yago-taxonomy.ttl',count_method='line stream',note='classes = distinct subjects of rdfs:subClassOf; triples = non-prefix lines.')
add(name='Wikidata properties',version='list page fetched 2026-12-27',other_rdf_props=14136,terms_total=14136,terms_with_definition=14029,pct_defined=99.2,approx_tokens_names_plus_english_definition=356203,source_file='Wikidata:Database_reports/List_of_properties/all',count_method='HTML table rows',note='Properties only; classes are ordinary items and were not counted. Token figure = id + label + description characters / 4.')
add(name='OpenCyc',version='file says Version 2.0.0, copyright 2001-2012',classes=119941,object_props=18014,annotation_props=2,file_bytes=252122090,approx_tokens_raw_file=63030522,source_file='opencyc-latest.owl.gz (unofficial GitHub mirror)',count_method='text match',note='Discontinued 2017. The mirror file dated 2012-05-10 was corrupt; this one unpacks cleanly.')
add(name='KBpedia reference concepts',version='2.50 (2020)',classes=58026,object_props='',file_bytes=40612765,approx_tokens_raw_file=10153191,source_file='kbpedia_reference_concepts.n3',count_method='text match',note='classes = lines with a owl:Class; 1902 lines with owl Object/DatatypeProperty.')
with open('/home/user/ontology-review/notes/04-general-counts.csv','w',newline='') as f:
    w=csv.DictWriter(f,F); w.writeheader(); w.writerows(out)
print(len(out))
