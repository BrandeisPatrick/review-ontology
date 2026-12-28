"""How many questions do we need? Pure simulation of paired right/wrong answers. No model, no data.
Each question has its own difficulty (sd_q), each question x arm its own shift (sd_qa): that is what "ontology X happens to
suit question Y" means. Repeats of one question are averaged first; the question is the unit. Bootstrap-free: paired t interval.
"""
import sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
def logit(p): return np.log(p/(1-p))
def calib(target, sd, z):  # intercept so that the average accuracy is target
    lo, hi = -8, 8
    for _ in range(50):
        m=(lo+hi)/2
        if (1/(1+np.exp(-(m+sd*z)))).mean()<target: lo=m
        else: hi=m
    return m
def one(args):
    n, reps, delta, sd_q, sd_qa, base, seed = args
    r=np.random.default_rng(seed); z=r.standard_normal(200000); sd=np.hypot(sd_q, sd_qa)
    a,b=calib(base,sd,z),calib(base+delta,sd,z); S=4000
    d=r.normal(0,sd_q,(S,n))
    pa=1/(1+np.exp(-(a+d+r.normal(0,sd_qa,(S,n))))); pb=1/(1+np.exp(-(b+d+r.normal(0,sd_qa,(S,n)))))
    diff=r.binomial(reps,pb)/reps-r.binomial(reps,pa)/reps
    m=diff.mean(1); se=diff.std(1,ddof=1)/np.sqrt(n)
    out=dict(n=n,reps=reps,delta=delta,sd_qa=sd_qa,base=base,half95=1.96*se.mean()*100)
    out['detect_p05']=(np.abs(m/se)>1.96).mean(); out['detect_bonf10']=(np.abs(m/se)>2.81).mean()
    for M in (.05,.075,.10): out[f'equiv_{M}']=((m-1.645*se>-M)&(m+1.645*se<M)).mean()
    return out
if __name__=='__main__':
    grid=[(n,3,d,1.7,q,.65,i) for i,(n,d,q) in enumerate((n,d,q) for n in (60,100,120,150,200,240,300,400) for d in (0,.05,.10,.15) for q in (.7,1.2))]
    with ProcessPoolExecutor(4) as ex: rows=list(ex.map(one,grid))
    k=list(rows[0]); print(','.join(k))
    for x in rows: print(','.join(f'{x[c]:.3g}' for c in k))
