"""Stage 2: add company records, slavery-register entries, payment reports and ledger summaries; measure three sizes; count question patterns.
Usage: python -I measure_corpus.py <old_dl_dir> <v2_data_dir> <scripts_dir>. Run build_corpus.py first. No model is called."""
import sys,json,re,collections,pandas as pd
D,V,S=[a.rstrip('/')+'/' for a in sys.argv[1:4]]
src=open(S+'build_corpus.py').read().split('# ---------- official name -> number table')[0]; exec(src.replace("D,V,W=[a.rstrip('/')+'/' for a in sys.argv[1:4]]",""))
R,led,L2,cnt,multi=pd.read_pickle(V+'corpus/stage1.pkl'); CH=json.load(open(V+'corpus/ch_records.json'))
msr=rd(D+'msr/m2025.csv'); pp=rd(D+'pp/pp.csv'); msr['no']=msr.CompanyNumber.map(no8); pp['no']=pp['Company number'].map(no8)
allno=set(cnt); T=[]
def rec(part,rid,lines,no,name,**k): T.append(dict(id=rid,part=part,text=scrub('\n'.join(l for l in lines if l and not l.rstrip().endswith(':'))),no=no,suppliers=[name],**k))
flat=lambda t:re.sub(r'\s*\r?\n\s*','; ',cl(t))
# company records
prev={}
for n in sorted(allno):
    c=CH.get(n)
    if not isinstance(c,dict): continue
    pv=c.get('PreviousNames') or []; pv=[pv] if isinstance(pv,dict) else pv; prev[n]=pv; a=c.get('RegAddress') or {}; sic=(c.get('SICCodes') or {}).get('SicText') or []; sic=[sic] if isinstance(sic,str) else sic
    rec('company',f'co-{n}',['Company record','Name: '+c['CompanyName'],'Registered address: '+', '.join(v for k,v in a.items() if isinstance(v,str)),'Type: '+str(c.get('CompanyCategory') or ''),'Status: '+str(c.get('CompanyStatus') or ''),'Formed on: '+str(c.get('IncorporationDate') or ''),'Business: '+'; '.join(re.sub(r'^\d+ - ','',x) for x in sic)]+[f"Earlier name: {p['CompanyName']} (until {p['CONDate']})" for p in pv]+['Accounts type: '+str((c.get('Accounts') or {}).get('AccountCategory') or '')],n,c['CompanyName'])
# slavery register: linked firms and every other firm that names the same parent
m=msr[~msr.OrganisationName.str.fullmatch(r'\d+')].copy(); m['pk']=m.ParentName.map(legal); lm=m[m.no.isin(allno)&(m.no!='')]; own={legal(x) for x in lm.OrganisationName}
pk=set(lm.pk)-{''}; sis=m[(m.pk.isin(pk)|m.pk.isin(own))&~m.no.isin(allno)&(m.pk!='')]
SK={'StatementYear','CompanyNumber','LastUpdated','StatementURL','EmailAddressNoURL','StatementSummaryURL','ApprovingPerson','PDFDate','PDFURL','OrganisationName','no','pk','Address'}
def msrrec(d,part):
    for i,r in zip(d.index,d.to_dict('records')):
        rec(part,f'ms-{i}',['Modern slavery statement register entry, 2025','Organisation: '+r['OrganisationName'],'Parent organisation: '+r['ParentName']]+[re.sub(r'(?<=[a-z])(?=[A-Z0-9])',' ',k)+': '+flat(v) for k,v in r.items() if k not in SK|{'ParentName'} and v],r['no'],r['OrganisationName'],pk=r['pk'])
msrrec(lm,'slavery'); msrrec(sis,'slavery_sister')
# ownership records (GLEIF, CC0)
G=json.load(open(V+'gleif/g.json')); gl={}
for k,p in G['parent'].items():
    a=G['lei'][k]; n=no8(a['no']); 
    if n in allno and legal(a['name'])!=legal(p['name']): gl[n]=legal(p['name']); rec('ownership',f'own-{n}',['Ownership record','Firm: '+a['name'],'Ultimate parent company: '+p['name']],n,a['name'])
# payment reports
q=pp[pp.no.isin(allno)&(pp.no!='')].copy(); q['rank']=q.groupby('no')['End date'].rank(method='first',ascending=False)
PK={'Report Id','Policy Regime','Company number','URL','no','rank','Company','Filing date'}
for r in q.to_dict('records'):
    rec('payrep',f"pp-{r['Report Id']}",['Payment practices report','Company: '+r['Company'],'Filed: '+r['Filing date']]+[f'{k}: {flat(v)}' for k,v in r.items() if k not in PK and v not in('','None','False')],r['no'],r['Company'],rank=r['rank'])
# ledger: one text per supplier account and financial year
ORG=re.compile(r'\b(LTD|LIMITED|PLC|LLP|CIC|COUNCIL|TRUST|NHS|SCHOOL|COLLEGE|UNIVERSITY|GROUP|SERVICES?|CARE|CENTRE|ASSOCIATION|SOCIETY|CHURCH|HOUSING|CHARITY|FOUNDATION|PARTNERSHIP|SOLUTIONS|COMMUNITY|HOMES?|ACADEMY|PRIMARY|BOROUGH|CLUB|FOSTERING|HEALTH)\b')
led['no']=led.nm.map(lambda s:L2['ledger'].get(s,'')); led['mo']=led.PaymentDate.str[:7]; g=led.groupby(['BeneficiaryOtherID','fy']); person=set()
for (acc,fy),x in g:
    nm=x.nm.mode()[0]; no=x.no.max()
    if not no and not ORG.search(norm(nm)): person.add(nm); continue
    mo=x.groupby('mo').amt.sum(); cat=x.groupby('ProclassLabel').amt.sum().sort_values(ascending=False).head(4); un=x.groupby('OrganisationalUnit').amt.sum().sort_values(ascending=False).head(4)
    pur=[p for p in x.Purpose.map(cl).value_counts().index[:3] if p]
    rec('ledger',f'led-{acc}-{fy}',[f'Payments summary, Trafford Council, financial year {fy}','Supplier: '+nm]+['Also written: '+'; '.join(sorted(set(x.nm)-{nm})) if x.nm.nunique()>1 else '']+[f'Total paid: GBP {x.amt.sum():.2f} on {len(x)} lines, {x.InvoiceNumber.nunique()} invoice numbers','By month: '+'; '.join(f'{k} {v:.2f}' for k,v in mo.items()),'Main categories: '+'; '.join(f'{k} {v:.2f}' for k,v in cat.items()),'Paying units: '+'; '.join(un.index),'Line texts seen: '+' | '.join(pur)],no,nm,fy=fy,amt=float(x.amt.sum()))
print('ledger accounts-years left out because the name may be a private person:',len(person),'names')
for r in R:
    r['nos']=[L2['register' if r['part']=='register' else 'notice'].get(s) or '' for s in r['suppliers']] or ['']
    r['traf']=r['part']=='register' or bool(re.search('trafford council|star procurement|trafford borough',r.get('buyer',''),re.I))
for r in T: r['nos']=[r['no']]; r['traf']=True
A=R+T
for r in A:
    for n in r['nos']:
        if n: r['text']=re.sub(r'\b0*'+re.escape(n.lstrip('0'))+r'\b','[number]',r['text'])
for r,t in zip(A,enc.encode_batch([r['text'] for r in A],disallowed_special=())): r['tok']=len(t)
def show(lbl,X):
    d=collections.defaultdict(lambda:[0,0,0])
    for r in X: a=d[r['part']]; a[0]+=1; a[1]+=len(r['text']); a[2]+=r['tok']
    print(f'\n{lbl}: docs {len(X)}, chars {sum(a[1] for a in d.values())}, tokens {sum(a[2] for a in d.values())}'); [print(f'   {p:15} docs {a[0]:5} chars {a[1]:9} tokens {a[2]:8} per doc {a[2]//max(1,a[0])}') for p,a in d.items()]
show('EVERYTHING',A)
qs=['2025-26-Q4','2026-27-Q2']; b3={n for n in cnt if cnt[n]>=3}; b2=set(multi); reg_no={n for r in R if r['part']=='register' and r['q'] in qs for n in r['nos'] if n}; not_no={n for r in R if r['part']!='register' and r['traf'] for n in r['nos'] if n}
fam={r['pk'] for r in T if r['part'].startswith('slavery') and r['pk']}
def size(name):
    o=[]
    for r in A:
        p=r['part']; n=set(r['nos'])-{''}
        if name=='S': k=(p=='register' and r['q']=='2026-27-Q2') or (p.startswith('notice') and r['traf'] and r['suppliers'] and r['year']>='2024') or (p in('company','ledger','slavery','ownership') and n&coreS) or (p=='payrep' and n&coreS and r['rank']<=1)
        elif name=='M': k=(p=='register' and r['q'] in qs) or (p.startswith('notice') and r['traf']) or (p in('company','ledger','slavery','ownership') and n&b2) or (p=='slavery_sister' and r['pk'] in fam2) or (p=='payrep' and n&b2 and r['rank']<=2)
        else: k=True and not(p=='payrep' and r['rank']>8)
        if k: o.append(r)
    return o
coreS=(reg_no|not_no)&b2|b3
lk=collections.defaultdict(set)
for r in T:
    if r['part']=='slavery' and r['pk']: lk[r['pk']].add(r['no'])
fam2={k for k,v in lk.items() if len(v&b2)>=1}
Z={k:size(k) for k in 'SML'}
for k in 'SML':
    show('SIZE '+k,Z[k]); X=Z[k]; pa=collections.defaultdict(set)
    for r in X:
        for n in set(r['nos'])-{''}: pa[n].add('notice' if r['part'].startswith('notice') else 'slavery' if r['part'].startswith('slav') else r['part'])
    c=collections.Counter(len(v) for v in pa.values()); print('   companies by number of parts',dict(sorted(c.items())),'in 2+',sum(v for i,v in c.items() if i>1),'in 3+',sum(v for i,v in c.items() if i>2))
    # question patterns
    reg=[r for r in X if r['part']=='register' and r['q']=='2026-27-Q2']; ttl=collections.Counter(re.search(r'Contract: (.*)',r['text']).group(1) if 'Contract: ' in r['text'] else '' for r in reg); reg=[r for r in reg if ttl[re.search(r'Contract: (.*)',r['text']).group(1) if 'Contract: ' in r['text'] else '']==1]
    aw=[r for r in X if r['part'].startswith('notice') and r['traf'] and len(set(r['suppliers']))==1 and r['nos'][0]]
    ld=collections.defaultdict(dict)
    for r in X:
        if r['part']=='ledger' and r['no']: ld[r['no']][r['fy']]=1
    co={r['no'] for r in X if r['part']=='company'}; own_={r['no'] for r in X if r['part']=='ownership'}; par={**{n:gl[n] for n in own_},**{r['no']:r['pk'] for r in X if r['part']=='slavery' and r['pk']}}; pr={r['no'] for r in X if r['part']=='payrep'}
    kids=collections.defaultdict(set)
    for n,p in par.items(): kids[p].add(n)
    allkids=collections.defaultdict(set)
    for r in X:
        if r['part'].startswith('slavery') and r['pk']: allkids[r['pk']].add(r['suppliers'][0])
    regn={n for r in reg for n in r['nos'] if n}; P=collections.OrderedDict()
    def put(l,q,anch): P[l]=(q,anch)
    put('1a contract field (4 fields)',4*len(reg),len(reg)); npr=sum(r['part']=='payrep' for r in X); put('1b payment report field (3 fields)',3*npr,len(pr))
    a=[r for r in reg if r['nos'][0] in ld]; put('2a contract -> paid in a year',sum(len(ld[r['nos'][0]]) for r in a),len({r['nos'][0] for r in a}))
    a=[r for r in aw if r['nos'][0] in co]; put('2b notice winner -> company record field (formed, status, earlier name)',2*len(a)+sum(bool(prev.get(r['nos'][0])) for r in a),len({r['nos'][0] for r in a}))
    a=[r for r in aw if r['nos'][0] in regn and r['nos'][0] in ld]; put('3a notice winner -> register contract -> paid',sum(len(ld[r['nos'][0]]) for r in a),len({r['nos'][0] for r in a}))
    a=[r for r in reg+aw if par.get(r['nos'][0]) and len(allkids[par[r['nos'][0]]])>1]; put('3b contract or notice -> supplier parent -> other firms with that parent',len(a),len({par[r['nos'][0]] for r in a}))
    a=[(r,s,f) for r in reg+aw if par.get(r['nos'][0]) for s in kids[par[r['nos'][0]]]-{r['nos'][0]} for f in ld.get(s,{})]; put('4a contract or notice -> parent -> sister firm -> paid',len(a),len({par[r['nos'][0]] for r,_,_ in a}))
    a=[(r,s) for r in reg+aw if par.get(r['nos'][0]) for s in kids[par[r['nos'][0]]]-{r['nos'][0]} if s in pr]; put('4b contract or notice -> parent -> sister firm -> payment report',3*len(a),len({par[r['nos'][0]] for r,_ in a}))
    a=[r for r in reg+aw if r['nos'][0] in pr and par.get(r['nos'][0])]; put('extra 3c contract or notice -> firm -> parent named / late share compared',len(a),len({r['nos'][0] for r in a}))
    fams=[p for p in kids if len(kids[p]&set(ld))>=2]; put('extra 4c parent -> all daughter firms we paid -> sum paid',3*len(fams),len(fams))
    nowname={n:legal(c['CompanyName']) for n,c in CH.items() if isinstance(c,dict)}; allreg=[r for r in X if r['part']=='register']; regall={n for r in allreg for n in r['nos'] if n}
    late={r['no'] for r in X if r['part']=='payrep'}; grp=collections.defaultdict(set)
    for r in allreg:
        if not r['nos'][0]: continue
        for f in('Department','Category','Route to market','Status','Agreement type','Supplier size'):
            v=re.search(f+r': (.*)',r['text'])
            if v: grp[(r['q'],f,v.group(1))].add(r['nos'][0])
    g2=[k for k,v in grp.items() if len(v&late)>=2]; g3=[k for k in g2 if len(grp[k]&late&set(ld))>=2]
    put('3d register group -> suppliers -> payment reports -> compare (3 fields)',3*len(g2),len({frozenset(grp[k]&late) for k in g2})); put('4d register group -> suppliers -> payment reports -> worst payer -> paid in a year',3*3*len(g3),len({frozenset(grp[k]&late) for k in g3}))
    g4=[k for k,v in grp.items() if len(v&co)>=2 and len(v&set(ld))>=2]; put('3e register group -> suppliers -> company records -> oldest/newest firm -> paid',2*3*len(g4),len({frozenset(grp[k]&co) for k in g4}))
    old=[r for r in aw if r['nos'][0] in co and legal(r['suppliers'][0])!=nowname.get(r['nos'][0])]; put('3f notice under another name -> company record -> register or payments under present name',sum((r['nos'][0] in regall)+(r['nos'][0] in ld) for r in old),len({r['nos'][0] for r in old if r['nos'][0] in regall or r['nos'][0] in ld}))
    a=[r for r in aw if r['nos'][0] in regall and r['nos'][0] in ld and r['nos'][0] in co]; put('4e notice winner -> company record -> register contract (any loaded quarter) -> paid in a year',sum(len(ld[r['nos'][0]]) for r in a),len({r['nos'][0] for r in a}))
    a=[r for r in aw if r['nos'][0] in ld and r['nos'][0] in late]; put('3g notice winner -> payment report, and paid in the same period',3*len(a),len({r['nos'][0] for r in a}))
    for l,(q_,an) in P.items(): print(f'      {l:75} questions {q_:5} separate starting firms/groups {an}')
with open(V+'corpus/records.jsonl','w') as f:
    for r in A: f.write(json.dumps({**{k:r[k] for k in('id','part','text','tok')},'hidden_numbers':[n for n in r['nos'] if n]})+'\n')
json.dump({k:[r['id'] for r in v] for k,v in Z.items()},open(V+'corpus/size_ids.json','w'))
leak=sum(bool(set(re.findall(r'\b\d{8}\b',r['text']))&{n for n in r['nos'] if n}) for r in A); cn=lambda X:{core(s) for s in X if core(s)}
rg=cn(s for r in R if r['part']=='register' for s in r['suppliers']); nt=cn(s for r in R if r['part']!='register' and r['traf'] for s in r['suppliers']); lg=cn(led.nm.unique()); mc=cn(m.OrganisationName)
print('\nupper bound if a person checks close names (same name after dropping Ltd etc.): register&ledger',len(rg&lg),'notice&ledger',len(nt&lg),'notice&register',len(nt&rg),'all three',len(rg&nt&lg))
print('\nrecords whose text still shows the hidden number',leak); print('texts with an e-mail left',sum('@' in r['text'] for r in A))
