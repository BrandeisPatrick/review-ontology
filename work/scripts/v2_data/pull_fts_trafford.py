"""Search Find a Tender (public search form) for a keyword, collect notice numbers, and download each notice's OCDS record.
Usage: python3 -I pull_fts_trafford.py <keyword> <out_prefix> <max_pages>. Open Government Licence v3.0."""
import sys,re,json,time,urllib.request,urllib.parse,http.cookiejar
from html.parser import HTMLParser
kw,out,maxp=sys.argv[1],sys.argv[2],int(sys.argv[3])
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
op.addheaders=[('User-Agent','research-helper/1.0')]
U='https://www.find-tender.service.gov.uk/Search/Results'
class P(HTMLParser):
    inf=False
    def __init__(s): super().__init__(); s.f=[]
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='form' and a.get('id')=='search_form': s.inf=True
        if s.inf and t=='input' and a.get('name'):
            if a.get('type') in('checkbox','radio') and 'checked' not in a: return
            if a.get('type')=='submit': return
            s.f.append([a['name'],a.get('value') or ''])
    def handle_endtag(s,t):
        if t=='form': s.inf=False
h=op.open(U,timeout=40).read().decode('utf8','replace')
p=P();p.feed(h)
f=[(k,kw if k=='keywords' else v) for k,v in p.f]
f+= [('adv_search','')] if not any(k=='adv_search' for k,_ in f) else []
h=op.open(U,data=urllib.parse.urlencode(f).encode(),timeout=60).read().decode('utf8','replace')
m=re.search(r'found\s*(?:<[^>]*>)?\s*([\d,]+)',h);print('found',m and m.group(1))
ids=[]
def grab(h):
    n=0
    for i in re.findall(r'Notice/(\d{6}-\d{4})',h):
        if i not in ids: ids.append(i);n+=1
    return n
grab(h);open(out+'_p1.html','w').write(h)
for q in range(2,maxp+1):
    time.sleep(0.4)
    try: h=op.open(U+'?page=%d'%q,timeout=40).read().decode('utf8','replace')
    except Exception as e: print('page',q,e);break
    if not grab(h): break
print('ids',len(ids));json.dump(ids,open(out+'_ids.json','w'))
ok=0
with open(out+'.jsonl','w') as g:
    for i in ids:
        for a in range(4):
            try:
                d=json.load(op.open('https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages/'+i,timeout=40));g.write(json.dumps({'id':i,'ocds':d})+'\n');g.flush();ok+=1;break
            except urllib.error.HTTPError as e:
                if e.code==429: time.sleep(12)
                else: print(i,e.code);break
            except Exception as e: print(i,type(e).__name__);time.sleep(2)
        time.sleep(0.4)
print('downloaded',ok)
