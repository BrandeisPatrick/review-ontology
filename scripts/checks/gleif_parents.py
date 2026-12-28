# Can GLEIF answer "who owns this supplier"? Same 900 sampled company numbers as helper 06. Reads public records only.
import json,urllib.request,urllib.parse,concurrent.futures as cf,time
nos=sorted(json.load(open('../06-messy-data/ch_lookup.json')).keys())
H={'User-Agent':'research-helper/1.0','Accept':'application/vnd.api+json'}
def get(u):
    for k in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=20))
        except urllib.error.HTTPError as e:
            if e.code==404: return None
            time.sleep(3)
        except Exception: time.sleep(1)
    return 'ERR'
def chunk(c):
    return get('https://api.gleif.org/api/v1/lei-records?page[size]=200&filter[entity.registeredAs]='+urllib.parse.quote(','.join(c)))
cs=[nos[i:i+60] for i in range(0,len(nos),60)]
with cf.ThreadPoolExecutor(4) as ex: rs=list(ex.map(chunk,cs))
recs={}; err=0
for r in rs:
    if r=='ERR' or r is None: err+=1; continue
    for d in r['data']:
        if d['attributes']['entity']['jurisdiction'].startswith('GB'):
            rel=d['relationships']; recs[d['attributes']['entity']['registeredAs']]={k:('lei-record' in rel.get(k,{}).get('links',{})) or ('lei-records' in str(rel.get(k,{}).get('links',{}))) for k in ('direct-parent','ultimate-parent','direct-children')}
            recs[d['attributes']['entity']['registeredAs']]['links']=str(rel.get('ultimate-parent',{}).get('links'))
print('numbers',len(nos),'chunks failed',err,'with LEI',len(recs))
print('ultimate parent named as a record:',sum('lei-record' in v['links'] and 'exception' not in v['links'] for v in recs.values()))
print('ultimate parent only as a reporting exception:',sum('exception' in v['links'] for v in recs.values()))
print(list(recs.items())[:3])
