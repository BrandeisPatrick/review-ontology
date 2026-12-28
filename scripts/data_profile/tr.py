import pandas as pd,glob,re
from rapidfuzz import fuzz
def norm(s):
    s=str(s).upper().replace('&',' AND '); s=re.sub(r"['’.]","",s); s=re.sub(r"[^A-Z0-9 ]"," ",s); return re.sub(r"\s+"," ",s).strip()
core=lambda s: re.sub(r"\s+"," ",re.sub(r"\b(LTD|LIMITED|PLC|LLP|THE|UK|CO|COMPANY|INC|CIC)\b"," ",norm(s))).strip()
F=[]
for f in sorted(glob.glob('dl/tr/x/**/*.csv',recursive=True)):
    try: d=pd.read_csv(f,dtype=str,keep_default_na=False,encoding='utf-8-sig')
    except Exception as e:
        d=pd.read_csv(f,dtype=str,keep_default_na=False,encoding='cp1252',encoding_errors='replace'); print('not utf8:',f)
    d['file']=f; F.append(d)
print('files',len(F),'header variants',len({tuple(x.columns) for x in F}))
d=pd.concat(F).fillna(''); print(d.shape); print({c:round(100*(d[c].str.strip()=='').mean(),1) for c in d})
for c in ('PaymentDate','EffectiveDate','Amount'): 
    if c in d: print(c,d[c].str.replace(r'\d','9',regex=True).value_counts().head(5).to_dict())
b,i,v='BeneficiaryName','BeneficiaryOtherID','VATRegistrationNumber'
print('names',d[b].nunique(),'ids',d[i].nunique(),'vat',d[v].nunique()); print(d[v].str.replace(r'\d','9',regex=True).value_counts().head(8).to_dict())
d['V']=d[v].str.replace(r'\D','',regex=True); ok=d[d.V.str.fullmatch(r'\d{9}(\d{3})?')&~d.V.str.fullmatch(r'0+')]; ok=ok.assign(V=ok.V.str[:9]); print('rows w valid-looking VAT%',round(100*len(ok)/len(d),1),'distinct VAT',ok.V.nunique())
g=ok.groupby('V'); n=g[b].nunique(); ids=g[i].nunique(); nc=g[b].apply(lambda x:len({core(z) for z in x})); print('VAT with >1 name%',round(100*(n>1).mean(),1),'after case/suffix%',round(100*(nc>1).mean(),1),'VAT with >1 supplier id%',round(100*(ids>1).mean(),1),'max names',n.max())
for x in n.sort_values(ascending=False).head(8).index: print(x,list(ok[ok.V==x][b].unique()[:9]))
g2=d[d[i]!=''].groupby(i)[b].nunique(); print('supplier id >1 name%',round(100*(g2>1).mean(),1)); g3=d.groupby(d[b].map(norm))[i].nunique(); print('name >1 supplier id%',round(100*(g3>1).mean(),1), g3.sort_values(ascending=False).head(5).to_dict())
g4=ok.groupby(ok[b].map(norm)).V.nunique(); print('name with >1 VAT%',round(100*(g4>1).mean(),1))
print('redacted%',round(100*d[b].str.contains('redact',case=False).mean(),1)); print('Purpose distinct',d['Purpose'].nunique(),'median len',d['Purpose'].str.len().median(),d['Purpose'].head(4).tolist()); print('total £',pd.to_numeric(d.Amount.str.replace('[£,]','',regex=True),errors='coerce').sum())
top=ok.assign(a=pd.to_numeric(ok.Amount.str.replace('[£,]','',regex=True),errors='coerce')); print('spend share of VATs with >1 name%',round(100*top[top.V.isin(n[n>1].index)].a.sum()/top.a.sum(),1))
