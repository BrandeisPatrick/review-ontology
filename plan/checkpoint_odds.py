"""Odds and costs behind the pass rules in CHECKPOINTS.md. No model is called. Costs come from cost.py; noise guesses from power.py (0.33, 0.42, 0.50)."""
import sys; sys.dont_write_bytecode=True
from math import comb,sqrt,erf
from cost import *
at_least=lambda n,k,p: sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1)); up=lambda z:.5*(1-erf(z/sqrt(2)))
show=lambda t,d: print(f"{t:84s}",'  '.join(f"{a}: {100*b:.0f}%" for a,b in d.items())); pc=lambda *v:{f'{int(100*x)}%':x for x in v}
print('CHANCE, IF THE TRUTH IS ...')
show('2 One needed record missing: still right by luck in 2 or 3 of 3 tries',{f'luck {n}':at_least(3,2,p) for n,p in (('1 in 2',.5),('1 in 3',1/3),('1 in 20',.05))})
show('2 Hard matches wrong in x% of cases: the 20 checked by hand show at least one',{a:1-(1-e)**20 for a,e in pc(.02,.05,.1,.14).items()})
show('3 Handed the right records, 60 questions, 51 right needed: passes',{a:at_least(60,51,p) for a,p in pc(.8,.85,.9,.95).items()})
show('3 One opponent over 90% (55 of 60): stop rule fires',{a:at_least(60,55,p) for a,p in pc(.8,.85,.9,.95).items()})
show('3 Search and database both at x%: stop rule fires for at least one (if independent)',{a:1-(1-at_least(60,55,p))**2 for a,p in pc(.8,.85,.9).items()})
print('3 Room on 24 linked practice questions: 95% range is plus or minus',round(196*sqrt(1.25)*.42/sqrt(24)),'points')
show('4 Mini company, 15 of 20 new linked questions needed: passes',{a:at_least(20,15,p) for a,p in pc(.5,.6,.7,.8,.9,.95).items()})
show('4 Mini company, 8 of 10 one-record questions needed: passes',{a:at_least(10,8,p) for a,p in pc(.5,.7,.9,.95).items()})
print('5 Smallest provable gap on all 200 -> a true gain of 10 / 15 points shows as "better"'); 
for m in (6.8,9.6,10,12.7,13): se=m/2.72; print(f'    {m:4.1f} points: {100*up((m-10)/se):.0f}% / {100*up((m-15)/se):.0f}%')
for Q in (95,200):
    for name,sd,d in (('good',.33,1.1),('middle',.42,1.25),('bad',.5,1.5)):
        se=100*sqrt(d)*sd/sqrt(Q); show(f'7 Graph step on or off, {Q} questions, {name} noise: "the graph helps"',{f'true {g}':up((max(5,1.96*se)-g)/se) for g in (0,5,10,15,20)})
f=lambda v:' / '.join(f'{x:5.1f}' for x in v); K=range(3); R=[run(k) for k in K]; g=lambda s:[sum(v for n,v in r.items() if n.startswith(s)) for r in R]; add=lambda *v:[sum(x) for x in zip(*v)]
scr,start,st1=g('1 Title'),g('1 Start'),g('1 ')
opp=[300*(2*c('haiku',PLAIN[k])+c('haiku',SQL[k]))+2*60*3*(one('haiku',k)+c('haiku',RIGHT[k])) for k in K]          # tuning of the opponents and their practice answers: both already in stage 1
miss=[(16*2+8*3.5+65*2+30*3.5+220)*3*c('haiku',RIGHT[k]) for k in K]                                               # each needed record missing in turn; every answerable question once more with no record
mini=[200*120/228*builds(SIX,'small','haiku',k)/1242+(20+30)*(ask(SIX,'haiku',k)+one('haiku',k)) for k in K]     # 200 short texts; 20 questions while repairing, then 30 new ones, asked once; opponents too
half=[.5*300*ask(SIX,'haiku',k)+2/3*(60*3*ask(DEAR,'haiku',k)+60*6*ask(CHEAP,'haiku',k)) for k in K]   # what the cut still saves after the opponents have run
rest=[st1[k]-scr[k]-opp[k]-start[k] for k in K]; prac=add(st1,miss,mini)
print('\nUS$, low / middle / high (own calls only, no reserve)')
for t,v in (('1 Screening of the search',scr),('2 Questions with a record missing or none (new)',miss),('3 Opponents: tuning and practice answers',opp),('1 to 3 together',add(scr,miss,opp)),('4 Mini company (new) and start check',add(start,mini)),('5 Rest of the practice round',rest),('1 to 5 together (limit 50)',prac),('   the same with 15% reserve',[1.15*x for x in prac]),('   the same after the practice cut (5 tuning tries, one ask)',[prac[k]-half[k] for k in K]),
    ('6 Main test',g('2 ')),('8 Second maker and e-mails',g('3 ')),('1 to 8 without 7',add(prac,g('2 '),g('3 '))),('   the same with 15% reserve',[1.15*x for x in add(prac,g('2 '),g('3 '))]),('9 AI agent extra, own budget',g('A '))): print(f"{t:78s}",f(v))
print('7 Only if a graph wins: graph step on and off, 3 tries each'); 
for x in FW+['Ours']: print(f"    {x:12s} 95 questions {f([2*95*3*c('haiku',ASK[x][k]) for k in K])}   200 questions {f([2*200*3*c('haiku',ASK[x][k]) for k in K])}")
