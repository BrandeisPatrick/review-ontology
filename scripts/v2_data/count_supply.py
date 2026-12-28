"""How many separate suppliers can carry a question that links records? Main set = size M without the sister firms of the slavery register.
Usage: python -I count_supply.py <corpus_dir>   No model is called."""
import json,re,sys,collections
D=sys.argv[1].rstrip('/')+'/'; M=set(json.load(open(D+'size_ids.json'))['M']); P=collections.defaultdict(set); n=tok=0
for l in open(D+'records.jsonl'):
    r=json.loads(l)
    if r['id'] not in M or r['part']=='slavery_sister': continue
    n+=1; tok+=r['tok']
    for c in r['hidden_numbers']: P['notice' if r['part'].startswith('notice') else r['part']].add(c)
start=P['register']|P['notice']; goal=('ledger','company','payrep')
print('records',n,'tokens',tok)
print('matched suppliers with a contract or a notice, and with payments, a company record or a payment report:',len(start&(P['ledger']|P['company']|P['payrep'])))
print('... and with all three of those:',sum(all(c in P[k] for k in goal) for c in start))
print('... with a notice, a contract and payments:',len(P['notice']&P['register']&P['ledger']))
print('... able to carry a question on three or more records (either of the two lines above):',len({c for c in start if all(c in P[k] for k in goal)}|(P['notice']&P['register']&P['ledger'])))
