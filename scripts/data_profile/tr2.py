import pandas as pd,glob,re,json
from rapidfuzz import fuzz,process
def norm(s):
    s=str(s).replace('\xa0',' ').upper().replace('&',' AND '); s=re.sub(r"['’.`]","",s); s=re.sub(r"[^A-Z0-9 ]"," ",s); return re.sub(r"\s+"," ",s).strip()
core=lambda s: re.sub(r"\s+"," ",re.sub(r"\b(LTD|LIMITED|PLC|LLP|THE|UK|CO|COMPANY|INC|CIC)\b"," ",norm(s))).strip()
S=pd.concat([pd.read_csv(f,dtype=str,keep_default_na=False,encoding='utf-8-sig') for f in glob.glob('dl/tr/x/*.csv')])
print('NA%',{c:round(100*(S[c].isin(['NA',''])).mean(),1) for c in S}); print('redacted names',S[S.BeneficiaryName.str.contains('redact',case=False)].BeneficiaryName.value_counts().head(5).to_dict())
S['a']=pd.to_numeric(S.Amount,errors='coerce'); print('amount NA',S.a.isna().sum(),'negative%',round(100*(S.a<0).mean(),1),'exact dup rows%',round(100*S.duplicated().mean(),1)); print('nbsp in names',S.BeneficiaryName.str.contains('\xa0').sum(),'names cut at 35 chars',(S.drop_duplicates('BeneficiaryName').BeneficiaryName.str.len()==35).sum())
print('by year rows',S.groupby(S.PaymentDate.str[:4]).size().to_dict())
F=sorted(glob.glob('dl/tr/cr/*.csv')); C=[]
for f in F:
    try: x=pd.read_csv(f,dtype=str,keep_default_na=False,encoding='utf-8-sig')
    except Exception: x=pd.read_csv(f,dtype=str,keep_default_na=False,encoding='cp1252',encoding_errors='replace')
    print(f[9:],x.shape,len(set(x.columns)),list(x.columns)[:32]); x['f']=f; C.append(x)
x=C[-1]; print({c:round(100*(x[c].isin(['NA',''])).mean(),1) for c in x}); sc=[c for c in x if 'upplier' in c][0]
names=[n for n in x[sc].unique() if n not in('NA','')]; sn=[n for n in S.BeneficiaryName.unique()]; sN={norm(n) for n in sn}; sC={core(n):n for n in sn}
ex=sum(n in set(sn) for n in names); nm=sum(norm(n) in sN for n in names); cr=sum(core(n) in sC for n in names); print('register suppliers',len(names),'exact in spend',ex,'after case/punct',nm,'after suffix',cr)
left=[n for n in names if core(n) not in sC]; near=[]
for n in left:
    m=process.extractOne(core(n),list(sC),scorer=fuzz.token_set_ratio); near.append((n,sC[m[0]],m[1]))
near.sort(key=lambda z:-z[2]); print(near[:14]); print('likely fuzzy (>=90)',sum(z[2]>=90 for z in near))
for c in x: 
    if re.search('date|value',c,re.I): print(c,x[c].str.replace(r'\d','9',regex=True).value_counts().head(4).to_dict())
dc=[c for c in x if c=='Description'][0] if 'Description' in x else None
if dc: print('desc len median',x[dc].str.len().median(),x[dc].head(3).tolist())
