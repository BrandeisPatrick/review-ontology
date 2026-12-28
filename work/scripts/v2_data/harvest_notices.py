"""Collects public award notices page by page from one of the two UK notice sites.
Usage: python harvest_notices.py <label> <start address> <out.jsonl> <most pages> <most seconds>. The files keep public contact names: do not publish them."""
import json,sys,urllib.request,time
src,base,out,maxp,budget=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),float(sys.argv[5])
url=base;t0=time.time();n=0
f=open(out,'w')
for p in range(maxp):
    if time.time()-t0>budget: break
    try:
        r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'research-helper/1.0'}),timeout=40)
        d=json.load(r)
    except Exception as e:
        print(src,'err',p,e); time.sleep(12); continue
    for x in d.get('releases',[]): f.write(json.dumps(x)+'\n'); n+=1
    if p==0: print(src,'licence',d.get('license'),'publisher',d.get('publisher'))
    url=(d.get('links') or {}).get('next')
    if not url: print('no next',p);break
print(src,'pages',p+1,'releases',n,'sec',round(time.time()-t0),'last',url)
