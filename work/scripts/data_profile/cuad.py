import json,re,collections,pandas as pd
q=json.load(open('dl/misc/CUAD_v1.json'))['data']; T=[' '.join(p['context'] for p in d['paragraphs']) for d in q]; n=len(T); L=sorted(map(len,T))
print('contracts',n,'chars median',L[n//2],'max',L[-1],'total',sum(L))
print('redacted [***] or *** %',round(100*sum(bool(re.search(r'\*\*\*|\[\*+\]|\[_+\]',t)) for t in T)/n,1),'encoding faults %',round(100*sum(bool(re.search('â€|Ã.|�|ï¿½',t)) for t in T)/n,1),'odd spacing',round(100*sum(len(re.findall(r'\w  +\w',t))>50 for t in T)/n,1))
m=pd.read_csv('dl/misc/master_clauses.csv',dtype=str,keep_default_na=False)
import ast
P=collections.Counter()
for x in m['Parties']:
    try:
        for p in set(ast.literal_eval(x)): 
            if len(p)>6 and re.search(r'(?i)\b(inc|corp|ltd|llc|limited|company|co|gmbh|plc|l\.p|bank)\b',p): P[re.sub(r'[^A-Z0-9 ]','',p.upper()).strip()]+=1
    except Exception: pass
print('party strings',len(P),'in >1 contract',sum(v>1 for v in P.values()),P.most_common(10))
yes=[c for c in m.columns if c.endswith('-Answer')]; print('answer columns',len(yes)); print({c:round(100*(m[c].str.lower()=='yes').mean()) for c in yes if set(m[c].str.lower().unique())<={'yes','no',''}})
