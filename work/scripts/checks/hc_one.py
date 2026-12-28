import pandas as pd,glob
S=pd.concat([pd.read_csv(f,dtype=str,keep_default_na=False,encoding='utf-8-sig') for f in glob.glob('dl/tr/x/*.csv')])
print(list(S.columns)); S['a']=pd.to_numeric(S.Amount,errors='coerce')
v='VATRegistrationNumber'; s=[]
k=S[S.BeneficiaryName.str.contains('HC-ONE|HC ONE|MERIDIAN HEALTHCARE',case=False)]
vn=k[v].value_counts().head(5); print(s, vn.to_dict())
n=[x for x in vn.index if x not in('NA','')][0]; g=S[S[v]==n]
t=g.groupby('BeneficiaryName').a.agg(['sum','count']).sort_values('sum',ascending=False); print(t.to_string()); print(len(t),t['sum'].sum())
print('--- all HC-One / Meridian names by VAT number')
print(k.groupby(['VATRegistrationNumber','BeneficiaryName']).a.agg(['sum','count']).to_string())
