"""Dry-run source skeleton. Invented fields only. No prompts or real identifiers."""
from hashlib import sha256
from isolate import OPS, require, run
from admission import precheck, references, reconcile
from summary import summarize


def invented(n):
    rows=[]
    keys=[]
    def add(src,t):
        rows.append(dict(source=src,text=t,practice=i<n//2,firm=i+1,flags=0))
        keys.append(dict(company_numbers=[str(i+1)]))
    for i in range(n):
        nm=f'Vector {i+1} Limited'
        add('company_register','Company record\nName: '+nm+'\nFormed on: 1992-03-24')
        add('contracts_register',f'Contracts register entry\nContract: Item {i+1} contracts\n'
            f'Start date: 2020-08-29\nSupplier: {nm}\n'
            f'Description: Replacement of units within block Alpha {i+1} and extra parts.')
        add('contracts_finder',f'Public notice\nTitle: Service area {i+1}\nPublished: 2020-04-30\n'
            f'Description: The initial contract period is 32 months for group {i+1} operating the system.\n'
            f'Awarded to: {nm}, X')
        for year in range(2020,2023 if i%2 else 2022):
            add('payments',f'Payments summary, financial year {year}-{str(year+1)[-2:]}\n'
                f'Supplier: {nm}\nTotal paid: GBP {year*11}.11 on 3 lines, 2 invoice numbers')
    return rows,keys


def exercise(writer,validator,n=12):
    rows,keys=invented(n)
    values=run('writer',writer,sha256(writer).hexdigest(),dict(rows=rows))
    pre=precheck(rows,values)
    outputs=run('validator',validator,sha256(validator).hexdigest(),dict(rows=rows,claims=pre[2]))
    eligible,history,details=reconcile(rows,values,pre,outputs,references(rows,keys))
    require(len(history)==len(values))
    coverage=summarize(rows,eligible)
    return dict(n=len(rows),details=details,coverage=coverage)
