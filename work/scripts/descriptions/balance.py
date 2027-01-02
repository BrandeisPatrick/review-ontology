"""Test practice representativeness and title-free reach. No chosen roster."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'proposals')]
from fit import CATEGORY, LINKS, QUOTAS, require
from summary import describe
import check_balance


def balance(rows,claims):
    # There must be a full solution with 30 timelines, as established
    # previously. Optimize only over the compositions of those full fits.
    # D = |65*p - 16*h| = |81*p - 480| for h = 30 - p.
    # One unit of D dominates every possible count of title-free requests.
    offers={}
    for i,c in enumerate(claims):
        f=rows[c['refs'][0]]['firm']
        kind=CATEGORY[c['op']]
        require(f and all(rows[j]['firm']==f and rows[j]['flags']==0 for j in c['refs']))
        require(type(c['small']) is bool and type(c['described']) is bool)
        require(not c['described'] or c['op'] in ('supplier_date','supplier_spend','supplier_pair',
                              'supplier_total','term','continuation','named','expansion'))
        ids=(-f,) if kind=='missing' else tuple(sorted(c['refs']))
        for side in ('practice','hidden') if c['small'] else ('hidden',):
            offers.setdefault((side,kind,f,ids,c['op']=='age',c['described']),i)
    cols=[]
    costs=[]
    bounds=[]

    def var(name=None,cost=0,cap=1):
        n=len(costs)
        costs.append(cost)
        cols.append(name)
        bounds.append(cap)
        return n

    distance=var(cost=261,cap=816)
    side_flags={}
    link_flags={}
    use=defaultdict(list)
    fulfilled=defaultdict(list)
    contributions=defaultdict(list)
    ages=[]
    practice=[]
    for (s,k,f,tokens,age,desc),i in offers.items():
        if f not in side_flags:
            side_flags[f]=var()
        x=var((s,i),-int(desc))
        use[f,s].append(x)
        if s=='hidden' and k in LINKS:
            if f not in link_flags:
                link_flags[f]=var()
            use[f,'in_link'].append(x)
        fulfilled[s,k].append(x)
        for token in tokens:
            contributions[token].append(x)
        if age:
            ages.append(x)
            if s=='practice':
                practice.append(x)
    rr=[]
    cc=[]
    vv=[]
    low=[]
    high=[]

    def constrain(pairs,lower,upper):
        for j,value in pairs:
            rr.append(len(low))
            cc.append(j)
            vv.append(value)
        low.append(lower)
        high.append(upper)

    def ones(xs):
        return [(x,1) for x in xs]

    for group,cap in QUOTAS.items():
        constrain(ones(fulfilled[group]),cap,cap)
    for f,y in side_flags.items():
        p=use[f,'practice']
        if p:
            constrain(ones(p)+[(y,-min(len(p),60))],-np.inf,0)
        constrain(ones(use[f,'hidden'])+[(y,2)],0,2)
        if f in link_flags:
            entries=ones(use[f,'in_link'])
            z=link_flags[f]
            constrain(entries+[(z,-2)],-np.inf,0)
            constrain(entries+[(z,-1)],0,np.inf)
    for items in contributions.values():
        if len(items)>1:
            constrain(ones(items),0,1)
    constrain(ones(link_flags.values()),50,95)
    constrain(ones(ages),30,30)
    constrain([(j,81) for j in practice]+[(distance,-1)],-np.inf,480)
    constrain([(j,81) for j in practice]+[(distance,1)],480,np.inf)
    matrix=csc_matrix((vv,(rr,cc)),shape=(len(low),len(cols)),dtype=float)
    result=milp(costs,integrality=1,bounds=Bounds(0,bounds),
                constraints=LinearConstraint(matrix,low,high),
                options={'time_limit':180.,'mip_rel_gap':0.,'disp':False})
    require(result.success and result.status==0 and result.x is not None and result.mip_gap<1e-7)
    integral=np.rint(result.x)
    require(np.all(np.abs(integral-result.x)<1e-6) and np.all(integral>=0) and
            np.all(integral<=bounds) and np.all(matrix@integral>=low) and np.all(matrix@integral<=high))
    answer=tuple(col for col,count in zip(cols,integral,strict=True) if col is not None and count==1)
    require(len(answer)==260)
    p=sum(claims[i]['op']=='age' and s=='practice' for s,i in answer)
    h=sum(claims[i]['op']=='age' and s=='hidden' for s,i in answer)
    n=sum(claims[i]['described'] for s,i in answer)
    d=abs(65*p-16*h)
    require(d==integral[distance] and p+h==30 and 0<=n<=129)
    expected=261*d-n
    require(abs(result.fun-expected)<1e-6 and abs(result.mip_dual_bound-expected)<1e-6)
    require(check_balance.verify(rows,claims,answer,p,h,n) is True)
    return answer,p,h,n


def evaluate(rows,claims):
    answer,p,h,n=balance(rows,claims)
    def firms(kind):
        return {rows[c['refs'][0]]['firm'] for c in claims if CATEGORY[c['op']]==kind}
    t,l=firms('two'),firms('longer')
    limit=min(len(t|l),len(t)+30,len(l)+65,95)
    report=describe(rows,claims,answer,50,260,limit)
    require(report['witness_unverified_absences']==40 and report['witness_candidate_answers']==220)
    report.update(practice_timelines=p,hidden_timelines=h,imbalance_numerator=abs(65*p-16*h),
                  scope_count=n)
    for side in ('practice','hidden'):
        slate=[claims[i] for s,i in answer if s==side]
        subset=[q for q in slate if q['described']]
        details=report['witness'][side]
        details['scope_by_operation']=dict(Counter(q['op'] for q in subset))
        details['scope_by_source']=dict(Counter(rows[q['refs'][0]]['source'] for q in subset))
        details['scope']=len(subset)
        # Missing-year references mark a search target, not a contribution.
        support=[r for q in slate if q['op']!='absent_year' for r in q['refs']]
        require(len(set(support))==len(support)==(90 if side=='practice' else 315))
        details['contributing_rows']=len(support)
        details['scope_requiring_extra']=sum(q['extra'] for q in subset)
        details['scope_main_day_unique']=sum(q['day_only'] for q in subset)
        if side=='practice':
            details['scope_small_day_unique']=sum(q['small_day_only'] for q in subset)
            require(details['scope_small_day_unique']>=details['scope_main_day_unique'])
        details['scope_title_adjacent_pair']=sum(q['shared_pair'] for q in subset)
        details['context_only']=sum(q['context'] and not q['described'] for q in slate)
        details['starts']=sum(CATEGORY[q['op']] in LINKS|{'prose'} and q['op']!='age' for q in slate)
        details['two_record_discovery']=sum(q['op'] in ('supplier_date','supplier_spend') for q in slate)
        require(details['scope']+details['context_only']<=details['starts'])
    require(sum(info['starts'] for info in report['witness'].values())==129)
    require(sum(info['scope'] for info in report['witness'].values())==n)
    return report
