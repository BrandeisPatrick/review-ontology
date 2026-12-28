"""Build the draft Trafford supplier corpus (one text per record) and measure it. No model is called.
Usage: python -I build_corpus.py <old_dl_dir> <v2_data_dir> <old_work_dir>
Writes <v2_data_dir>/corpus/records.jsonl (id, part, text, suppliers, hidden company numbers) and prints counts."""
import sys,json,re,html,glob,os,collections
import pandas as pd, tiktoken
from rapidfuzz import fuzz
D,V,W=[a.rstrip('/')+'/' for a in sys.argv[1:4]]
enc=tiktoken.get_encoding('o200k_base'); tok=lambda t:len(enc.encode(t,disallowed_special=()))
def rd(f,encs=('utf-8-sig','cp1252')):
    for e in encs:
        try: return pd.read_csv(f,dtype=str,keep_default_na=False,on_bad_lines='skip',encoding=e)
        except UnicodeDecodeError: pass
def norm(s):
    s=html.unescape(str(s)).upper().replace('&',' AND '); s=re.sub(r"['’.`]","",s); s=re.sub(r"[^A-Z0-9 ]"," ",s); return re.sub(r"\s+"," ",s).strip()
def legal(s):   # case, punctuation, Ltd = Limited only
    s=norm(re.split(r'\bT/?A\b|\btrading as\b',str(s),flags=re.I)[0]); s=re.sub(r'\bLTD\b','LIMITED',s); s=re.sub(r'\bPUBLIC LIMITED COMPANY\b','PLC',s); return re.sub(r'^THE ','',s)
SUF=r"\b(LTD|LIMITED|PLC|LLP|INC|CO|COMPANY|THE|UK|CIC|LP)\b"
core=lambda s:re.sub(r"\s+"," ",re.sub(SUF," ",norm(s))).strip()
no8=lambda n:(lambda x:x.zfill(8) if re.fullmatch(r'\d{5,8}',x) else (x if re.fullmatch(r'[A-Z]{2}\d{6}',x) else ''))(re.sub(r'\s','',str(n)).upper())
PHONE=r'(?<![\d.,/£#-])(?:\+44[ ()]*(?:0[ )]*)?|\(?0(?=[1-9]))(?:\d[ ()]{0,2}){8,9}\d(?![\d.,/-]?\d)'   # UK phone numbers only: an earlier, wider rule also wiped money amounts
scrub=lambda t:re.sub(PHONE,'[phone]',re.sub(r'\S+@\S+','[email]',t))
nk=lambda c:re.sub(r'[^a-z0-9]','',str(c).lower())
def cl(t): return re.sub(r'[ \t]+',' ',re.sub(r'<[^>]+>',' ',html.unescape(html.unescape(str(t or ''))))).replace('\r','').strip()
# ---------- official name -> number table
nn=collections.defaultdict(set); cur=collections.defaultdict(set)
def add(n,name,src):
    n=no8(n)
    if n and legal(name): nn[legal(name)].add(n); cur[n].add((str(name).strip(),src))
msr=rd(D+'msr/m2025.csv'); pp=rd(D+'pp/pp.csv'); gpg=rd(D+'gpg/gpg25.csv')
for r in msr[['CompanyNumber','OrganisationName']].itertuples(): add(r[1],r[2],'msr')
for r in pp[['Company number','Company']].drop_duplicates().itertuples(): add(r[1],r[2],'pp')
for r in gpg[['CompanyNumber','EmployerName','CurrentName']].itertuples(): add(r[1],r[2],'gpg');add(r[1],r[3],'gpg')
un=pd.read_parquet(W+'uk_names.parquet')
for r in un[['no','name','src']].itertuples(): add(r[1],r[2],r[3])
ch=pd.read_csv(V+'ch_part1_names.csv',dtype=str,keep_default_na=False)
for r in ch.itertuples(): add(r[1],r[2],'ch')
# ---------- records
R=[]
def rec(part,rid,lines,sup,extra=None):
    t='\n'.join(l for l in lines if l and not l.endswith(': ')); R.append(dict(id=rid,part=part,text=scrub(t),suppliers=[s for s in sup if s],**(extra or {})))
# contract register, all quarters
known={}  # register's own company numbers
for f in sorted(glob.glob(D+'tr/cr/*.csv')):
    q=os.path.basename(f)[:10]; x=rd(f); x.columns=[nk(c) for c in x]   # the council renames its columns between quarters
    for i,r in enumerate(x.to_dict('records')):
        g=lambda *k:next((cl(r[a]) for a in map(nk,k) if a in r and r[a] not in('','-')),'')
        sup=g('Supplier','Supplier Name'); n=no8(g('Company Registration Number','SupplierCompanyRegistrationNumber'))
        rec('register',f'reg-{q}-{i}',[f"Contracts register entry, Trafford Council, {q}",'Contract ID: '+g('UID'),'Contract: '+g('SourcingToContractRecordName','Name'),('Description: '+g('Description')) if g('Description')!=g('SourcingToContractRecordName') else '','Supplier: '+sup,'Department: '+', '.join(z for z in(g('CouncilDirectorate'),g('CouncilDepartment')) if z)+g('Customer Name'),'Category: '+g('CPVCode','Classification'),'Agreement type: '+g('AgreementType','Contract Type Detail'),'Under framework: '+g('ParentContractOrFramework'),'Status: '+g('Status','Contract Status'),'Start date: '+g('StartDate','Start Date'),'First end date: '+g('InitialEndDateOriginalTerm'),'Current end date: '+g('EndDate','End Date'),'Last possible end date: '+g('LastPossibleEndDateCalc','Maximum Extension Date'),'Value: '+g('OriginalContractValue','Value'),'Value with changes: '+g('OriginalContractValuePlusModifications'),'Average yearly value: '+g('AnnualContractValue','Annual Contract Value (average)','Annual Value'),'Route to market: '+g('RouteToMarket','Route to Market'),'Supplier size: '+g('SupplierSize','Supplier Type')],[sup],{'q':q})
        if n and sup and q!='2025-26-Q2': known[sup]=n   # that file lost every zero in the numbers
# Contracts Finder
def day(s): return (s or '')[:10]
cfno={}
for l in open(V+'cf_trafford/details.jsonl'):
    x=json.loads(l); n=x['doc']['notice']; aw=x['doc'].get('awards') or []; add_t=[cl(a.get('textData')) for a in (x['doc'].get('additionalDetails') or []) if a.get('dataType')=='AdditionalText']
    L=['Public notice, Contracts Finder','Title: '+cl(n['title']),'Reference: '+cl(n.get('identifier')),'Buyer: '+cl(n['organisationName']),'Type and status: '+f"{n['type']}, {n['status']}",'Published: '+day(n['publishedDate']),'Contract period: '+day(n.get('start'))+' to '+day(n.get('end')),f"Value range: GBP {n.get('valueLow')} to {n.get('valueHigh')}",'Subject: '+cl(n.get('cpvDescription')),'Procedure: '+cl(n.get('procedureType')),'Description: '+cl(n['description'])]+['More details: '+a for a in add_t if a]
    ss=[]
    for a in aw:
        s=cl(a.get('supplierName')); ss.append(s); k=no8(a.get('reference')) if 'COMPANIES' in str(a.get('referenceType')).upper() else ''
        if k: cfno[s]=k
        L.append(f"Awarded to: {s}, {cl(a.get('supplierAddress'))}. Award date {day(a.get('awardedDate'))}, value GBP {a.get('value')}, from {day(a.get('startDate'))} to {day(a.get('endDate'))}")
    rec('notice_cf','cf-'+x['id'],L,ss,{'buyer':n['organisationName'],'year':day(n['publishedDate'])[:4]})
# Find a Tender
ftno={}
for l in open(V+'fts_trafford/traf.jsonl'):
    x=json.loads(l)
    if not x['ocds'].get('releases'): continue
    r=x['ocds']['releases'][0]; t=r.get('tender',{}); ps={p['id']:p for p in r.get('parties',[])}
    L=['Public notice, Find a Tender '+x['id'],'Title: '+cl(t.get('title')),'Buyer: '+'; '.join(cl(p['name']) for p in r.get('parties',[]) if 'buyer' in p.get('roles',[])),'Stage: '+', '.join(r.get('tag',[])),'Published: '+day(r.get('date')),'Subject: '+cl((t.get('classification') or {}).get('description')),'Procedure: '+cl(t.get('procurementMethodDetails')),'Description: '+cl(t.get('description')),'Notice note: '+cl(r.get('description'))]
    if t.get('value'): L.append(f"Estimated value: {t['value'].get('currency')} {t['value'].get('amount',t['value'].get('amountGross'))}")
    for lo in t.get('lots',[]) or []:
        if cl(lo.get('description')) and cl(lo.get('description'))!=cl(t.get('description')): L.append(f"Lot {lo.get('id')}: {cl(lo.get('title'))}. {cl(lo.get('description'))}")
        cr=[f"{cl(c.get('name') or c.get('type'))} {cl(c.get('description'))}" for c in ((lo.get('awardCriteria') or {}).get('criteria') or [])]
        if cr: L.append(f"Lot {lo.get('id')} award criteria: "+'; '.join(cr)[:1500])
    ss=[]
    for a in r.get('awards',[]) or []:
        for s in a.get('suppliers',[]) or []:
            p=ps.get(s['id'],{}); ad=p.get('address',{}); nm=cl(s['name']); ss.append(nm)
            m=re.match(r'GB-COH-(.+)',s['id']); k=no8(m.group(1)) if m else no8((p.get('identifier') or {}).get('id','')) if (p.get('identifier') or {}).get('scheme')=='GB-COH' else ''
            if k: ftno[nm]=k
            L.append(f"Awarded to: {nm}, "+', '.join(cl(ad.get(k2)) for k2 in('streetAddress','locality','postalCode') if ad.get(k2))+f" (lots {', '.join(a.get('relatedLots') or [])})")
    for c in r.get('contracts',[]) or []: L.append(f"Contract signed {day(c.get('dateSigned'))}, value {(c.get('value') or {}).get('currency','')} {(c.get('value') or {}).get('amount',(c.get('value') or {}).get('amountGross',''))}")
    b=(r.get('buyer') or {}).get('name') or ''
    rec('notice_fts','fts-'+x['id'],L,list(dict.fromkeys(ss)),{'buyer':b,'year':day(r.get('date'))[:4]})
# ---------- link names to numbers
for d in(cfno,ftno):
    for s,n in d.items(): add(n,s,'notice')
def link(name):
    k=nn.get(legal(name),set()); return next(iter(k)) if len(k)==1 else ''
led=pd.concat([rd(f).assign(fy=os.path.basename(f)[-11:-4]) for f in sorted(glob.glob(D+'tr/x/*.csv'))]); led['amt']=pd.to_numeric(led.Amount); led['nm']=led.BeneficiaryName.map(lambda s:re.sub(r'\s+',' ',s).strip())
led=led[~led.nm.str.contains('redact',case=False)]
names={'register':{s for r in R if r['part']=='register' for s in r['suppliers']},'notice':{s for r in R if r['part'].startswith('notice') and re.search('trafford council|star procurement|trafford borough',r['buyer'],re.I) for s in r['suppliers']},'ledger':set(led.nm)}
link_direct=lambda s: link(s) or cfno.get(s) or ftno.get(s) or known.get(s,'')
L2={p:{s:link_direct(s) for s in v} for p,v in names.items()}
for p,v in L2.items(): print(p,'supplier names',len(v),'linked to one company number',sum(bool(x) for x in v.values()))
by={p:{n for n in v.values() if n} for p,v in L2.items()}
M=set(msr.CompanyNumber.map(no8))-{''}; P=set(pp['Company number'].map(no8))-{''}
allno=set().union(*by.values()); print('distinct linked companies',len(allno),'| ledger&register',len(by['ledger']&by['register']),'| ledger&notice',len(by['ledger']&by['notice']),'| register&notice',len(by['register']&by['notice']),'| all three',len(by['ledger']&by['register']&by['notice']))
cnt={n:sum([n in by['ledger'],n in by['register'],n in by['notice'],n in M,n in P]) for n in allno}
print('companies by number of parts (ledger, register, notice, slavery entry, payment report):',dict(collections.Counter(cnt.values())),'| with slavery entry',len(allno&M),'| with payment report',len(allno&P))
# name-only overlap (any supplier, also charities and councils without a number)
cs={p:{core(s) for s in v if core(s)} for p,v in names.items()}; al=collections.Counter(s for v in cs.values() for s in v)
print('names after dropping Ltd etc: in 2+ of ledger/register/notice',sum(v>=2 for v in al.values()),'in all 3',sum(v==3 for v in al.values()))
# how names differ for the same number
sp=collections.defaultdict(lambda:collections.defaultdict(set))
for p,v in L2.items():
    for s,n in v.items():
        if n: sp[n][p].add(s)
for n in allno:
    for s,src in cur[n]:
        if src in('msr','pp'): sp[n][src].add(s)
multi=[n for n in allno if cnt[n]>=2]; diff=collections.Counter()
for n in multi:
    a={s for v in sp[n].values() for s in v}
    diff['one spelling' if len(a)==1 else 'case or punctuation only' if len({norm(s) for s in a})==1 else 'Ltd/Limited or "The" only' if len({core(s) for s in a})==1 else 'really different names']+=1
print('companies in 2+ parts',len(multi),dict(diff))
json.dump({'L2':L2,'cnt':cnt,'multi':multi},open(V+'corpus/links.json','w'))
json.dump(sorted(allno),open(V+'corpus/linked_numbers.json','w'))
pd.to_pickle((R,led,L2,cnt,multi),V+'corpus/stage1.pkl')
for p in('register','notice_cf','notice_fts'):
    x=[r for r in R if r['part']==p]; print(p,'docs',len(x),'chars',sum(len(r['text']) for r in x),'tokens',sum(tok(r['text']) for r in x))
