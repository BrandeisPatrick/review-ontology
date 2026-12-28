import os,re,collections,sys
K=['Customer','Supplier','Contract','Invoice','Order','PurchaseOrder','Payment','Price','PriceSpecification','Product','Employee','Obligation','Complaint','Agreement']
hit=collections.defaultdict(set); vocs=set()
for d,_,fs in os.walk(sys.argv[1]):
    for f in fs:
        if not f.endswith(('.ttl','.owl','.rdf','.nt','.n3','.xml')): continue
        v='/'.join(os.path.relpath(d,sys.argv[1]).split('/')[:2]); vocs.add(v)
        s=open(os.path.join(d,f),encoding='utf-8',errors='replace').read()
        for k in K:
            if re.search(r'(?:owl:|rdfs:)Class\s+rdf:(?:about|ID)="[^"]*(?:[#/&;]|)'+k+'"',s) or re.search(r'(?:[:#/]|<)'+k+r'>?\s+(?:a|rdf:type)\s+(?:owl:Class|rdfs:Class)',s): hit[v].add(k)
print(len(vocs),'vocabulary folders')
for v,k in sorted(hit.items(),key=lambda x:-len(x[1])): print(len(k),v,sorted(k))
