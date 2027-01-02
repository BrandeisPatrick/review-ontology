"""Fictional cases. No business requests, roster, private keys or calls."""
from field_gate import require, compare
from evidence import challenge, overview


def example():
    primary='Invented Rill Ltd'
    rows=[]
    keys=[]
    def row(src,body,small=True):
        rows.append(dict(text=body,source=src,flags=0,firm=1,practice=small))
        keys.append(dict(company_numbers=['x']))
    row('company_register','Company record\nName: Invented Rill Limited\nFormed on: 1/3/2019')
    row('contracts_register','Contracts register entry, Trafford Council, 2024\n'
        'Supplier: The Invented Rill Ltd\nStart date: 1/9/2024')
    row('payments','Payments summary, Trafford Council, financial year 2023-24\nSupplier: '+primary+
        '\nTotal paid: GBP 1.02 on 3 lines, 1 invoice numbers\n'
        'By month: 2024-03 0.53; 2023-05 0.51; 2023-04 -0.02')
    row('payments','Payments summary, Trafford Council, financial year 2024/25\nSupplier: '+primary+
        '\nTotal paid: GBP -0.07 on 1 lines, 1 invoice numbers\nBy month: 2024-11 -0.07',False)
    row('contracts_finder','Public notice, Contracts Finder\nAwarded to: '+primary+
        ', Invented locality. Award date 2023-12-31\nPublished: 2024-06-06')
    firms={'x':dict(current='Invented Rill Limited',earlier=[],aliases=[primary])}
    claims=[]
    def add(op,refs,value,year=None):
        periods=sorted(['2023-24' for j in refs if j==2]+['2024-25' for j in refs if j==3]+
                       (['2023-24'] if year else []))
        claims.append(dict(periods=[periods.copy() for _ in range(3)],op=op,refs=refs,value=value,year=year,origin=[0,len(claims)],
                           small=all(rows[j]['practice'] for j in refs)))
    add('formed',[0],'2019-03-01')
    add('paid',[2],102)
    add('supplier_date',[1,0],'2019-03-01')
    add('supplier_spend',[1,2],102)
    add('supplier_pair',[1,0,2],['2019-03-01',102])
    add('supplier_total',[1,2,3],95)
    add('fiscal_total',[2,3],95)
    add('age',[0,2],['2023-05',50])
    add('absent_year',[0],None,2023)
    for form in ('passage','named','term','expansion','continuation'):
        add(form,[4],None)
    return rows,keys,firms,claims


def synthetic(programs):
    rows,keys,firms,claims=example()
    fields,counts=compare(programs,rows)
    require(counts==dict(main=5,practice=4))
    checks,views=challenge(rows,keys,fields,firms,claims)
    require(len(checks)==14 and not any(x['all'] for x in checks))
    # Deliberately overlapping target year in a made-up absence is untouched.
    # Changing this fixture must not introduce a pre-seal absence search.
    claims[0]['value']='2019-03-02'
    firms['x']['aliases'].append('Fictitious secondary')
    rows[3]['text']+='\nAlso written: Fictitious secondary'
    fields[3]['also'].append('Fictitious secondary')
    claims[8]['year']=2026
    claims[8]['periods']=[['2026-27'] for _ in range(3)]
    checks,views=challenge(rows,keys,fields,firms,claims)
    require(checks[0]['all']==['value'] and checks[8]['all']==['open_period'])
    require('secondary_name' in checks[6]['all'])
    result=overview(rows,fields,claims,checks,views)
    require([v['retained'] for v in result['limits'].values()]==[13,11,10])
    require(result['mismatched']==1 and result['recomputed']==8)
    return len(checks)
