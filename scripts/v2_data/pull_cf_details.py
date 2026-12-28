"""Download the full public record of each Trafford / STAR notice found by the Contracts Finder keyword search.
Names and e-mail addresses of officers are dropped before saving.
Usage: python3 -u -I pull_cf_details.py <search.json> <out.jsonl>. Open Government Licence v3.0."""
import json,sys,time,urllib.request,urllib.error
src,out=sys.argv[1:3]
items=[x['item'] for x in json.load(open(src))['noticeList']]
buyer=lambda x:(x['organisationName'] or '').lower()
want=[x for x in items if 'trafford council' in buyer(x) or 'star procurement' in buyer(x)]
want.sort(key=lambda x:x['publishedDate'] or '',reverse=True)
DROP={'changedByUser','createdByUser','lastUpdatedByUser','contactDetails','contact','createdByUserId','publishedVersion','lockedByUser','lastUpdatedBy','unpublishedByUser','createdBy'}
def clean(o):
    if isinstance(o,dict): return {k:clean(v) for k,v in o.items() if k not in DROP and not (isinstance(v,str) and '@' in v and ' ' not in v.strip())}
    if isinstance(o,list): return [clean(v) for v in o]
    return o
ok=bad=0;wait=0.25
with open(out,'w') as f:
    for x in want:
        u='https://www.contractsfinder.service.gov.uk/api/rest/2/get_published_notice/json/'+x['id']
        for a in range(5):
            try:
                d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-helper/1.0'}),timeout=30))
                f.write(json.dumps({'id':x['id'],'buyer':x['organisationName'],'supplier_line':x['awardedSupplier'],'doc':clean(d)})+'\n');f.flush();ok+=1;break
            except urllib.error.HTTPError as e:
                if e.code in(429,403): print('wait',e.code);time.sleep(10);wait=min(1.2,wait+0.2)
                else: bad+=1;print(x['id'],e.code);break
            except Exception as e: print(x['id'],type(e).__name__);time.sleep(3)
        time.sleep(wait)
print('wanted',len(want),'ok',ok,'bad',bad)
