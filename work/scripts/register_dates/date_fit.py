"""Additional register fields. Extend service_scope/joint.py without changing that attempt."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'proposals'),str(HERE.parent/'service_scope')]

from fit import CATEGORY, LINKS, QUOTAS, require
import verify_dates

KINDS=CATEGORY|{'register_end':'field','register_gap':'missing'}

ELIGIBLE={'term','named','continuation','expansion','supplier_spend','supplier_total',
          'supplier_date','supplier_pair','register_end','register_gap'}


def optimize(rows,claims):
    # Positive profit for covering a slot outweighs ALL lower objectives.
    gap=261
    one=1041*gap
    fill=82*one
    unique={}
    providers=defaultdict(set)
    for n,c in enumerate(claims):
        require(c.keys()=={'op','refs','small','described'})
        k=KINDS[c['op']]
        f=rows[c['refs'][0]]['firm']
        require(f and all(rows[j]['firm']==f and rows[j]['flags']==0 for j in c['refs']))
        require(type(c['small']) is bool and c['small']==all(rows[j]['practice'] for j in c['refs']))
        require(type(c['described']) is bool and (not c['described'] or c['op'] in ELIGIBLE))
        if c['op'] in ('register_end','register_gap'):
            require(c['described'] and len(c['refs'])==1 and
                    rows[c['refs'][0]]['source']=='contracts_register')
        units=tuple(sorted(c['refs'])) if c['op']!='absent_year' else ()
        if k=='missing':
            units=(-f,)+units
        if k in LINKS:
            providers[k].add(f)
        for side in (('practice','hidden') if c['small'] else ('hidden',)):
            unique.setdefault((side,k,f,units,c['op']=='age',c['described']),n)
    a,b=providers['two'],providers['longer']
    cap=min(len(a|b),len(a)+30,len(b)+65,95)
    floor=50 if cap>=50 else 0
    if not unique:
        return (),floor,cap,(0,0,0,0)

    cost=[]
    upper=[]
    items={}
    def column(value=0,top=1):
        k=len(cost)
        cost.append(value)
        upper.append(top)
        return k
    split={}
    distinct={}
    by_group=defaultdict(list)
    by_firm=defaultdict(list)
    by_unit=defaultdict(list)
    imbalance={}
    for (s,k,f,ids,named,described),n in unique.items():
        if f not in split:
            split[f]=column()
        x=column(-fill+one*int(named)-int(described))
        items[x]=(s,n)
        by_group[s,k].append(x)
        by_firm[f,s].append(x)
        for cell in ids:
            by_unit[cell].append(x)
        if s=='hidden' and k in LINKS:
            if f not in distinct:
                distinct[f]=column()
            by_firm[f,'linked'].append(x)
        if named:
            imbalance[x]=65 if s=='practice' else -16

    values,rr,cc,lo,hi=[],[],[],[],[]
    def constrain(coeffs,left,right):
        for idx,num in coeffs.items():
            rr.append(len(lo))
            cc.append(idx)
            values.append(num)
        lo.append(left)
        hi.append(right)

    for key,limit in QUOTAS.items():
        constrain(dict.fromkeys(by_group[key],1),0,limit)
    for f,x in split.items():
        avail=by_firm[f,'practice']
        constrain(dict.fromkeys(avail,1)|{x:-min(60,len(avail))},-60,0)
        constrain(dict.fromkeys(by_firm[f,'hidden'],1)|{x:2},0,2)
        if f in distinct:
            marks=dict.fromkeys(by_firm[f,'linked'],1)
            constrain(marks|{distinct[f]:-1},0,1)
            constrain(marks|{distinct[f]:-2},-1,0)
    constrain(dict.fromkeys(distinct.values(),1),floor,cap)
    for columns in by_unit.values():
        if len(columns)>1:
            constrain(dict.fromkeys(columns,1),0,1)
    distance=column(gap,1040)
    for sign in (-1,1):
        constrain({k:sign*v for k,v in imbalance.items()}|{distance:-1},-2080,0)

    matrix=csc_matrix((values,(rr,cc)),shape=(len(lo),len(cost)),dtype=np.int64)
    res=milp(cost,integrality=1,bounds=Bounds(0,upper),
             constraints=LinearConstraint(matrix,lo,hi),
             options={'time_limit':180.,'mip_rel_gap':0.,'disp':False})
    require(res.success and res.status==0 and np.all(np.isfinite(res.x)))
    rounded=np.rint(res.x).astype(np.int64)
    require(np.all(np.abs(res.x-rounded)<1.e-6) and
            np.all((rounded>=0)&(rounded<=np.asarray(upper))))
    totals=matrix@rounded
    require(np.all(totals>=lo) and np.all(totals<=hi))
    chosen=tuple(pair for col,pair in items.items() if rounded[col])
    count=Counter(s for s,i in chosen if claims[i]['op']=='age')
    d=abs(count['practice']*65-count['hidden']*16)
    described=sum(claims[i]['described'] for s,i in chosen)
    objective=(len(chosen),sum(count.values()),d,described)
    exact=-fill*len(chosen)+one*sum(count.values())+gap*d-described
    require(d==rounded[distance] and sum(c*int(x) for c,x in zip(cost,rounded,strict=True))==exact)
    require(abs(res.fun-exact)<.001 and abs(res.mip_dual_bound-exact)<.001 and
            0<=res.mip_gap<1.e-6)
    return chosen,floor,cap,objective



def calculate(rows,claims,annotations):
    require(len(claims)==len(annotations))
    chosen,floor,cap,objective=optimize(rows,claims)
    require(verify_dates.verify(rows,claims,chosen,floor,cap,objective) is True)
    covered,age,d,service=objective
    witness={}
    for side in ('practice','hidden'):
        local=[i for s,i in chosen if s==side]
        firms=Counter(rows[claims[i]['refs'][0]]['firm'] for i in local)
        links={rows[claims[i]['refs'][0]]['firm'] for i in local if KINDS[claims[i]['op']] in LINKS}
        ops=Counter(claims[i]['op'] for i in local)
        end=[i for i in local if claims[i]['op']=='register_end']
        gap=[i for i in local if claims[i]['op']=='register_gap']
        possible=[i for i in local if claims[i]['described']]
        calendar=ops['age']
        named_leads=ops['absent_year']
        money=sum(ops[k] for k in ('supplier_spend','supplier_pair','supplier_total','paid','fiscal_total'))
        from_supplier=sum(ops[k] for k in ('supplier_spend','supplier_date','supplier_pair','supplier_total'))
        q=Counter(KINDS[claims[i]['op']] for i in local)
        for (s,k),limit in QUOTAS.items():
            if s==side:
                require(q[k]<=limit and (covered!=260 or q[k]==limit))
        witness[side]=dict(filled=len(local),firms=len(firms),linked_firms=len(links),
            quotas=dict(q),services=len(possible),discovery=from_supplier,named=calendar,
            monetary=money,missing_year=named_leads,payment_context=money+calendar+named_leads,
            earlier_described=len(possible)-len(end)-len(gap),
            shared_end_date=sum(annotations[i]['alias_date'] for i in end),
            field_dates=dict(Counter(annotations[i]['mode'] for i in end)),
            date_gap_leads=dict(Counter(annotations[i]['mode'] for i in gap)),
            new_service_dates=len(end),new_service_gap_leads=len(gap),
            quarter=sum(annotations[i]['quarter'] for i in possible),
            pair=sum(annotations[i]['pair'] for i in possible),
            overlap=sum(annotations[i]['overlap'] for i in possible),
            body=sum(annotations[i]['body'] for i in possible))
    require(sum(v['services'] for v in witness.values())==service)
    require(sum(v['named'] for v in witness.values())==age)
    origin={c['refs'][0] for c in claims if c['described']}
    require(service<=len(origin))
    return dict(candidates=len(claims),coverage=covered,full=covered==260 and floor==50,
                active_floor=floor,linked_capacity=cap,named=age,distance=d,
                services=service,resources=len(origin),witness=witness)


def compare_pools(rows,existing,properties,direct):
    require(len(existing)==len(properties))
    active=list(existing)
    annotations=list(properties)
    results={}
    previous=None
    for stage,role in (('date_only','register_end'),('with_leads','register_gap')):
        added=0
        for offer in direct:
            if offer['state']!='offer' or offer['claim']['op']!=role:
                continue
            active.append(offer['claim'])
            annotations.append(offer['attributes'])
            added+=1
        if added:
            previous=calculate(rows,active,annotations)
            if len(existing)==2201:
                require(previous['full'])
        results[stage]=dict(added=added,solved=added>0,current=previous)
    return results
