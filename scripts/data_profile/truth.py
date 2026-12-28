import pandas as pd,json,re,urllib.request,random,concurrent.futures as cf,sys,time
sys.path.insert(0,'scripts')
from rapidfuzz import fuzz
def norm(s):
    s=str(s).upper().replace('&',' AND '); s=re.sub(r"['’.]","",s); s=re.sub(r"[^A-Z0-9 ]"," ",s); return re.sub(r"\s+"," ",s).strip()
SUF=r"\b(LTD|LIMITED|PLC|LLP|INC|CO|COMPANY|THE|UK|CIC|LP|GROUP|HOLDINGS)\b"
core=lambda s: re.sub(r"\s+"," ",re.sub(SUF," ",norm(s))).strip()
S=pd.read_parquet('uk_sup.parquet'); S=S[S.no!='']
random.seed(7); nos=random.sample(sorted(S.no.unique()),900)
def get(n):
    for k in range(3):
        try:
            r=urllib.request.urlopen(urllib.request.Request(f'http://data.companieshouse.gov.uk/doc/company/{n}.json',headers={'User-Agent':'research-helper/1.0'}),timeout=20)
            return n,json.load(r)['primaryTopic']
        except urllib.error.HTTPError as e:
            if e.code==404: return n,None
            time.sleep(2)
        except Exception: time.sleep(1)
    return n,'ERR'
with cf.ThreadPoolExecutor(6) as ex: R=dict(ex.map(get,nos))
json.dump(R,open('ch_lookup.json','w'))
err=sum(v=='ERR' for v in R.values()); none=sum(v is None for v in R.values()); print('lookups',len(R),'errors',err,'not on live register (dissolved or wrong no.)',none)
cat={'exact':0,'case/punct/suffix only':0,'previous legal name':0,'close (>=85)':0,'trading name / long form (contained)':0,'clearly different':0}; ex={k:[] for k in cat}; st={}
for n,v in R.items():
    if not isinstance(v,dict): continue
    st[v.get('CompanyStatus')]=st.get(v.get('CompanyStatus'),0)+1
    prev=v.get('PreviousNames') or []; prev=[prev] if isinstance(prev,dict) else prev; prev=[p['CompanyName'] for p in prev]
    for nm in S[S.no==n].name.unique():
        a,b=v['CompanyName'],nm
        if a==b: k='exact'
        elif core(a)==core(b): k='case/punct/suffix only'
        elif core(b) in {core(p) for p in prev}: k='previous legal name'
        elif fuzz.ratio(core(a),core(b))>=85: k='close (>=85)'
        elif fuzz.partial_ratio(core(a),core(b))>=90 or fuzz.token_set_ratio(core(a),core(b))>=90: k='trading name / long form (contained)'
        else: k='clearly different'
        cat[k]+=1; ex[k].append((n,nm,a))
t=sum(cat.values()); print({k:(v,round(100*v/t,1)) for k,v in cat.items()},'total names',t); print('status',st)
for k in ex: print(k,ex[k][:14 if 'different' in k else 4])
