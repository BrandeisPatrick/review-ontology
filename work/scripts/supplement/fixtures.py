"""Invented feeds for restricted programs. No test questions."""
from hashlib import sha256

from channels import restricted
from pool import prepare, check, joint, require


def samples(n):
    rows=[]
    keys=[]
    for i in range(1,n+1):
        def add(source,text):
            rows.append(dict(source=source,text=text,firm=i,flags=0,practice=i%2==1))
            keys.append(dict(company_numbers=[str(i)]))
        company=f'Sample {i} Limited'
        add('company_register',f'Company record\nName: {company}\nFormed on: 2011-05-12')
        add('payments',f'Payments summary, financial year 2022-23\nSupplier: {company}\n'
            'Total paid: GBP 550.45 on 4 lines, 4 invoice numbers\n'
            'By month: 2022-12 550.50; 2022-04 -0.05')
        add('contracts_finder',f'Title: Area {i} upgrade\nPublished: 2018-04-15\n'
            f'Awarded to: {company}, A\nDescription: The unit requires third fourth for a delivery in Alpha.')
    return rows,keys


def synthetic(a,b,n=10):
    rows,keys=samples(n)
    groups=[['third fourth','fifth','sixth']]
    labels=['component']
    drafts=restricted('writer',a,sha256(a).hexdigest(),rows,labels,groups)
    pre=prepare(rows,drafts,set(),labels)
    res=restricted('validator',b,sha256(b).hexdigest(),rows,labels,groups,pre[2])
    valid,audits,info=check(rows,keys,drafts,pre,res)
    # One ordinal in the large fixture equals the elapsed month count.
    # The writer suppresses that self-revealing pair by design.
    require(len(drafts)==len(audits)==len(valid)==2*n-int(n>=139))
    require(not any(c['op']=='age' and rows[c['refs'][0]]['firm']==139 for c in drafts))
    require({x['op'] for x in valid}=={'term','age'})
    require(all(x['answer']==(['2022-12',139] if x['op']=='age' else 'third fourth')
                for x in drafts))
    fit=joint(rows,[],valid)
    return info,fit
