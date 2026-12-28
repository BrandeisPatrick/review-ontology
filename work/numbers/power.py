"""Chance of a clear verdict, by simulation with guessed noise (no model called). Paired questions; each framework is compared with one opponent.
Two question sets: all 200, and the 95 that link two to four records. Five frameworks x two sets = ten comparisons, so 2.72 instead of 1.96 (Dunnett).
sd = spread of the per-question difference between two systems (published sample sizes imply 0.36 to 0.52, paper/notes/v2/14); b = how much a rebuild moves a score;
deff = extra variance because several questions can share a supplier or a contract (guess: 10%, 25%, 50%)."""
import numpy as np
rng=np.random.default_rng(20261228); N=80000; Zc=2.72; Zt=2.73; Z90=1.645
NOISE=(('good',.33,.01,1.10),('middle',.42,.02,1.25),('bad',.50,.03,1.50))
def se_(Q,sd,b,d,B=3): return np.sqrt(d*sd**2/Q+b**2/B)
better=lambda x,se:(x>=.05)&(x-Zc*se>0)
nobig=lambda x,se:(x<.05)&(x+Z90*se<.10)&~((x<=-.05)&(x+Zc*se<0))
worse=lambda x,se:(x<=-.05)&(x+Zc*se<0)
def gap(g,se,k=1): e=np.sqrt(.5)*rng.normal(size=(N,1))+np.sqrt(.5)*rng.normal(size=(N,k)); return g/100+e*se   # the shared opponent moves all gaps together
row=lambda t,f: print(f"{t:74s}"+'  '.join(f"{100*f(*n[1:]):5.0f}%" for n in NOISE))
print(f"{'':74s}"+'  '.join(f"{n[0]:>6s}" for n in NOISE))
for Q,name in ((200,'ALL 200 hidden questions'),(95,'95 LINKED questions (two to four records)'),(150,'if only 150 hidden questions can be proven')):
    print('\n'+name); s=lambda sd,b,d: se_(Q,sd,b,d)
    print(f"{'95% range of one gap, points +/-':74s}"+'  '.join(f"{196*s(*n[1:]):5.1f} " for n in NOISE)); print(f"{'smallest measured gap that counts as better':74s}"+'  '.join(f"{max(5,100*Zc*s(*n[1:])):5.1f} " for n in NOISE))
    for G in (5,7,10,15,20): row(f"truly {G} better -> 'better'",lambda *n: better(gap(G,s(*n)),s(*n)).mean())
    for G in (0,5,7,10): row(f"truly {G} better -> 'no big gain'",lambda *n: nobig(gap(G,s(*n)),s(*n)).mean())
    for G in (8,15,20): row(f"truly {G} behind -> 'worse'",lambda *n: worse(gap(-G,s(*n)),s(*n)).mean())
    row("truly equal -> wrongly 'better'",lambda *n: better(gap(0,s(*n)),s(*n)).mean())
    row("all five truly equal to search -> all five 'no big gain'",lambda *n: nobig(gap(0,s(*n),5),s(*n)).all(1).mean())
    def pick(*n,G=10): y=rng.normal(size=(N,5))*s(*n)/np.sqrt(2)+np.array([G/100,0,0,0,0]); d=y[:,[0]]-y[:,1:]; return ((d>=.05)&(d-Zt*s(*n)>0)).all(1).mean()
    row("one framework truly 10 ahead of the other four -> 'pick it'",pick)
    def same(*n): y=rng.normal(size=(N,5))*s(*n)/np.sqrt(2); m=np.abs(y[:,:,None]-y[:,None,:]).max((1,2)); return ((m<.05)&(m+Z90*s(*n)<.10)).mean()
    row("all five truly equal to each other -> 'choice hardly matters'",same)
print('\nBOTH SETS TOGETHER (95 linked + 105 other questions)')
def two(link,other):
    def f(sd,b,d):
        r=rng.normal(size=(N,1))*b/np.sqrt(3); l=link/100+r+rng.normal(size=(N,1))*np.sqrt(d)*sd/np.sqrt(95); o=other/100+r+rng.normal(size=(N,1))*np.sqrt(d)*sd/np.sqrt(105); a=.475*l+.525*o
        sa,sl=se_(200,sd,b,d),se_(95,sd,b,d); return a,sa,l,sl
    return f
for L,O in ((20,0),(15,0),(10,0),(0,0)):
    g=two(L,O); row(f"truly {L} better on linked, {O} on others -> 'better' on at least one set",lambda *n:(lambda a,sa,l,sl:(better(a,sa)|better(l,sl)).mean())(*g(*n)))
    row(f"truly {L} better on linked, {O} on others -> 'no big gain' on both",lambda *n:(lambda a,sa,l,sl:(nobig(a,sa)&nobig(l,sl)).mean())(*g(*n)))
def five(L,O,k=5):   # k frameworks, one shared opponent: half of the noise is the opponent's
    def f(sd,b,d):
        h=np.sqrt(.5); part=lambda q: np.sqrt(d)*sd/np.sqrt(q)*h*(rng.normal(size=(N,1))+rng.normal(size=(N,k))); r=b/np.sqrt(3)*h*(rng.normal(size=(N,1))+rng.normal(size=(N,k)))
        l=L/100+r+part(95); a=.475*l+.525*(O/100+r+part(105)); return a,se_(200,sd,b,d),l,se_(95,sd,b,d)
    return f
def bother(a,sa,l,sl): return (nobig(a,sa)|worse(a,sa))&(nobig(l,sl)|worse(l,sl))
for g in (0,-8,-15): row(f"one framework truly {g} on both sets -> 'do not bother'",lambda *n: bother(*five(g,g,1)(*n)).mean())
for g in (5,7): row(f"one framework truly {g} better on both sets -> 'do not bother' (a missed gain)",lambda *n: bother(*five(g,g,1)(*n)).mean())
for g in (0,-8,-15): row(f"all five truly {g} on both sets -> 'do not bother' for all five",lambda *n: bother(*five(g,g)(*n)).all(1).mean())
def anyfalse(*n): a,sa,l,sl=five(0,0)(*n); a2,_,l2,_=five(0,0)(*n); return (better(a,sa)|better(l,sl)|better(a2,sa)|better(l2,sl)).any(1).mean()
row("nothing differs -> at least one false 'better' in all 20 comparisons",anyfalse)
row("ONE BUILD ONLY (Wikontic): truly 10 better on all 200 -> 'better'",lambda sd,b,d: better(gap(10,se_(200,sd,b,d,1)),se_(200,sd,b,d,1)).mean())
print('\nDOES THE SECOND MAKER CONFIRM IT? (DeepSeek, 200 questions, one build, one answer each)')
def conf(G,first,rule):
    def f(sd,b,d):
        se=se_(200,sd,b,d); m=gap(G,se)[:,0]; ok=first(m,se); a=G/100+rng.normal(size=N)*se_(200,sd*1.1,b,d,1); return rule(a,m)[ok].mean()
    return f
for G in (10,15): row(f"truly {G} better and called 'better' -> confirmed (at least half the gap)",conf(G,better,lambda a,m:a>=m/2))
row("truly equal and called 'no big gain' -> confirmed (gap under 5)",conf(0,nobig,lambda a,m:a<.05))
print('\nAGENT RACE (120 questions, one build)'); print(f"{'smallest measured gap that counts as better':74s}"+'  '.join(f"{100*2.51*se_(120,sd,b,d,1):5.1f} " for _,sd,b,d in NOISE))
