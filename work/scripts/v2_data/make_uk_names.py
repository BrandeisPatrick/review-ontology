"""Makes uk_names.parquet, the table of company names and numbers that build_corpus.py needs. It also prints how messy the names are.
Usage: python make_uk_names.py, run from the folder that holds dl/. The result is written there, so that folder is <old_work_dir>."""
import pandas as pd,json,re,glob,sys,collections
from rapidfuzz import fuzz,process
def norm(s):
    s=str(s).upper().replace('&',' AND '); s=re.sub(r"['’.]","",s); s=re.sub(r"[^A-Z0-9 ]"," ",s); return re.sub(r"\s+"," ",s).strip()
SUF=r"\b(LTD|LIMITED|PLC|LLP|INC|CO|COMPANY|THE|UK|CIC|LP|GROUP|HOLDINGS)\b"
def core(s): return re.sub(r"\s+"," ",re.sub(SUF," ",norm(s))).strip()
def cno(x):
    x=re.sub(r'\W','',str(x)).upper()
    if re.fullmatch(r'\d{5,8}',x): return x.zfill(8)
    return x if re.fullmatch(r'[A-Z]{2}\d{6}|R\d{7}|[A-Z]{2}\d{5}R',x) else ''
rows=[];tend=[]
for src,fs in (('CF',glob.glob('dl/cf/*.jsonl')),('FTS',glob.glob('dl/fts/*.jsonl'))):
    for f in fs:
        for l in open(f):
            try:r=json.loads(l)
            except:continue
            t=r.get('tender',{}); tend.append((src,r.get('ocid'),r['id'],r['date'][:10],t.get('title') or '',t.get('description') or '',(r.get('buyer')or{}).get('name'),[a.get('value',{}).get('amount') for a in r.get('awards',[])]))
            for p in r.get('parties',[]):
                if 'supplier' in (p.get('roles') or []):
                    i=p.get('identifier') or {}; a=p.get('address') or {}
                    rows.append((src,r['id'],p.get('name') or '',i.get('id') if i.get('scheme')=='GB-COH' else None,i.get('scheme'),' '.join(str(a.get(k,'')) for k in('streetAddress','locality','postalCode')),json.dumps(p.get('contactPoint') or {})))
S=pd.DataFrame(rows,columns='src rel name rawno scheme addr contact'.split()); S['no']=S.rawno.map(lambda x:cno(x) if x else '')
T=pd.DataFrame(tend,columns='src ocid id date title desc buyer vals'.split())
print('releases',T.groupby('src').size().to_dict(),'distinct ocid',T.groupby('src').ocid.nunique().to_dict(),'dates',T.groupby('src').date.agg(['min','max']).to_dict())
for s,g in S.groupby('src'):
    print(s,'supplier mentions',len(g),'with GB-COH%',round(100*g.rawno.notna().mean(),1),'malformed ids%',round(100*(g[g.rawno.notna()].no=='').mean(),1),'bad ex',list(g[g.rawno.notna()&(g.no=='')].rawno.unique()[:12]))
    print('  contact point w/ email or phone%',round(100*g.contact.str.contains('email|telephone').mean(),1),'no address%',round(100*(g.addr.str.strip()=='').mean(),1))
    t=T[T.src==s]; print('  desc len median',t.desc.str.len().median(),'<50 chars%',round(100*(t.desc.str.len()<50).mean(),1),'no value%',round(100*t.vals.map(lambda v:not [x for x in v if x]).mean(),1),'value<=1 %',round(100*t.vals.map(lambda v:any(x is not None and x<=1 for x in v)).mean(),1),'encoding',t.desc.str.contains('â€|Ã|�|&amp;|&#').sum())
K=S[S.no!='']
def stats(K,lab):
    g=K.groupby('no')['name']; n=g.nunique(); nn=g.apply(lambda x:len({norm(v) for v in x})); nc=g.apply(lambda x:len({core(v) for v in x})); m=g.size()
    mm=m>1
    print(lab,'companies',len(n),'with 2+ mentions',int(mm.sum()),'| among those >1 spelling%',round(100*(n[mm]>1).mean(),1),'after case/punct%',round(100*(nn[mm]>1).mean(),1),'after suffix%',round(100*(nc[mm]>1).mean(),1),'max',n.max())
    return n,nc
stats(K[K.src=='CF'],'CF'); stats(K[K.src=='FTS'],'FTS')
pp=pd.read_csv('dl/pp/pp.csv',dtype=str,keep_default_na=False,on_bad_lines='skip')[['Company','Company number']]; pp.columns=['name','no']; pp['src']='PP'
g=pd.read_csv('dl/gpg/gpg25.csv',dtype=str,keep_default_na=False)[['EmployerName','CompanyNumber']]; g.columns=['name','no']; g['src']='GPG'
m=pd.read_csv('dl/msr/m2025.csv',dtype=str,keep_default_na=False,encoding='utf-8-sig')[['OrganisationName','CompanyNumber']]; m.columns=['name','no']; m['src']='MSR'
A=pd.concat([K[['src','name','no']],pp,g,m]); A['no']=A.no.map(cno); A=A[A.no!=''].drop_duplicates()
A.to_parquet('uk_names.parquet'); S.to_parquet('uk_sup.parquet'); T.drop(columns='vals').to_parquet('uk_tend.parquet')
ns=A.groupby('no').src.nunique(); print('companies in N sources',ns.value_counts().sort_index().to_dict())
kn=set(K.no); print('procurement suppliers',len(kn),'also in',{s:len(kn&set(A[A.src==s].no)) for s in('PP','GPG','MSR')}, 'CF&FTS',len(set(K[K.src=='CF'].no)&set(K[K.src=='FTS'].no)))
B=A[A.no.isin(ns[ns>1].index)]; n,nc=stats(B,'ALL sources, companies in 2+ sources')
for i in nc.sort_values(ascending=False).head(8).index: print(i,list(B[B.no==i].name.unique()[:8]))
