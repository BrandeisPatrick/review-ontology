"""Invented end-to-end checks for all eight private request formats."""
from hashlib import sha256

from fields_only import projection, restricted, require
from prior_inputs import OPS
from wording import candidates, combine, resolutions


def examples():
    rows=[]
    claims=[]
    bindings={}
    for i,op in enumerate(sorted(OPS)):
        firm='Unit '+str(i)+' Limited'
        contract=op.startswith('supplier_') and i%2==0
        primary=f'Classification {i//2}'
        code='contracts_register' if contract else 'contracts_finder'
        body=(f'Contract: Stub {i}\nStart date: 10/10/2023\nCategory: {primary}\n'
              f'Department: Sector {i}\nAgreement type: Package\nSupplier: {firm}' if contract else
              f'Title: Stub {i}\nPublished: 2023-10-10\nSubject: {primary}\n'
              f'Procedure: Policy {i}\nAwarded to: {firm}, A')
        ids=[len(rows)]
        rows.append(dict(source=code,text=body,practice=i%2==0,flags=0,firm=i+1))
        args={}
        if op in ('supplier_date','supplier_pair'):
            ids.append(len(rows))
            rows.append(dict(source='company_register',text=f'Name: {firm}',
                             practice=i%2==0,flags=0,firm=i+1))
        if op in ('supplier_pair','supplier_total','supplier_spend'):
            args['year']='2020-21'
            if op=='supplier_total':
                args['other']='2021-22'
            for y in args.values():
                ids.append(len(rows))
                rows.append(dict(source='payments',
                                 text=f'Payments, financial year {y}\nSupplier: {firm}',
                                 practice=i%2==0,flags=0,firm=i+1))
        if op in ('term','named','expansion','continuation'):
            args['cue']={'named':'Park','expansion':'ABC'}.get(op,'component')
            value='Foxtrot Echo'
        elif op=='supplier_date':
            value='1996-05-11'
        elif op=='supplier_pair':
            value=['1996-05-11',55045]
        else:
            value=55045
        bindings[i]=dict(args=args,answer=value,origin=[0,i])
        claims.append(dict(op=op,refs=ids,small=i%2==0))
    return rows,claims,bindings


def synthetic(a,b):
    rows,claims,values=examples()
    pos,all_rows=projection(rows)
    small_pos,small=projection(rows,True)
    offers=restricted(a,sha256(a).hexdigest(),all_rows)
    patterns,proposed=candidates(offers,pos)
    def verification(view,idx):
        return resolutions(restricted(b,sha256(b).hexdigest(),view),idx)
    big=verification(all_rows,pos)
    sub=verification(small,small_pos)
    checked,checks,counts=combine(rows,claims,values,all_rows,pos,patterns,proposed,big,sub)
    require(counts['scope_variants']==dict.fromkeys(OPS,1))
    require(any(c['context'] for c in checked) and any(c['extra'] for c in checked))
    require(not any(c['decision']!='ok' for c in checks))
    require(counts['accepted_both']>=4)
    return counts
