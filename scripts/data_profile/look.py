import json,sys,collections
for f in sys.argv[1:]:
    R=[]
    for l in open(f):
        try: R.append(json.loads(l))
        except: pass
    ds=[r['date'][:10] for r in R]; sup=[(p.get('identifier') or {},p) for r in R for p in r.get('parties',[]) if 'supplier' in (p.get('roles') or [])]
    c=collections.Counter((i.get('scheme') or 'NONE') for i,p in sup); c2=collections.Counter(p['id'].rsplit('-',1)[0][:8] for i,p in sup)
    print(f,len(R),min(ds),max(ds),'suppliers',len(sup),c.most_common(8),c2.most_common(8))
    for i,p in sup[:3]: print(json.dumps(p)[:700])
