import pandas as pd,sys,re,json
from rapidfuzz import fuzz
def norm(s):
    s=re.sub(r"[^A-Z0-9 ]"," ",str(s).upper()); return re.sub(r"\s+"," ",s).strip()
SUF=r"\b(INC|INCORPORATED|LLC|L L C|LTD|LIMITED|CORP|CORPORATION|CO|COMPANY|LP|LLP|PLC|THE)\b"
def core(s): return re.sub(r"\s+"," ",re.sub(SUF," ",norm(s))).strip()
out={}
for f,lab in [('FY2025_089_Contracts_Full_20261210_1.csv','DOE contracts FY25'),('FY2025_075_Contracts_Full_20261210_1.csv','HHS contracts FY25'),('FY2025_089_Assistance_Full_20261210_1.csv','DOE grants FY25'),('FY2025_091_Contracts_Full_20261210_1.csv','ED contracts FY25')]:
    d=pd.read_csv('dl/usa/x/'+f,dtype=str,keep_default_na=False)
    r={'rows':len(d),'cols':d.shape[1]}
    miss=lambda c:(round(100*(d[c].str.strip()=='').mean(),1) if c in d else None)
    r['missing%']={c:miss(c) for c in ['recipient_uei','recipient_duns','recipient_name','recipient_name_raw','recipient_doing_business_as_name','recipient_parent_uei','recipient_parent_name','recipient_phone_number','transaction_description','naics_code','solicitation_date','number_of_offers_received','period_of_performance_current_end_date'] if c in d}
    r['cols_over_90%_empty']=int(((d=='').mean()>.9).sum())
    g=d[(d.recipient_uei!='')&(d.recipient_name_raw!='')].groupby('recipient_uei')
    n=g.recipient_name_raw.nunique(); nn=g.recipient_name_raw.apply(lambda x:len({norm(v) for v in x})); nc=g.recipient_name_raw.apply(lambda x:len({core(v) for v in x}))
    r['ueis']=len(n); r['uei_>1raw_name%']=round(100*(n>1).mean(),1); r['uei_>1name_afterpunct%']=round(100*(nn>1).mean(),1); r['uei_>1name_aftersuffix%']=round(100*(nc>1).mean(),1); r['max_names']=int(n.max())
    r['raw!=clean rows%']=round(100*(d.recipient_name_raw.map(norm)!=d.recipient_name.map(norm)).mean(),1)
    # one normalised name -> many UEI
    d['nm']=d.recipient_name_raw.map(norm); k=d[d.recipient_uei!=''].groupby('nm').recipient_uei.nunique()
    r['name_>1uei%']=round(100*(k>1).mean(),1); 
    p=d[(d.recipient_parent_uei!='')].groupby('recipient_parent_uei').recipient_uei.nunique(); r['parents']=len(p); r['parent_>1child%']=round(100*(p>1).mean(),1)
    a=d[d.recipient_uei!=''].groupby('recipient_uei').recipient_address_line_1.nunique(); r['uei_>1address%']=round(100*(a>1).mean(),1)
    t=d.transaction_description; r['desc_chars_median']=int(t.str.len().median()); r['desc_<20chars%']=round(100*(t.str.len()<20).mean(),1); r['desc_distinct%']=round(100*t.nunique()/len(d),1)
    ex=n.sort_values(ascending=False).head(3).index
    r['examples']={u:list(d[d.recipient_uei==u].recipient_name_raw.unique()[:7]) for u in ex}
    r['encoding_fault_rows']=int(t.str.contains('Ã|â€|�|\\?\\?').sum())
    if 'recipient_parent_name_raw' in d: 
        pp=d[d.recipient_parent_uei!=''].groupby('recipient_parent_uei').recipient_parent_name_raw.nunique(); r['parent_>1name%']=round(100*(pp>1).mean(),1)
    out[lab]=r; print(lab,json.dumps(r,indent=0))
json.dump(out,open('usa_profile.json','w'))
