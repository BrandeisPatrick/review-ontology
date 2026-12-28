"""Fetch the Find a Tender notices that pull_fts_trafford.py did not reach. Usage: python3 -I resume_fts.py <prefix>"""
import json,sys,time,urllib.request,urllib.error
p=sys.argv[1]; ids=json.load(open(p+'_ids.json')); L=[l for l in open(p+'.jsonl') if l.endswith('}\n')]; done={json.loads(l)['id'] for l in L}
with open(p+'.jsonl','w') as g:
    g.writelines(L)
    for i in ids:
        if i in done: continue
        for a in range(4):
            try: d=json.load(urllib.request.urlopen(urllib.request.Request('https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages/'+i,headers={'User-Agent':'research-helper/1.0'}),timeout=40)); g.write(json.dumps({'id':i,'ocds':d})+'\n'); g.flush(); break
            except urllib.error.HTTPError as e:
                if e.code==429: time.sleep(12)
                else: print(i,e.code); break
            except Exception as e: time.sleep(2)
        time.sleep(0.3)
print('wanted',len(ids),'have',sum(1 for _ in open(p+'.jsonl')))
