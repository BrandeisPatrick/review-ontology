import pandas as pd,re
from rapidfuzz import fuzz,process
def norm(s): return re.sub(r"\s+"," ",re.sub(r"[^A-Z0-9 ]"," ",str(s).upper().replace('&',' AND '))).strip()
def dup(names,lab):
    u=pd.Series(sorted(set(names))); n=u.map(norm); print(lab,'distinct names',len(u),'after case/punct',n.nunique())
c=pd.read_csv('dl/misc/chi_vendors.csv',dtype=str,keep_default_na=False); print('CHI pay',c.shape,{x:round(100*(c[x]=='').mean(),1) for x in c}); print(c.check_date.str.replace(r'\d','9',regex=True).value_counts().to_dict()); dup(c.vendor_name,'CHI pay')
f=pd.read_csv('dl/misc/chi_c.csv',dtype=str,keep_default_na=False); print('CHI contracts',f.shape,{x:round(100*(f[x]=='').mean(),1) for x in f}); dup(f.vendor_name,'CHI contracts')
if 'vendor_id' in f:
    n=f.groupby('vendor_id').vendor_name.nunique(); k=f.groupby(f.vendor_name.map(norm)).vendor_id.nunique(); print('vendor ids',len(n),'id with >1 name%',round(100*(n>1).mean(),1),'name with >1 id%',round(100*(k>1).mean(),1)); print(k.sort_values(ascending=False).head(6).to_dict())
s=pd.read_csv('dl/misc/sf_contracts.csv',dtype=str,keep_default_na=False); print('SF',s.shape); dup(s.vendor,'SF')
print({x:round(100*(s[x]=='').mean(),1) for x in s if (s[x]=='').mean()>.05})
