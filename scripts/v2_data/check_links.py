"""How far can an exact legal-name match be trusted? Compare it with numbers typed in notices and old registers.
Usage: python -I check_links.py <old_dl_dir> <v2_data_dir> <old_work_dir> <scripts_dir>"""
import sys
src=open(sys.argv[4]+'/build_corpus.py').read().split('# how names differ for the same number')[0].replace("for d in(cfno,ftno):\n    for s,n in d.items(): add(n,s,'notice')\n","")
exec(src)
off=collections.defaultdict(set)
for n,v in cur.items():
    for s,z in v:
        if z in('ch','msr','pp','gpg'): off[legal(s)].add(n)
for lab,d in(('Contracts Finder',cfno),('Find a Tender',ftno),('old registers',known)):
    a=[(s,n,off[legal(s)]) for s,n in d.items() if len(off.get(legal(s),()))==1]; bad=[(s,n,o) for s,n,o in a if n not in o]
    print(lab,'names with a typed number',len(d),'| also matched by exact official name',len(a),'| numbers disagree',len(bad),bad[:6])
print('official names that point to 2+ numbers',sum(len(v)>1 for v in off.values()),'of',len(off))
ORG=re.compile(r'\b(LTD|LIMITED|PLC|LLP|CIC|INC|COUNCIL|TRUST|NHS|SCHOOL|COLLEGE|UNIVERSITY|GROUP|SERVICES?|CARE|CENTRE|ASSOCIATION|SOCIETY|HOUSING|CHARITY|FOUNDATION|PARTNERSHIP|SOLUTIONS|COMMUNITY|HOMES?|SUPPORT|CLUB|COLLECTIVE|HEALTH|CONSULT\w*|UK)\b')
for p in('register','notice'): x=[s for s in names[p] if not ORG.search(norm(s))]; print(p,'supplier names without a business word (check for private people)',len(x),'of',len(names[p]))
n=[r for r in R if r['part'].startswith('notice') and re.search('trafford council|star procurement|trafford borough',r['buyer'],re.I)]; ti=collections.defaultdict(set)
for r in n: ti[norm(re.search(r'Title: (.*)',r['text']).group(1))].add(r['part'])
print('Trafford/STAR notices',len(n),'different titles',len(ti),'titles on both sites',sum(len(v)==2 for v in ti.values()),'by year',dict(sorted(collections.Counter(r['year'] for r in n).items())),'with a winner',sum(bool(r['suppliers']) for r in n),'winners many (>5)',sum(len(r['suppliers'])>5 for r in n))
pn=re.compile(r'\b(Mr|Mrs|Ms|Miss|Dr)\.? [A-Z][a-z]+'); print('notice texts with a titled person name',sum(bool(pn.search(r['text'])) for r in R if r['part'].startswith('notice')))
