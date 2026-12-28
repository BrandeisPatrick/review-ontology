"""For linked company numbers, get the LEI record and the ultimate parent from the GLEIF API (CC0).
Usage: python -I pull_gleif_parents.py <numbers.json> <out.json>"""
import sys,json,time,urllib.request,urllib.parse
nos=json.load(open(sys.argv[1])); out=sys.argv[2]; L={}; P={}
def get(u):
    for k in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-helper/1.0','Accept':'application/vnd.api+json'}),timeout=30))
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(15)
            elif e.code==404: return None
            else: time.sleep(2)
        except Exception: time.sleep(2)
B='https://api.gleif.org/api/v1/lei-records'; t0=time.time()
for i in range(0,len(nos),40):
    d=get(B+'?'+urllib.parse.urlencode({'filter[entity.registeredAs]':','.join(nos[i:i+40]),'filter[entity.legalAddress.country]':'GB','page[size]':100}))
    for x in (d or {}).get('data',[]):
        e=x['attributes']['entity']; L[x['id']]={'no':e.get('registeredAs'),'name':e['legalName']['name'],'up':'lei-record' in str((x.get('relationships') or {}).get('ultimate-parent',{}).get('links',{}))}
print('LEI records',len(L),'say they have a parent',sum(v['up'] for v in L.values()),round(time.time()-t0)); json.dump({'lei':L,'parent':P},open(out,'w'))
for k,v in L.items():
    if v['up'] and time.time()-t0<200:
        d=get(f'{B}/{k}/ultimate-parent')
        if d: P[k]={'lei':d['data']['id'],'name':d['data']['attributes']['entity']['legalName']['name']}
        time.sleep(0.3)
print('parents',len(P),round(time.time()-t0)); json.dump({'lei':L,'parent':P},open(out,'w'))
