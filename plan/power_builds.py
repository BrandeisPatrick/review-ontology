"""Sample size when each ontology is mapped B separate times (a 'build') and every question is asked once per build.
A build can be lucky or unlucky (sd_b, logit scale; 0.2 is about 4 points, 0.35 about 7 points near 65%).
Analysis simulated: paired difference per question + build variance pooled over all graph arms (K arms).
SE^2 = var(question differences)/n + 2*pooled_build_var/B  (the first term already holds some build noise: slightly cautious).
Pure simulation; no model and no data."""
import numpy as np, csv, sys
from concurrent.futures import ProcessPoolExecutor
from power import calib
from scipy.stats import t as T
def one(a):
    n,B,K,d,sq,sqa,sb,base,seed=a; r=np.random.default_rng(seed); S=1500
    z=r.standard_normal(200000); sd=np.sqrt(sq**2+sqa**2+sb**2)
    m0,m1=calib(base,sd,z),calib(base+d,sd,z)
    q=r.normal(0,sq,(S,n,1)); acc=[]; bv=[]
    for k in range(K):
        eta=(m1 if k==1 else m0)+q+r.normal(0,sqa,(S,n,1))+r.normal(0,sb,(S,1,B))
        p=1/(1+np.exp(-eta)); y=(r.random((S,n,B))<p).astype(np.float32); acc.append(y.mean(2))
        bm=y.mean(1); within=(y.var(2,ddof=1)).mean(1)/n   # sampling noise of one build mean given the questions
        bv.append(bm.var(1,ddof=1)-within)
    pooled=np.clip(np.mean(bv,0),0,None); df=K*(B-1)
    diff=acc[1]-acc[0]; m=diff.mean(1); se=np.sqrt(diff.var(1,ddof=1)/n+2*pooled/B)
    c95,c90,cH=T.ppf(.975,df),T.ppf(.95,df),T.ppf(1-.025/6,df)
    o=dict(questions=n,builds=B,sd_build=sb,true_diff=d,half95=100*(c95*se).mean(),detect=(abs(m/se)>c95).mean(),detect_6tests=(abs(m/se)>cH).mean())
    for M in (.075,.10): o[f'same_within_{M}']=((m-c90*se>-M)&(m+c90*se<M)).mean()
    return o
if __name__=='__main__':
    g=[(n,B,5,d,1.7,.9,sb,.65) for n in (120,160,200,240,300) for B in (2,3,4) for sb in (.1,.2,.35) for d in (0,.10,.15)]
    with ProcessPoolExecutor(4) as ex: rows=list(ex.map(one,[x+(i,) for i,x in enumerate(g)]))
    w=csv.DictWriter(open('power_builds.csv','w'),rows[0].keys()); w.writeheader(); w.writerows(rows)
    print('quest builds sd_b | half95 | detect10 (6 tests) detect15 | same<7.5 same<10')
    for n in (120,160,200,240,300):
      for B in (2,3,4):
        for sb in (.1,.2,.35):
          s={r['true_diff']:r for r in rows if r['questions']==n and r['builds']==B and r['sd_build']==sb}
          print(f"{n:4} {B} {sb:4} | {s[0]['half95']:.1f} | {s[.1]['detect']:.2f} ({s[.1]['detect_6tests']:.2f}) {s[.15]['detect']:.2f} | {s[0]['same_within_0.075']:.2f} {s[0]['same_within_0.1']:.2f}")
