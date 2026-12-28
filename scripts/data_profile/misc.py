import pandas as pd,json,re,zipfile
d=json.load(open('dl/misc/cfpb2.json')); d=d if isinstance(d,list) else [h['_source'] for h in d['hits']['hits']]
c=pd.DataFrame([x.get('_source',x) for x in d]); print('CFPB',c.shape,list(c.columns)); 
if 'complaint_what_happened' in c:
    t=c.complaint_what_happened; print('narr len median',t.str.len().median(),'XXXX%',round(100*t.str.contains('XXXX').mean(),1),'exact dup narr%',round(100*t.duplicated().mean(),1),'companies',c.company.nunique()); print({x:round(100*c[x].isin(['',None]).mean(),1) for x in c.columns})
x=pd.concat(pd.read_excel('dl/uci/online_retail_II.xlsx',sheet_name=None,dtype={'Invoice':str,'StockCode':str})); print('RETAIL II',x.shape,{k:round(100*x[k].isna().mean(),1) for k in x}); print('dup rows%',round(100*x.duplicated().mean(),1),'neg qty%',round(100*(x.Quantity<0).mean(),1),'price<=0',(x.Price<=0).sum(),'cancel%',round(100*x.Invoice.str.startswith('C').mean(),1)); n=x.groupby('StockCode').Description.nunique(); print('stock codes',len(n),'>1 description%',round(100*(n>1).mean(),1)); print(list(x[x.StockCode==n.idxmax()].Description.dropna().unique()[:8])); print('customers',x['Customer ID'].nunique())
try:
    m=pd.read_csv('dl/misc/master_clauses.csv',dtype=str,keep_default_na=False); print('CUAD',m.shape); print(list(m.columns)[:14]); e={k:round(100*(m[k].isin(['','[]'])).mean()) for k in m.columns if k in('Parties','Agreement Date','Agreement Date-Answer','Effective Date-Answer','Expiration Date-Answer','Renewal Term-Answer','Governing Law-Answer')}; print('empty%',e); print(m['Agreement Date-Answer'].str.replace(r'\d','9',regex=True).value_counts().head(8).to_dict()); print(m['Agreement Date'].head(6).tolist()); print(m['Expiration Date-Answer'].head(12).tolist()); print(m['Parties'].head(2).tolist())
except Exception as e: print('CUAD err',e)
try:
    z=zipfile.ZipFile('dl/misc/cuad_data.zip'); print(z.namelist()); q=json.loads(z.read('CUADv1.json')); L=[len(p['paragraphs'][0]['context']) for p in q['data']]; print('contracts',len(L),'chars median',sorted(L)[len(L)//2],'max',max(L),'total',sum(L))
except Exception as e: print('cuadzip',e)
