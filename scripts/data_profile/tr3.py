import pandas as pd,glob,re,json
P=[]
for f in sorted(glob.glob('dl/tr/x/*.csv')):
    d=pd.read_csv(f,dtype=str,keep_default_na=False,encoding='utf-8-sig'); print(f[8:],len(d),d.PaymentDate.min(),d.PaymentDate.max(),d.EffectiveDate.min(),d.EffectiveDate.max(),'dup within%',round(100*d.duplicated().mean(),1)); d['f']=f; P.append(d)
a=pd.concat(P); k=['PaymentDate','TransactionNumber','Amount','InvoiceNumber','Purpose','ProfitCentre','BeneficiaryOtherID']; u=a.drop_duplicates(['f']+k); print('rows in >1 file',u.duplicated(k).sum()); print('distinct rows',len(a.drop(columns='f').drop_duplicates()))
x=a[a.VATRegistrationNumber!='NA']; print('suppliers ids with VAT',x.BeneficiaryOtherID.nunique(),'of',a.BeneficiaryOtherID.nunique()); a['amt']=pd.to_numeric(a.Amount); print('spend share with VAT%',round(100*a[a.VATRegistrationNumber!='NA'].amt.sum()/a.amt.sum(),1)); print('spend after dedupe', a.drop(columns='f').drop_duplicates().amt.sum())
for v in ('GB218770886',): 
    h=a[a.VATRegistrationNumber==v].drop(columns='f').drop_duplicates(); print('HC-One VAT group: names',h.BeneficiaryName.nunique(),'ids',h.BeneficiaryOtherID.nunique(),'total',round(h.amt.sum()),'largest single name',round(h.groupby('BeneficiaryName').amt.sum().max()))
s=a[a.VATRegistrationNumber!='NA'].copy(); s['v']=s.VATRegistrationNumber.str.replace(r'\D','',regex=True).str[:9]; print('ids that share a VAT with another id',(lambda t:t[t>1].sum())(s.groupby('v').BeneficiaryOtherID.nunique()),'in',(s.groupby('v').BeneficiaryOtherID.nunique()>1).sum(),'groups')
for f in sorted(glob.glob('dl/tr/cr/202[45]*.csv'))[:4]:
    try:x=pd.read_csv(f,dtype=str,keep_default_na=False,encoding='utf-8-sig')
    except Exception:x=pd.read_csv(f,dtype=str,keep_default_na=False,encoding='cp1252')
    c=[c for c in x if 'egistration' in c][0]; print(f[9:],'company number filled%',round(100*x[c].str.contains(r'\d{5}').mean(),1),x[c].unique()[:8].tolist(), x['Start Date'].str.replace(r'\d','9',regex=True).value_counts().head(3).to_dict(), x[[k for k in x if k.strip()=='Value'][0]].head(3).tolist())
T=pd.read_parquet('uk_tend.parquet'); print('Trafford buyers in CF/FTS sample',T[T.buyer.fillna('').str.contains('Trafford',case=False)].groupby(['src','buyer']).size().to_dict())
