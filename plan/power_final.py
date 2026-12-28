"""Chance that the planned decision rules give the right verdict. Pure simulation, no model, no data.
K ready-made ontologies + baselines share the same questions; each arm has B independent mappings ('builds'); each question is asked
once per build. Pooled build variance, pooled degrees of freedom. TIE = the 90% range of EVERY pair of ready-made ontologies lies inside
+-margin. LEAD = one named ontology's Holm-corrected range against each other ready-made one excludes 0. sd_b 0.1/0.2/0.35 on the logit
scale is about 2/4/7 points of build luck at 65% right."""
import numpy as np, itertools
from concurrent.futures import ProcessPoolExecutor
from scipy.stats import t as T
from power import calib
ARMS=6
def one(a):
    n,B,K,gap,sb,base,seed=a; r=np.random.default_rng(seed); S=1200; sq,sqa=1.7,.9
    z=r.standard_normal(200000); sd=np.sqrt(sq**2+sqa**2+sb**2); m0,m1=calib(base,sd,z),calib(base+gap,sd,z)
    q=r.normal(0,sq,(S,n,1)); acc=[]; bv=[]
    for k in range(ARMS):
        y=(r.random((S,n,B))<1/(1+np.exp(-((m1 if k==0 else m0)+q+r.normal(0,sqa,(S,n,1))+r.normal(0,sb,(S,1,B)))))).astype(np.float32)
        acc.append(y.mean(2)); bv.append(y.mean(1).var(1,ddof=1)-y.var(2,ddof=1).mean(1)/n)
    pv=np.clip(np.mean(bv,0),0,None); df=ARMS*(B-1); tie={.075:np.ones(S,bool),.10:np.ones(S,bool)}; lead=np.ones(S,bool); half=[]
    for i,j in itertools.combinations(range(K),2):
        d=acc[i]-acc[j]; m=d.mean(1); se=np.sqrt(d.var(1,ddof=1)/n+2*pv/B); half.append(T.ppf(.975,df)*se.mean())
        for M in tie: tie[M]&=(np.abs(m)+T.ppf(.95,df)*se<M)
        if i==0: lead&=(m-T.ppf(1-.025/(K*(K-1)/2),df)*se>0)
    return n,B,K,gap,sb,100*np.mean(half),tie[.075].mean(),tie[.10].mean(),lead.mean()
if __name__=='__main__':
    g=[(n,B,K,gap,sb,.65) for K in (3,) for n in (160,200,240) for B in (3,4,5,6) for sb in (.1,.2) for gap in (0,.10,.12)]
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(one,[x+(i,) for i,x in enumerate(g)]))
    print('K quest builds sd_b runs/arm | 95% half-width | P(tie 7.5) P(tie 10) if truly equal | P(lead) if one is +10, +12')
    D={r[:5]:r for r in R}
    for K in (3,):
      for n in (160,200,240):
        for B in (3,4,5,6):
          for sb in (.1,.2):
            a,b,c=(D[(n,B,K,x,sb)] for x in (0,.10,.12)); print(f"{K} {n} {B} {sb} {n*B:5} | {a[5]:.1f} | {a[6]:.2f} {a[7]:.2f} | {b[8]:.2f} {c[8]:.2f}")
