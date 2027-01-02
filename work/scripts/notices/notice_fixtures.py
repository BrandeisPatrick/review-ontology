"""Invented source rows for process separation. Retain counts only."""
from hashlib import sha256
from notice_view import restricted, require
from resources import prepare, review


def samples(n):
    rows=[]
    keys=[]
    for i in range(1,n+1):
        name=f'Vector {i} Limited'
        platform='contracts_finder' if i%2 else 'find_a_tender'
        body=(f'Title: Sector {i} renewals\nPublished: 2018-04-15\n'
              'Description: The work includes tasks listed in Alpha Beta Gamma (ABG).\n'
              'Under discussion is Alpha Park.\n'
              'The provision includes third fourth alongside the regular operations.\n'
              'Lot D: [masked]. Repairs at Beta Hub.\n'
              f'Awarded to: {name}, A')
        rows.append(dict(source=platform,text=body,firm=i,flags=0,practice=i%3!=0))
        keys.append(dict(company_numbers=[str(i)]))
    return rows,keys


def synthetic(a,b,n=10):
    rows,keys=samples(n)
    groups=[['third fourth','fifth','sixth']]
    labels=['component']
    drafts=restricted('writer',a,sha256(a).hexdigest(),rows,labels,groups)
    pre=prepare(rows,drafts,set(),labels)
    res=restricted('validator',b,sha256(b).hexdigest(),rows,labels,groups,pre[2])
    valid,audits,info=review(rows,keys,drafts,pre,res,set())
    require(len(drafts)==len(audits)==len(valid)==3*n)
    require(info['small']==3*(n-n//3) and not info['different'])
    truth={'named':'Alpha Park','expansion':'Alpha Beta Gamma','continuation':'third fourth'}
    require(info['retained']=={op:n for op in truth})
    require(all(x['answer']==truth[x['op']] for x in drafts))
    return info
