import pandas as pd,glob,re
from rapidfuzz import fuzz,process
def norm(s):
    s=str(s).replace('\xa0',' ').upper().replace('&',' AND '); s=re.sub(r"['’.`]","",s); s=re.sub(r"[^A-Z0-9 ]"," ",s); return re.sub(r"\s+"," ",s).strip()
SUF=r"\b(LTD|LIMITED|PLC|LLP|THE|UK|CO|COMPANY|INC|CIC|GROUP|HOLDINGS|NO|T A|TA|[0-9]+)\b"
def core(s): return re.sub(r"\s+"," ",re.sub(SUF," ",norm(re.sub(r"\(.*?\)?$"," ",str(s))))).strip() or norm(s)
S=pd.concat([pd.read_csv(f,dtype=str,keep_default_na=False,encoding='utf-8-sig') for f in glob.glob('dl/tr/x/*.csv')])
S['a']=pd.to_numeric(S.Amount,errors='coerce'); S=S[~S.BeneficiaryName.str.contains('redact',case=False)]
S['v']=S.VATRegistrationNumber.where(~S.VATRegistrationNumber.isin(['NA','']),None); S['c']=S.BeneficiaryName.map(core)
N=S.groupby(['BeneficiaryName','c'],as_index=False).agg(n=('a','size')); cores=N.c.unique().tolist()
g=S[S.v.notna()].groupby('v').agg(names=('BeneficiaryName','nunique'),lines=('a','size'),money=('a','sum'),cores=('c',lambda x:set(x)))
owner=S.groupby('c').v.agg(lambda x:set(x.dropna())); hasna=S.groupby('c').v.agg(lambda x:x.isna().any())
near={}
for c in set().union(*g.cores): near[c]={m[0] for m in process.extract(c,cores,scorer=fuzz.ratio,score_cutoff=88,limit=8)}|{x for x in cores if x.split()[:2]==c.split()[:2] and len(c.split())>1 and len(' '.join(c.split()[:2]))>=9}|{c}
def stray(row):
    k=set().union(*(near[c] for c in row.cores)); o=set().union(*(owner[c] for c in k)); return pd.Series(dict(other=len(o-{row.name})>0,na=any(hasna[c] for c in k)))
g[['other','na']]=g.apply(stray,axis=1); g['closed']=~(g.other|g.na)
for lab,x in (('all VAT groups',g),('2+ names',g[g.names>1])):
    print(f"{lab}: {len(x)} groups, £{x.money.sum()/1e6:.0f}m | look-alike name under another number {x.other.mean():.0%} | look-alike name with no number {x.na.mean():.0%} | closed {x.closed.sum()} ({x.closed.mean():.0%}), £{x[x.closed].money.sum()/1e6:.0f}m")
print(g[(g.names>1)&g.closed].sort_values('money',ascending=False).head(8)[['names','lines','money']].to_string())
print('closed, 1 name, 10+ lines:',((g.names==1)&g.closed&(g.lines>=10)).sum())
