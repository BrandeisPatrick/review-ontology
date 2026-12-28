import pandas as pd,json,re,glob,urllib.request,urllib.parse,time,itertools
from rapidfuzz import fuzz
def norm(s):
    s=str(s).upper().replace('&',' AND '); s=re.sub(r"['’.]","",s); s=re.sub(r"[^A-Z0-9 ]"," ",s); return re.sub(r"\s+"," ",s).strip()
SUF=r"\b(LTD|LIMITED|PLC|LLP|INC|CO|COMPANY|THE|UK|CIC|LP|GROUP|HOLDINGS)\b"
core=lambda s: re.sub(r"\s+"," ",re.sub(SUF," ",norm(s))).strip()
# GLEIF coverage
S=pd.read_parquet('uk_sup.parquet'); nos=list(json.load(open('ch_lookup.json')))
ch=json.load(open('ch_lookup.json')); got={}; 
for i in range(0,len(nos),60):
    q=urllib.parse.urlencode({'filter[entity.registeredAs]':','.join(nos[i:i+60]),'page[size]':100})
    try: d=json.load(urllib.request.urlopen(urllib.request.Request('https://api.gleif.org/api/v1/lei-records?'+q,headers={'User-Agent':'research-helper/1.0'}),timeout=30))
    except Exception as e: print('gleif err',e); continue
    for r in d['data']:
        e=r['attributes']['entity']
        if (e.get('registeredAt')or{}).get('id') in('RA000585','RA000586','RA000587') or e['legalAddress']['country']=='GB': got[e['registeredAs']]=(e['legalName']['name'],r['attributes']['registration']['status'],'lei-record' in json.dumps(r['relationships'].get('direct-parent',{}).get('links',{})) )
print('GLEIF: of',len(nos),'sampled supplier numbers with LEI',len(got),'with parent LEI record',sum(v[2] for v in got.values()),'lapsed',sum(v[1]=='LAPSED' for v in got.values()))
dif=[(n,v[0],ch[n]['CompanyName']) for n,v in got.items() if isinstance(ch.get(n),dict) and core(v[0])!=core(ch[n]['CompanyName'])]
print('GLEIF name differs from register name now:',len(dif),dif[:5])
# CF vs FTS same contract
T=pd.read_parquet('uk_tend.parquet'); a=T[T.src=='CF'];b=T[T.src=='FTS']
a=a.assign(k=a.title.map(norm)+'|'+a.buyer.map(core)); b=b.assign(k=b.title.map(norm)+'|'+b.buyer.map(core))
j=a[a.title.str.len()>12].merge(b,on='k'); print('CF/FTS notices with same title+buyer',j.k.nunique())
val={}
for f in glob.glob('dl/cf/*.jsonl')+glob.glob('dl/fts/*.jsonl'):
    for l in open(f):
        try:r=json.loads(l)
        except:continue
        v=[x.get('value',{}).get('amount') for x in (r.get('awards',[])+r.get('contracts',[])) if x.get('value')]; v=[x for x in v if x is not None]
        val[r['id']]=(round(sum(v),2) if v else None, sorted({core(p.get('name')) for p in r.get('parties',[]) if 'supplier' in p.get('roles',[])}))
first=j.drop_duplicates('k'); c=[(val.get(x),val.get(y)) for x,y in zip(first.id_x,first.id_y)]; both=[(x,y) for x,y in c if x and y and x[0] and y[0]]
print('with value in both',len(both),'value differs >1%',sum(abs(x[0]-y[0])>.01*max(x[0],y[0]) for x,y in both),'supplier set differs',sum(x[1]!=y[1] for x,y in c if x and y))
print([ (x,y) for x,y in both if abs(x[0]-y[0])>.01*max(x[0],y[0])][:5])
# dates embedded + buyers
print('distinct buyer names',T.buyer.nunique(),'after core',T.buyer.dropna().map(core).nunique())
# York -> named suppliers
import duckdb
y=pd.read_csv('dl/council/york2025.csv',dtype=str,keep_default_na=False,encoding_errors='replace'); u=[n for n in y.Creditor_Name.unique() if 'REDACT' not in n.upper()]
con=duckdb.connect('ch.duckdb',read_only=True); reg=con.sql('select CompanyName,CompanyNumber from ch').df(); reg['k']=reg.CompanyName.map(norm); regk=set(reg.k)
cand=[n for n in u if norm(n)>='A' and norm(n)<'BROWN']; hit=[n for n in cand if norm(re.sub(r'(?i)\bLtd\b\.?','Limited',n)) in regk or norm(n) in regk]
print('York creditors',len(u),'A-Brown',len(cand),'exact match to register after Ltd->Limited',len(hit),round(100*len(hit)/len(cand),1)); print([n for n in cand if n not in hit][:25])
nu=sorted(u); near=[(x,z,round(fuzz.ratio(core(x),core(z)))) for x,z in itertools.combinations(nu,2) if x[:2].upper()==z[:2].upper() and fuzz.ratio(core(x),core(z))>=92]; print('York near-dup pairs',len(near),near[:12])
pn={norm(n) for n in S[S.no!=''].name}; print('York creditors also named in CF/FTS w/ number',sum(norm(n) in pn for n in u))
