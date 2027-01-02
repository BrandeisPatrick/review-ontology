"""Prospective maximum count. Simultaneous firm, row and slot constraints."""
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_array

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'preparation'))
from positions import LINKS, QUOTAS, require

CATEGORY={'formed':'field','paid':'field','passage':'prose','supplier_date':'two',
          'supplier_spend':'two','supplier_pair':'longer','supplier_total':'longer',
          'fiscal_total':'collection','absent_year':'missing',
          'term':'prose','age':'two',
          'continuation':'prose','expansion':'prose','named':'prose'}


def optimize(rows, claims, *, minimize_age=False):
    """One binary variable per distinct bundle of resources, at either eligible size."""
    # New diagnostic only. 66 exceeds all hidden two-record slots. 6000
    # exceeds 81*66+65, the largest combined penalty under the quotas.
    # Even one extra slot dominates all reductions in calendar joins.
    scale=6000 if minimize_age else 1
    def penalty(side,i):
        return (66+int(side=='hidden') if minimize_age and claims[i]['op']=='age' else 0)
    offers={}
    firms=defaultdict(set)
    for i,c in enumerate(claims):
        f=rows[c['refs'][0]]['firm']
        k=CATEGORY[c['op']]
        require(f and all(rows[j]['firm']==f and rows[j]['flags']==0 for j in c['refs']))
        require(type(c['small']) is bool)
        if k in LINKS:
            firms[k].add(f)
        # A proposed absence uses a firm target, never a proven fact. Give
        # every year for the same firm one common reservation token.
        units=(-f,) if k=='missing' else tuple(sorted(c['refs']))
        for side in ('practice','hidden') if c['small'] else ('hidden',):
            offers.setdefault((side,k,f,units,penalty(side,i)),i)
    t,l=firms['two'],firms['longer']
    linked_bound=min(len(t|l),len(t)+30,len(l)+65,95)
    floor=50 if linked_bound>=50 else 0
    if not offers:
        return (),floor,0,linked_bound
    # Each firm has one active side. Allocate a separate indicator for
    # whether at least one hidden link is covered. No practice use ceiling
    # other than the total number of practice slots and unique evidence.
    variables=[]
    costs=[]
    def var(name,cost=0):
        col=len(costs)
        variables.append(name)
        costs.append(cost)
        return col
    split={}
    linked={}
    by_firm=defaultdict(list)
    by_quota=defaultdict(list)
    by_resource=defaultdict(list)
    for (s,k,f,tokens,debit),i in offers.items():
        if f not in split:
            split[f]=var(None)
        if f not in linked and f in (t|l):
            linked[f]=var(None)
        x=var((s,i),-scale+debit)
        by_firm[f,s].append(x)
        if s=='hidden' and k in LINKS:
            by_firm[f,'link'].append(x)
        by_quota[s,k].append(x)
        for token in tokens:
            by_resource[token].append(x)

    indices=[]
    values=[]
    lower=[]
    upper=[]
    def add(cols,high,other=(),lo=-np.inf):
        for j in cols:
            indices.append((len(upper),j))
            values.append(1.)
        for j,m in other:
            indices.append((len(upper),j))
            values.append(float(m))
        lower.append(lo)
        upper.append(high)
    for group,cap in QUOTAS.items():
        add(by_quota[group],cap)
    for f,marker in split.items():
        a=by_firm[f,'practice']
        add(a,0,[(marker,-min(60,len(a)))])
        add(by_firm[f,'hidden'],2,[(marker,2)])
        if f in linked:
            add(by_firm[f,'link'],0,[(linked[f],-2)])
            add(by_firm[f,'link'],2,[(linked[f],-1)],0)
    add(linked.values(),linked_bound,lo=floor)
    for group in by_resource.values():
        if len(group)>1:
            add(group,1)
    row,col=zip(*indices,strict=True)
    matrix=coo_array((values,(row,col)),shape=(len(lower),len(variables))).tocsc()
    res=milp(costs,integrality=1,bounds=Bounds(0,1),
             constraints=LinearConstraint(matrix,lower,upper),
             options={'time_limit':180.,'mip_rel_gap':0.,'disp':False})
    require(res.success and res.status==0 and res.x is not None)
    require(np.all(np.minimum(np.abs(res.x),np.abs(res.x-1))<1e-6))
    chosen=tuple(v for v,x in zip(variables,res.x,strict=True) if x>.5 and v is not None)
    value=sum(scale-penalty(s,i) for s,i in chosen)
    require(abs(value+res.fun)<1e-6 and abs(value+res.mip_dual_bound)<1e-6
            and abs(res.mip_gap)<1e-7)
    return chosen,floor,len(chosen),linked_bound
