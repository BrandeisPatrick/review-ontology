"""Integer coverage of the narrow opportunity recipes, never an allocation file."""
from collections import Counter, defaultdict
from math import isclose

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from positions import QUOTAS, LINKS, require


def link_capacity(patterns):
    """Match one organization per linked place with practice and other uses absent."""
    firms = {kind:{n for n,opts in patterns.items() if ('hidden',(kind,)) in opts}
             for kind in LINKS}
    two,long = firms['two'],firms['longer']
    cut = min(95,len(two | long),len(two)+30,len(long)+65)
    owners = {}
    def reserve(kind,visited):
        for firm in sorted(firms[kind]):
            if firm in visited:
                continue
            visited.add(firm)
            if firm not in owners or reserve(owners[firm],visited):
                owners[firm] = kind
                return True
        return False
    for kind in sorted(LINKS):
        for _ in range(QUOTAS['hidden',kind]):
            reserve(kind,set())
    require(cut == len(owners))
    return cut


def value(key):
    side,kinds = key
    require(side in ('practice','hidden') and 1<=len(kinds)<=(1 if side=='practice' else 2))
    count = Counter((side,k) for k in kinds)
    require(count.keys()<=QUOTAS.keys())
    return tuple(count[q] for q in QUOTAS) + (int(side=='hidden' and not LINKS.isdisjoint(kinds)),)


def solve(patterns):
    """Group firms only by the full set of allowed packages. Check integral expansion."""
    capacity = link_capacity(patterns)
    minimum = 50 if capacity >= 50 else 0
    if not patterns:
        return (0,0,0,())
    groups = defaultdict(list)
    for firm, choices in patterns.items():
        require(bool(choices))
        groups[tuple(sorted(choices))].append(firm)
    # One integer variable per group and package. An organization can occupy
    # only one variable, including when its package contains two uses.
    columns = [(i,choice) for i,profile in enumerate(groups) for choice in profile]
    quota = np.array(list(QUOTAS.values()),dtype=float)
    sizes = np.array([len(batch) for batch in groups.values()],dtype=float)
    costs = np.array([-len(choice[1]) for _,choice in columns],dtype=float)
    a = np.zeros((len(QUOTAS)+1+len(groups),len(columns)))
    for j,(i,choice) in enumerate(columns):
        a[:len(QUOTAS)+1,j] = value(choice)
        a[len(QUOTAS)+1+i,j] = 1
    lower = np.zeros(a.shape[0])
    lower[len(QUOTAS)] = minimum
    upper = np.concatenate((quota,[95.],sizes))
    upper_vars = np.array([sizes[i] for i,choice in columns])
    out = milp(costs,integrality=1,bounds=Bounds(0,upper_vars),
               constraints=LinearConstraint(a,lower,upper),
               options={'mip_rel_gap':0.0,'time_limit':120.,'disp':False})
    require(out.success and out.status==0 and out.x is not None)
    counts = [round(x) for x in out.x]
    require(all(0<=n<=m and isclose(n,x,abs_tol=1e-6,rel_tol=0)
                for n,m,x in zip(counts,upper_vars,out.x,strict=True)))
    groups_left = [v.copy() for v in groups.values()]
    totals = Counter()
    selected, claimed, linked = [], set(), set()
    for (index,key),number in zip(columns,counts,strict=True):
        side,kinds = key
        for _ in range(number):
            require(bool(groups_left[index]))
            firm = groups_left[index].pop()
            require(firm not in claimed)
            claimed.add(firm)
            for kind,rows in zip(kinds,patterns[firm][key],strict=True):
                selected.append((side,kind,rows))
                totals[side,kind] += 1
                if side == 'hidden' and kind in LINKS:
                    linked.add(firm)
    n = len(selected)
    require(totals.keys()<=QUOTAS.keys() and all(totals[k]<=v for k,v in QUOTAS.items()))
    require(minimum<=len(linked)<=capacity)
    require(abs(out.fun+n)<1e-6 and abs(out.mip_dual_bound+n)<1e-6
            and abs(out.mip_gap)<1e-7)
    return n,capacity,minimum,tuple(selected)
