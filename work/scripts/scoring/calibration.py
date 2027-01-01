"""One prespecified synthetic pair. No automatic execution or data access.

See plan/scorer-check.md. Only the separate one-attempt controller may run
the formal draws. All probabilities here are prespecified integer counts.
"""
from collections import Counter
from fractions import Fraction as F
from math import sqrt

import numpy as np

from comparison import DRAWS, Row, against_control, comparison_id


TICKETS = ((3969,12062,3969), (1869,10262,7869))
SEED = 20261228000000
OUTER = 1000
IDS = tuple(f'q{i:03d}' for i in range(200))
ROSTER = {q:f'g{i//2:02d}' for i,q in enumerate(IDS)}
PAIR = dict(graph='synthetic-graph',control='fixed-control',builds=3,metric='accuracy')
LABELS = ('better','worse','no big gain','cannot tell')


def require(condition):
    if not condition:
        raise ValueError('inconsistent calibration input or calculation')


def seeds(s, i):
    require(type(s) is int and s in (0,1) and type(i) is int and 0<=i<OUTER)
    base = SEED + 2*(OUTER*s+i)
    return base, base+1


def schedule():
    """Freeze parameters before any generation. Does not draw outcomes."""
    require(DRAWS == 10_000 and OUTER == 1000 and len(ROSTER)==200
            and Counter(ROSTER.values())==Counter({f'g{n:02d}':2 for n in range(100)}))
    for s,(minus,ties,plus) in enumerate(TICKETS):
        mean = F(2*(plus-minus),60_000)
        require(minus+ties+plus==20_000 and mean==F(s,5))
        require(F(plus+minus,45_000)-mean**2==F('0.1764'))
    entries = []
    for s in (0,1):
        for i in range(OUTER):
            gen, boot = seeds(s,i)
            entries.append((s,i,gen,boot,comparison_id(ROSTER,**PAIR,seed=boot)))
    return entries


def _make_rows(s, rng):
    minus,ties,_ = TICKETS[s]
    tickets = rng.integers(0,20_000,size=(100,2),dtype=np.int64)
    copies = rng.integers(0,4,size=100,dtype=np.int64)==0
    tickets[copies,1] = tickets[copies,0]
    tickets = tickets.ravel()
    tie_hits = rng.integers(1,3,size=200,dtype=np.int64)
    base = np.where(tickets < minus,1,np.where(tickets < minus+ties,tie_hits,2))
    fixed = np.where(tickets < minus,3,np.where(tickets < minus+ties,tie_hits,0))
    signs = rng.integers(0,2,size=3,dtype=np.int64)*2-1
    builds = np.tile(base,(3,1))
    for j,sign in enumerate(signs):
        positions = rng.choice(200,size=12,replace=False,shuffle=True)
        require(len(set(positions.tolist())) == 12)
        builds[j,positions] += sign
        require(int(builds[j].sum()-base.sum())==12*int(sign))
    rows = [Row(q,tuple(hits),ctrl) for q,hits,ctrl in
            zip(IDS,builds.T.tolist(),fixed.tolist(),strict=True)]
    return rows


def check_resamples(rows, indices, observed):
    """Check the actual draw matrix without generating another sample."""
    require(indices.shape==(10_000,100) and not indices.flags.writeable
            and indices.min()>=0 and indices.max()<100)
    by_id = {r.item:sum(r.graph_hits)-3*r.control_hits for r in rows}
    require(len(by_id)==len(rows)==200)
    # Each group has exactly two consecutive positions. Each draw therefore
    # has exactly 1,800 single-attempt units, including repeated groups.
    groups = np.array([by_id[f'q{2*i:03d}']+by_id[f'q{2*i+1:03d}'] for i in range(100)],
                      dtype=np.int64)
    totals = groups[indices].sum(axis=1)
    n = len(totals)
    # |T| <= 1,800 and n = 10,000 make both reductions safe in int64.
    # Convert to Python integers before multiplication and squaring.
    first,second = int(totals.sum()), int((totals*totals).sum())
    require(observed==F(n*second-first*first,n*(n-1)*1800**2))


def draw(entry):
    s,i,gen,boot,digest = entry
    require((gen,boot)==seeds(s,i) and digest==comparison_id(ROSTER,**PAIR,seed=boot))
    rows = _make_rows(s,np.random.Generator(np.random.PCG64(gen)))
    checks = []

    def inspect(indices, observed):
        check_resamples(rows,indices,observed)
        checks.append(True)

    est = against_control(rows,ROSTER,**PAIR,seed=boot,expected_id=digest,audit_resamples=inspect)
    require(checks==[True])
    # Independent exact checks of the observed gap and build contribution.
    hits = [sum(r.graph_hits[j] for r in rows) for j in range(3)]
    require(est.gap==F(sum(hits)-3*sum(r.control_hits for r in rows),1800))
    squares = sum((a-b)**2 for a,b in ((hits[0],hits[1]),(hits[1],hits[2]),(hits[0],hits[2])))
    require(est.build_variance==F(squares,18*600**2))
    return {'scenario':s,'index':i,'manifest':digest,'gap':str(est.gap),
            'group':str(est.group_variance),'build':str(est.build_variance),
            'verdict':est.verdict(family='control')}


def _uncertainty(k):
    p,z = k/OUTER,1.96
    den = 1 + z*z/OUTER
    middle = (p+z*z/(2*OUTER))/den
    radius = z*sqrt(p*(1-p)/OUTER+z*z/(4*OUTER**2))/den
    return {'rate':p,'mcse':sqrt(p*(1-p)/OUTER),
            'wilson95':[max(0.0,middle-radius),min(1.0,middle+radius)]}


def summary(entries, results):
    """Validate complete ordered attempts. No random draws on this path."""
    require(len(entries)==len(results)==2*OUTER)
    totals = [Counter(),Counter()]
    for k,(entry,result) in enumerate(zip(entries,results,strict=True)):
        s,i,gen,boot,digest = entry
        require((s,i)==divmod(k,OUTER) and (gen,boot)==seeds(s,i)
                and digest==comparison_id(ROSTER,**PAIR,seed=boot))
        require((result['scenario'],result['index'],result['manifest'])==(s,i,digest))
        label = result['verdict']
        require(label in LABELS)
        # Independent interval arithmetic on the recorded fractions only.
        gap = F(result['gap'])
        group,build = F(result['group']),F(result['build'])
        require(-1<=gap<=1 and group>=0 and build>=0)
        var = group+build
        limit = F(272,100)**2*var
        if gap>=F(1,20) and gap*gap>limit:
            expected = 'better'
        elif gap<=-F(1,20) and gap*gap>limit:
            expected = 'worse'
        elif gap<F(1,20) and (F(1,10)-gap)**2>F(1645,1000)**2*var:
            expected = 'no big gain'
        else:
            expected = 'cannot tell'
        require(label==expected)
        totals[s][label] += 1
    return [{'lead':s/5, 'draws':OUTER, 'counts':{k:t[k] for k in LABELS},
             'better':_uncertainty(t['better']),
             'threshold_met':t['better']<=10 if s==0 else t['better']>=950}
            for s,t in enumerate(totals)]
