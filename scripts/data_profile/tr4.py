import pandas as pd,glob
a=pd.concat([pd.read_csv(f,dtype=str,keep_default_na=False,encoding='utf-8-sig') for f in glob.glob('dl/tr/x/*.csv')])
r=a[a.BeneficiaryName!='Redacted']; print('non-redacted rows',len(r),'exact dup%',round(100*r.duplicated().mean(),1),'redacted dup%',round(100*a[a.BeneficiaryName=='Redacted'].duplicated().mean(),1)); print(r[r.duplicated(keep=False)].head(3).to_dict('records'))
r=r.assign(amt=pd.to_numeric(r.Amount)); print('non-redacted spend',r.amt.sum(),'share with VAT%',round(100*r[r.VATRegistrationNumber!='NA'].amt.sum()/r.amt.sum(),1))
d=r.drop_duplicates(); h=d[d.VATRegistrationNumber=='GB218770886'].groupby(['BeneficiaryName','BeneficiaryOtherID']).amt.sum().round(); print(h.to_dict()); h=r[r.VATRegistrationNumber=='GB218770886']; print('without dedupe total',h.amt.sum(), h.groupby('BeneficiaryName').amt.sum().max())
def rd(f):
    try:x=pd.read_csv(f,dtype=str,keep_default_na=False,encoding='utf-8-sig')
    except Exception:x=pd.read_csv(f,dtype=str,keep_default_na=False,encoding='cp1252')
    x.columns=[c.strip() for c in x]; c=[c for c in x if 'egistration' in c][0]; return x[['UID','Supplier Name',c]].rename(columns={c:'no'}).drop_duplicates('UID')
q1,q2=rd('dl/tr/cr/2025-26-Q1-Contracts-Register-Trafford.csv'),rd('dl/tr/cr/2025-26-Q2-Contracts-Register-Trafford.csv'); j=q1.merge(q2,on='UID'); j=j[j.no_x.str.contains(r'\d{5}')&j.no_y.str.contains(r'\d{4}')]
print('both quarters have number',len(j),'number contains a zero in Q1',j.no_x.str.contains('0').sum(),'Q2 = Q1 with zeros deleted (and changed)',((j.no_x!=j.no_y)&(j.no_x.str.replace('0','')==j.no_y)).sum(),'other change',((j.no_x!=j.no_y)&(j.no_x.str.replace('0','')!=j.no_y)).sum()); print(j.head(4).to_dict('records'))
