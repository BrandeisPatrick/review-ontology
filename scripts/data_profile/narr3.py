import pandas as pd,glob,re
f=glob.glob('dl/misc/narr3/*.csv')[0]; d=pd.read_csv(f,dtype=str,keep_default_na=False,encoding_errors='replace'); print(d.shape,list(d.columns)); print({c:round(100*(d[c]=='').mean(),1) for c in d})
c=[x for x in d if 'narrative' in x.lower() or 'happened' in x.lower()][0]; n=d[d[c]!=''][c]; print('with narrative',len(n),'median chars',n.str.len().median(),'exact duplicate%',round(100*n.duplicated().mean(),1),'XXXX%',round(100*n.str.contains('XXXX').mean(),1)); co=[x for x in d if x.lower().startswith('company')][0]; print(co,d[co].nunique())
m=d[d[c]!='']; print(m['Product'].value_counts().head(4).to_dict() if 'Product' in m else '')
