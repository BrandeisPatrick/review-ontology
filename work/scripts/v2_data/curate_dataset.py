"""Makes the curated data set from the saved draft records. No AI is called, and the same input gives the same output.
Usage: python curate_dataset.py <folder of the private storage> <zenith folder>. It writes <storage>/dataset/.
The zenith folder holds zenith.kb and the three zenith_*_qa.json files of CorporateBench.
What to mask (names, initials, home addresses) stands in <storage>/draft_records/masks.json, not here."""
import collections,csv,difflib,hashlib,json,re,sys,zipfile
from pathlib import Path
import tiktoken
P=Path(sys.argv[1]); Z=Path(sys.argv[2]); D=P/'draft_records'; O=P/'dataset'
for x in (O/'keys',O/'emails'): x.mkdir(parents=True,exist_ok=True)
enc=tiktoken.get_encoding('o200k_base'); h=lambda s:hashlib.sha256(('v1:'+s).encode()).hexdigest()
R=[json.loads(l) for l in open(D/'records.jsonl')]; S={k:set(v) for k,v in json.load(open(D/'size_ids.json')).items()}
L=json.load(open(D/'links.json')); CH=json.load(open(D/'ch_records.json')); MASK=json.load(open(D/'masks.json'))
SRC={'register':'contracts_register','notice_cf':'contracts_finder','notice_fts':'find_a_tender','ledger':'payments','company':'company_register','slavery':'slavery_register','ownership':'ownership','payrep':'payment_reports'}
main=[r for r in R if r['id'] in S['M'] and r['part'] in SRC]
core=lambda s:re.sub(r'[^a-z0-9]','',re.sub(r'\b(ltd|limited|plc|llp|the|uk|cic)\b','',str(s).lower().replace('&',' and ')))
FIELD={'register':r'(?m)^Supplier: (.+)$','ledger':r'(?m)^Supplier: (.+)$','payrep':r'(?m)^Company: (.+)$','company':r'(?m)^Name: (.+)$','ownership':r'(?m)^Firm: (.+)$','slavery':r'(?m)^Organisation: (.+)$'}
def names(r):
    if r['part'].startswith('notice'): return [x.strip() for x in re.findall(r'(?m)^Awarded to: (.+?)(?:,|\. Award|$)',r['text'])]
    return [x.strip() for x in re.findall(FIELD[r['part']],r['text'])[:1]]
def clean(t):
    did=[]
    for m in MASK:
        t,k=re.subn(r'(?<!\w)'+re.escape(m['find'])+r'(?!\w)',lambda _:m['put'],t,flags=re.I); did+=[m['why']]*(bool(k) and m['why'] not in did)
    t,k=re.subn(r'\+\d{1,3}[; ]*(?:\(0\))?[ ]*\d(?:[ ()-]{0,2}\d){7,10}|(?<![\w./-])0\d{2,4}[ -]\d{2,4}[ -]\d{2,4}(?:[ -]\d{2,4})?(?![\d/-])','[phone]',t); did+=['phone number masked']*bool(k)
    t,k=re.subn(r'(?i)(company (?:registration )?(?:number|no\.?)[: ]*)(?:[A-Z]{2}\d{6}|\d{7,8})\b',r'\1[number]',t); did+=['company number masked']*bool(k)
    return t,did
def period(r):
    p,i,t=r['part'],r['id'],r['text']
    if p=='register': return i[4:14]
    if p=='ledger': return i[-7:]
    m=re.search({'payrep':r'(?m)^End date: (.+)$'}.get(p,r'(?m)^Published: (.+)$'),t)
    return m.group(1).strip()[:10] if m else {'slavery':'2025'}.get(p,'December 2026')
def url(r):
    p,i=r['part'],r['id']
    return {'notice_cf':'https://www.contractsfinder.service.gov.uk/Notice/'+i[3:],'notice_fts':'https://www.find-tender.service.gov.uk/Notice/'+i[4:],'payrep':'https://check-payment-practices.service.gov.uk/report/'+i[3:],'company':'https://find-and-update.company-information.service.gov.uk/company/'+i[3:]}.get(p,'')
# firm links: which ones to trust
STOP=r'\b(ltd|limited|plc|llp|lp|the|uk|cic|c i c|inc|co|company|community interest company|and|of|t a|ta|trading as)\b'
squash=lambda s:''.join(re.sub(STOP,' ',re.sub(r'[^a-z0-9 ]',' ',re.sub(r"['.]",'',str(s).lower().replace('&',' and ')))).split())
iso=lambda d:'-'.join(reversed(d.split('/'))) if '/' in d else d
FINE={'OC303525','02423347'}  # PWC and Allen Carr's: another spelling, clearly the same firm
def fits(n,official):
    o=squash(official); parts=[squash(x) for x in re.split(r'(?i)\bt/?a\b|trading as|\(|\)|/|,| - ',n)]+[squash(n)]
    return any(p and o and (p in o or o in p or difflib.SequenceMatcher(None,p,o).ratio()>=.85) for p in parts)
def start(r):
    if r['part']=='ledger': return r['id'][-7:-3]+'-04-01'
    m=re.search(r'(?m)^(?:Start date|Published): (.+)$',r['text']); return iso(m[1].strip()) if m else '2025-01-01'
def doubt(n,r):
    if r['part'] not in ('register','ledger','notice_cf','notice_fts') or n in FINE: return ''
    c=CH.get(n) if isinstance(CH.get(n),dict) else {}; ns=names(r)
    if not c: return 'number is not in the company register, perhaps a charity number'
    if n=='04190816' and any(squash(x)=='bt' for x in ns): return 'BT Plc is not BT Group Plc'
    if any(fits(x,c['CompanyName']) for x in ns): return ''
    old=[iso(p['CONDate']) for p in (c.get('PreviousNames') or []) if any(fits(x,p['CompanyName']) for x in ns)]
    if not old: return 'the official name is different'
    return f'the firm gave up this name on {max(old)}, before the record starts' if max(old)<start(r) else ''
def links(r):
    ns=sorted({n for n in r['hidden_numbers'] if n}); d={n:w for n in ns if (w:=doubt(n,r))}
    return [n for n in ns if n not in d],d
# update set: new firms, outside the main set by number and by name, each with records in two or more sources
mn={n for r in main for n in r['hidden_numbers'] if n}; mc={core(x) for r in main for x in names(r)}; by=collections.defaultdict(list)
for r in R:
    if r['id'] in S['M'] or r['part'] not in SRC: continue
    ns=[n for n in r['hidden_numbers'] if n]
    if len(ns)==1 and ns[0] not in mn and links(r)[0] and len(names(r))==1 and not any(core(x) in mc for x in names(r)): by[ns[0]].append(r)
upd=[]
for n in sorted((n for n in by if len({r['part'] for r in by[n]})>1),key=h):
    if len(upd)>=190: break
    upd+=sorted(by[n],key=lambda r:h(r['id']))[:min(6,190-len(upd))]
assert len(main)==2717 and len(upd)==190,(len(main),len(upd))
# a record without a number gets one if its supplier has exactly the name of one trusted firm
same=collections.defaultdict(set)
for r in main+upd:
    ok,_=links(r)
    for n in ok:
        c=CH.get(n) if isinstance(CH.get(n),dict) else {}
        for x in names(r)+[c.get('CompanyName') or '']:
            if len(squash(x))>=4 and c and fits(x,c['CompanyName']) and (len(names(r))==1 or squash(x)==squash(c['CompanyName'])): same[squash(x)].add(n)
form=lambda x:'llp' if re.search(r'(?i)\bllp\b',x) else 'ltd' if re.search(r'(?i)\b(ltd|limited|plc)\b',x) else ''
def by_name(r,ok,d):
    if r['part'] not in ('register','ledger','notice_cf','notice_fts'): return []
    hit={(x,next(iter(same[squash(x)]))) for x in names(r) if len(same.get(squash(x),()))==1}
    return sorted({n for x,n in hit if not form(x) or form(x)==form((CH.get(n) or {}).get('CompanyName',''))}-set(ok)-set(d))  # an LLP is not a Ltd
LINK={}
for r in main+upd:
    ok,d=links(r); add=by_name(r,ok,d); LINK[r['id']]=(sorted(ok+add),d,add)
K=[]; out={}
def write(rows,prefix,f,sets):
    W=[]
    for k,r in enumerate(sorted(rows,key=lambda r:h(r['id'])),1):
        t,did=clean(r['text']); i=f'{prefix}-{k:04d}'
        W.append(dict(id=i,source=SRC[r['part']],set=sets(r),period=period(r),text=t,tokens=len(enc.encode(t,disallowed_special=())),cleaned=did))
        a,d,add=LINK[r['id']]; q=len({squash(x) for x in names(r)})
        K.append(dict(id=i,draft_id=r['id'],company_numbers=a,suppliers_named=q,all_linked=q>0 and len(a)>=q,linked_by_same_name=add,doubtful=[dict(number=n,why=w) for n,w in sorted(d.items())],source_url=url(r))); out[r['id']]=i
    f.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in W),encoding='utf-8'); return W
A=write(main,'rec',O/'records.jsonl',lambda r:'practice' if r['id'] in S['S'] else 'main only'); U=write(upd,'upd',O/'update_records.jsonl',lambda r:'update')
(O/'keys/record_keys.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in K))
# one line for each firm with a trusted number
F=collections.defaultdict(lambda:dict(names=collections.defaultdict(set),records=collections.defaultdict(list)))
for r in main+upd:
    a=LINK[r['id']][0]
    for n in a:
        F[n]['records'][SRC[r['part']]].append(out[r['id']]); c=CH.get(n) if isinstance(CH.get(n),dict) else {}
        for x in names(r):
            if len(names(r))==1 and len(a)==1 or c and squash(x)==squash(c['CompanyName']): F[n]['names'][SRC[r['part']]].add(x)
un={n for r in upd for n in LINK[r['id']][0]}
with open(O/'keys/companies.jsonl','w',encoding='utf-8') as f:
    for n in sorted(F):
        c=CH.get(n) if isinstance(CH.get(n),dict) else {}
        f.write(json.dumps(dict(company_number=n,official_name=c.get('CompanyName'),status=c.get('CompanyStatus'),former_names=[dict(name=p['CompanyName'],until=iso(p['CONDate'])) for p in (c.get('PreviousNames') or [])],in_update_set=n in un,sources=len(F[n]['records']),names={k:sorted(v) for k,v in sorted(F[n]['names'].items())},records={k:sorted(v) for k,v in sorted(F[n]['records'].items())}),ensure_ascii=False)+'\n')
# near copies, for the writers of questions
G=collections.defaultdict(list); line=lambda r,f:(re.search(rf'(?m)^{f}: (.+)$',r['text']) or ['',''])[1]
for r in main:
    if r['part']=='payrep': G[('two reports of one firm for the same period',line(r,'Company'),line(r,'Start date'),line(r,'End date'))].append(out[r['id']])
    if r['part'].startswith('notice'): G[('notices with the same title, winners and first words',line(r,'Title'),re.sub(r'\s','',''.join(re.findall(r'(?m)^Awarded to: (.+)$',r['text']))),line(r,'Description')[:200])].append(out[r['id']])
    if r['part']=='ledger':
        for n in LINK[r['id']][0]: G[('payments of one firm in one year, split over records',n,r['id'][-7:])].append(out[r['id']])
near=sorted((k[0],sorted(v)) for k,v in G.items() if len(v)>1)
(O/'keys/near_copies.jsonl').write_text(''.join(json.dumps(dict(kind=k,ids=v))+'\n' for k,v in near))
# the made-up e-mails
z=zipfile.ZipFile(Z/'zenith.kb'); docs=sorted((n for n in z.namelist() if n.startswith('documents/') and n.endswith('.txt')),key=h)
(O/'emails/documents.jsonl').write_text(''.join(json.dumps(dict(id=f'mail-{k:03d}',text=(t:=z.read(n).decode()),tokens=len(enc.encode(t,disallowed_special=())),original_file=n[10:]),ensure_ascii=False)+'\n' for k,n in enumerate(docs,1)),encoding='utf-8')
Q=[]
for kind in ('kb','topic','integrated'):
    for r in next(v for k,v in json.load(open(Z/f'zenith_{kind}_qa.json')).items() if k!='metadata'):
        a=r['answer']; Q.append(dict(id=f"{kind}-{r['id']}",question=r['question'],answer=json.dumps(a,ensure_ascii=False),answer_type=r['answer_type'],empty_answer=a in (0,False,[],'',None),template=r['template']))
(O/'emails/questions.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in Q),encoding='utf-8')
# source, licence and allowed use
OGL='Open Government Licence v3.0'; OGLU='Yes, also commercially. It does not cover personal data'; LINE='Contains public sector information licensed under the Open Government Licence v3.0.'
NOV='Open Government Licence, version not stated'; LINE0='Name the source and link the Open Government Licence'
SOURCES=[('contracts_register','Trafford Council','https://www.data.gov.uk/ (search: Trafford Council contracts register)',NOV,OGLU,LINE0),
('contracts_finder','UK Government, Contracts Finder','https://www.contractsfinder.service.gov.uk/',OGL,OGLU,LINE),
('find_a_tender','UK Government, Find a Tender','https://www.find-tender.service.gov.uk/',NOV,OGLU,LINE0),
('payments','Trafford Council, spending over 500 pounds, added up by us for each supplier and year','https://www.data.gov.uk/dataset/expenditure-exceeding-500-gbp-supplier-spend',NOV,OGLU,LINE0),
('company_register','Companies House, UK company register','https://www.data.gov.uk/dataset/4462e41a-7413-4359-97f5-420b6ca5f9c0/basic-company-data','Creative Commons Attribution, version not stated','Yes with the source named, but confirm the terms before sharing','Name Companies House as the source'),
('slavery_register','UK Government, modern slavery statement register','https://modern-slavery-statement-registry.service.gov.uk/download',OGL,OGLU,LINE),
('ownership','GLEIF, register of legal entity identifiers','https://www.gleif.org/en/meta/lei-data-terms-of-use','CC0 1.0','Yes, without conditions','Nothing required; name it anyway'),
('payment_reports','UK Government, payment practice reports','https://check-payment-practices.service.gov.uk/',OGL,OGLU,LINE),
('emails','CorporateBench, made-up firm Zenith','https://huggingface.co/datasets/epiq-ai-labs/corporatebench','Apache 2.0','Yes, also commercially','Keep the licence notice and name the source')]
with open(O/'sources.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f,lineterminator='\n'); w.writerow(('source','maker','link','licence','may_we_use_it','what_we_must_do','main_records','main_tokens','update_records'))
    for s in SOURCES:
        a=[x for x in A if x['source']==s[0]]; w.writerow(s+((len(docs),sum(len(enc.encode(z.read(n).decode(),disallowed_special=())) for n in docs),0) if s[0]=='emails' else (len(a),sum(x['tokens'] for x in a),sum(x['source']==s[0] for x in U))))
# what was left out, and why
C=collections.Counter()
used=set(out)
for r in R:
    if r['id'] in used: continue
    C[(r['part'].replace('slavery_sister','slavery_register, other firms of the same group'),'No question uses them' if r['part']=='slavery_sister' else 'Outside the approved main set (other quarters, other buyers, older reports or further suppliers)')]+=1
with open(O/'left_out.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n'); w.writerow(('source','records','reason')); w.writerows((SRC.get(a,a),k,b) for (a,b),k in sorted(C.items()))
print('records',len(A),'tokens',sum(x['tokens'] for x in A),'practice',sum(x['set']=='practice' for x in A),collections.Counter(x['source'] for x in A)); print('update',len(U),'tokens',sum(x['tokens'] for x in U),collections.Counter(x['source'] for x in U),'firms',len({n for r in upd for n in r['hidden_numbers']}))
print('cleaned',collections.Counter(c for x in A+U for c in x['cleaned'])); k=[x for x in K if x['id'][0]=='r']; print('links: records with a trusted number',sum(bool(x['company_numbers']) for x in k),'doubtful links',sum(len(x['doubtful']) for x in k),'added by same name',sum(bool(x['linked_by_same_name']) for x in k),'no supplier named',sum(x['suppliers_named']==0 for x in k),'supplier but no number',sum(x['suppliers_named']>0 and not x['company_numbers'] for x in k),'not all winners linked',sum(x['suppliers_named']>1 and not x['all_linked'] for x in k)); print('near copies',collections.Counter(a for a,_ in near),sum(len(v) for _,v in near))
print('firms',len(F),'| e-mails',len(docs),'| questions',len(Q),'usable',sum(not q['empty_answer'] for q in Q)); print('left out',sum(C.values()),'of',len(R))
