import pandas as pd,re,glob,itertools
from rapidfuzz import fuzz
def norm(s):
    s=str(s).upper().replace('&',' AND '); s=re.sub(r"['’.]","",s); s=re.sub(r"[^A-Z0-9# ]"," ",s); return re.sub(r"\s+"," ",s).strip()
base=lambda s: re.sub(r"\s+"," ",re.sub(r"\b(LTD|LIMITED|PLC|LLP|THE)\b"," ",re.sub(r"#\d+","",re.sub(r"\bT A\b.*","",norm(s))))).strip()
def cno(x):
    x=re.sub(r'\W','',str(x)).upper()
    return x.zfill(8) if re.fullmatch(r'\d{5,8}',x) else (x if re.fullmatch(r'[A-Z]{2}\d{6}|R\d{7}|[A-Z]{2}\d{5}R',x) else '')
fr=[]
for f in sorted(glob.glob('dl/nn/spend_*')):
    b=open(f,'rb').read()
    try: d=pd.read_csv(f,dtype=str,keep_default_na=False,encoding='utf-8-sig')
    except Exception: d=pd.read_csv(f,dtype=str,keep_default_na=False,encoding='cp1252',encoding_errors='replace')
    d=d.loc[:,[c for c in d if not str(c).startswith('Unnamed')]]; print(f,d.shape,list(d.columns)); 
    d['org']='NN' if 'spend_nn' in f else 'WN'; d['f']=f; fr.append(d)
    print('  ',{c:d[c].str.replace(r'\d','9',regex=True).value_counts().head(3).to_dict() for c in d if re.search('date',str(c),re.I)})
    print('  ',d.head(2).to_dict('records'))
for o in('NN','WN'):
    D=[x for x in fr if x.org.iloc[0]==o]; sc=[c for c in D[0].columns if re.search('supplier.*name|beneficiary|supplier|vendor|merchant|payee',c,re.I)]; print(o,'supplier columns',sc)
    if sc:
        s=pd.concat([x[[c for c in sc if c in x]] for x in D]); n=s[sc[0]]; u=n.unique(); print(o,'rows',len(n),'distinct names',len(u),'after base',len({base(x) for x in u}),'#-suffixed',sum('#' in x for x in u),'redacted%',round(100*n.str.contains('redact',case=False).mean(),1)); print(sorted([x for x in u if '#' in x])[:12])
a=pd.read_csv('dl/nn/nn18971',dtype=str,keep_default_na=False,encoding='cp1252',encoding_errors='replace')
a['no']=a['Company Registration No'].map(cno); r=a[a['Company Registration No']!='']; print('NN register reg no present',len(r),'valid format',(r.no!='').sum(),'distinct suppliers',a['Supplier Name'].nunique(),'odd',r[r.no=='']['Company Registration No'].unique()[:8]); 
def sup(f):
    d=pd.read_csv('dl/nn/'+f,dtype=str,keep_default_na=False,encoding='cp1252' if f[0]=='n' else 'utf-8',encoding_errors='replace'); out=[]
    for x in d['Awarded Suppliers']: out+=re.findall(r'(?:^|, )(.+?) \((\d{8,})\) SME \([^)]*\)',x)
    return pd.DataFrame(out,columns=['name','id']).drop_duplicates()
N,W=sup('nn18974'),sup('wn30798')
for l,x in(('NN',N),('WN',W)):
    g=x.groupby(x.name.map(base) if False else x['name'].map(base)).id.nunique(); print(l,'awarded supplier ids',x.id.nunique(),'distinct base names',len(g),'base names with >1 supplier id%',round(100*(g>1).mean(),1),'top',g.sort_values(ascending=False).head(6).to_dict())
N['t']=N.id.str[-6:];W['t']=W.id.str[-6:]; j=N.merge(W,on='t'); same=[fuzz.token_set_ratio(base(x),base(y)) for x,y in zip(j.name_x,j.name_y)]; print('same last-6 id across councils',len(j),'names agree(>=85)%',round(100*sum(s>=85 for s in same)/max(1,len(j)),1)); print([(x,y) for x,y,s in zip(j.name_x,j.name_y,same) if norm(x)!=norm(y)][:12])
