"""How often would each verdict come out? Applies rules A, B, E and F of the plan as written; C and D are not simulated. Pure simulation: no model, no data.
Set-ups: 0 clean tables, 1 home-made, 2-4 ready-made. The truth is set by hand per scenario. 120 question types x 2.
Noise cases (standard deviations, guesses until the practice round): type = how differently question types react, build = luck of a build."""
import numpy as np
import sys
# T = effective number of question types. 120 = 20 in each of 6 families. 72 = the floor: 80 types spread unevenly
# (10,10,10,10,20,20) with equal family weight, 36/sum(1/n) = 72. Run: python3 power_rules.py 72
rng=np.random.default_rng(20261227); N=40000; T,m=(int(sys.argv[1]) if len(sys.argv)>1 else 120),2
ZH=2.394; Z90=1.645       # ZH: 95% range corrected for three comparisons (Bonferroni)
def var(B,st,sb,T=T): return st**2/T+.10**2/(T*m)+sb**2/B+.10**2/(T*B)+.16/(T*m*B)
def draw(true,B,st,sb): return np.array(true)/100+rng.normal(0,np.sqrt(var(B,st,sb)),(N,5))
def run(true,B,st,sb):
    x=draw(true,B,st,sb); y=draw(true,3,st,sb); se=np.sqrt(2*var(B,st,sb)); r=x[:,2:]; k=r.argmax(1); o=np.sort(r,1); i=np.arange(N)
    ahead=lambda d:(d>=.05)&(d-ZH*se>0)
    leads=ahead(o[:,2]-o[:,1]); worth=ahead(r-x[:,[0]]).any(1)
    pick=leads&ahead(o[:,2]-x[:,0]); spread=o[:,2]-o[:,0]; tie=(spread<.05)&(spread+Z90*se<.10)
    notw=((r-x[:,[0]]<.05)&(r-x[:,[0]]+Z90*se<.10)).all(1)
    ry=y[:,2:]; best=ry[i,k]; others=np.where(np.arange(3)==k[:,None],-9,ry).max(1)
    cp=pick&(best>others)&(best>y[:,0]); ct=tie&((ry.max(1)-ry.min(1))<.10); cw=worth&(best>y[:,0]); cn=notw&((ry-y[:,[0]])<.05).all(1)
    skip=leads&~pick&((o[:,2]-x[:,0]<.05)&(o[:,2]-x[:,0]+Z90*se<.10)); unproven=leads&~pick&~skip
    return [f"{v.mean():4.0%}" for v in (pick,cp,tie,ct,worth,cw,notw,cn,skip,unproven)]
S=[("three equal, +8 over clean",[60,64,68,68,68]),("three equal, no gain",[60,60,60,60,60]),("X +5 ahead",[60,64,70,65,65]),("X +7 ahead",[60,64,72,65,65]),("X +10 ahead",[60,64,75,65,65]),("X +10 on rivals, +7 on clean",[60,57,67,57,57])]
print("Each pair: chance of the verdict / chance that the second model also confirms it")
print("builds noise  | truth                      | range | pick X    | hardly matters | worth it  | not worth it | X leads, skip | X leads, unproven")
for B in (5,8):
    for lab,st,sb in (("good",.10,.03),("middle",.15,.03),("bad",.20,.05)):
        for n,t in S:
            p=run(t,B,st,sb); print(f"{B}      {lab:6} | {n:26} | {196*np.sqrt(2*var(B,st,sb)):4.1f}  | {p[0]}/{p[1]} | {p[2]}/{p[3]}      | {p[4]}/{p[5]} | {p[6]}/{p[7]}     | {p[8]}  | {p[9]}")
for lab,st,sb in (("good",.10,.03),("middle",.15,.03),("bad",.20,.05)): print("one family (20 types), 5 builds,",lab,"range +-",round(196*np.sqrt(2*var(5,st,sb,20)),1))

# rule E: one family of 20 types; chance that at least one of six families shows a false "likely pick" when nothing differs
for lab,st,sb in (("good",.10,.03),("middle",.15,.03),("bad",.20,.05)):
    v=var(5,st,sb,20); se=np.sqrt(2*v); x=rng.normal(0,np.sqrt(v),(N,6,4)); r=x[:,:,1:]; o=np.sort(r,2)
    a=lambda d:(d>=.05)&(d-ZH*se>0); f=(a(o[:,:,2]-o[:,:,1])&a(o[:,:,2]-x[:,:,0])).any(1).mean()
    y=x.copy(); y[:,:,1]+=.20; r=y[:,:,1:]; o=np.sort(r,2); t=(a(o[:,:,2]-o[:,:,1])&a(o[:,:,2]-y[:,:,0])&(r.argmax(2)==0))[:,0].mean()
    print("rule E,",lab,f"false pick in any of 6 families {f:.1%}; a true 20-point leader in one family is found {t:.0%}")
