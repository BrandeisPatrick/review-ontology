import pandas as pd,json,re
def rd(f,**k): return pd.read_csv(f,dtype=str,keep_default_na=False,on_bad_lines='skip',**k)
pp=rd('dl/pp/pp.csv'); print('PP',pp.shape,'unique companies',pp['Company number'].nunique(), pp['Filing date'].min(),pp['Filing date'].max()); print([c for c in pp.columns])
ft=pp['Payment terms information'] if 'Payment terms information' in pp else None
print(pp['Company number'].str.len().value_counts().head(5).to_dict())
n=pp.groupby('Company number')['Company'].nunique(); print('PP company no with >1 name %',round(100*(n>1).mean(),1), 'examples',[list(pp[pp['Company number']==i]['Company'].unique()) for i in n.sort_values(ascending=False).head(3).index])
for c in pp.columns:
    l=pp[c].str.len(); 
    if l.mean()>40: print('  freetext',c,round(l.mean()),'empty%',round(100*(l==0).mean(),1))
g=rd('dl/gpg/gpg25.csv'); print('GPG',g.shape,'no company number %',round(100*(g.CompanyNumber=='').mean(),1),'EmployerName!=CurrentName',(g.EmployerName!=g.CurrentName).sum(), 'dup company no',g[g.CompanyNumber!=''].CompanyNumber.duplicated().sum())
m=rd('dl/msr/m2025.csv',encoding='utf-8-sig'); print('MSR',m.shape,'no company number %',round(100*(m.CompanyNumber=='').mean(),1)); print(m[['OrganisationName','CompanyNumber','ParentName','LastUpdated','Turnover']].head(8).to_string()); 
print(m.OrganisationName.str.fullmatch(r'\d+').sum(),'names that are only digits')
y=rd('dl/council/york2025.csv',encoding_errors='replace'); print('YORK',y.shape, 'creditors',y.Creditor_Name.nunique()); print(y.Creditor_Name.value_counts().head(8)); print({c:round(100*(y[c]=='').mean(),1) for c in y.columns})
print(y.Payment_Date.str.replace(r'\d','9',regex=True).value_counts().head(5).to_dict())
print(y.Creditor_Name.str.contains('REDACT|Redact').mean())
