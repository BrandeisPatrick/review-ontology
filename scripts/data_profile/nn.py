import pandas as pd,re
from rapidfuzz import fuzz
def norm(s):
    s=str(s).upper().replace('&',' AND '); s=re.sub(r"['’.]","",s); s=re.sub(r"[^A-Z0-9 ]"," ",s); return re.sub(r"\s+"," ",s).strip()
def cno(x):
    x=re.sub(r'\W','',str(x)).upper()
    if re.fullmatch(r'\d{5,8}',x): return x.zfill(8)
    return x if re.fullmatch(r'[A-Z]{2}\d{6}|R\d{7}|[A-Z]{2}\d{5}R',x) else ''
for f in ('nn18971','nn18974','wn30798'):
    b=open('dl/nn/'+f,'rb').read(); print('=====',f,'0x81-0x9f/A3 bytes',b.count(b'\xa3'),b.count(b'\xc2\xa3'),b.count(b'\x9c'))
    d=pd.read_csv('dl/nn/'+f,dtype=str,keep_default_na=False,encoding='cp1252',encoding_errors='replace',on_bad_lines='skip'); d=d.loc[:,[c for c in d if not c.startswith('Unnamed')]]
    print(d.shape,list(d.columns)); print({c:round(100*(d[c].str.strip()=='').mean(),1) for c in d})
    for c in d:
        if re.search('date|value',c,re.I): print(c,d[c].str.replace(r'\d','9',regex=True).value_counts().head(6).to_dict())
        if re.search('supplier|compan|regist',c,re.I): print(c,d[c].head(4).tolist())
        if d[c].str.len().median()>80: print('  long text',c,int(d[c].str.len().median()))
