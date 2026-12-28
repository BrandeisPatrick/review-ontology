"""Budget of the proposed design. Uses the token sizes and prices in cost_model.py. No model calls."""
from cost_model import PRICES, SIZE, question_tokens, dollars
import sys
def ask(m,k): return dollars(PRICES[m],*question_tokens(SIZE[k],PRICES[m]["talk"]))
def build(m,k):
    if m=="read": return dollars(PRICES["haiku-5.5"],60*9500,0,60*{"low":600,"middle":1000,"high":2000}[k])   # 60 contracts, about 8,400 tokens each
    s=SIZE[k]; r=s["build_in"]*s["build_hit"]; return dollars(PRICES[m],s["build_in"]-r,r,s["build_out"]*PRICES[m]["talk"])
Q=264; QA=152            # test questions: all; those on the council data (the only place ePO is tested)
B=int(sys.argv[1]) if len(sys.argv)>1 else 5                      # independent builds per set-up
runs={"stage1":40*7*2,
 "main":5*Q*B+QA*B+Q*2,               # clean tables, home-made, schema.org, gist, FIBO | ePO | raw tables, asked twice
 "graph":4*Q*2+QA*2,                  # same maps, stored as a real graph
 "second":5*Q*3}                      # clean, home-made, 3 ready-made; second maker builds and asks
builds={"stage1":(5*2+1)*2,"main":(5*2+1)*B,"fit":4*2,"second":5*2*3}
D="deepseek-flash off-peak"
rows=[("1  Practice: 40 questions, 2 builds, all data, screening","haiku-5.5",runs["stage1"],"sonnet-5.6",builds["stage1"],5),
("2a Main test: asking","haiku-5.5",runs["main"],None,0,0),
("2b Main test: building","haiku-5.5",0,"sonnet-5.6",builds["main"],0),
("2d Reading 60 contracts, per set-up and build","haiku-5.5",0,"read",(5*B+B),0),
("2c Fit test: 4 more ontologies","haiku-5.5",0,"sonnet-5.6",builds["fit"],0),
("3a Second maker builds and asks (off-peak)",D,runs["second"],D,builds["second"],0),
("3b Same maps as a real graph (SPARQL)","haiku-5.5",runs["graph"],None,0,0)]
tot=dict.fromkeys(SIZE,0)
print(f"{'part':55}{'runs':>7}{'builds':>7}"+"".join(f"{k:>9}" for k in SIZE))
for n,m,r,bm,b,x in rows:
    c={k:(r*ask(m,k)+(b*build(bm,k) if bm else 0)+x)*1.15 for k in SIZE}
    for k in SIZE: tot[k]+=c[k]
    print(f"{n:55}{r:7}{b:7}"+"".join(f"{c[k]:9.0f}" for k in SIZE))
print(f"{'sum, with 15% spare':69}"+"".join(f"{tot[k]:9.0f}" for k in SIZE))
x=132*3*2; print("optional: Sonnet 5.6 asks 132 questions, 3 set-ups, 2 builds:",x,"runs",{k:round(x*ask('sonnet-5.6',k)*1.15) for k in SIZE})
print("one build Sonnet",{k:round(build('sonnet-5.6',k),2) for k in SIZE},"one question Haiku",{k:round(ask('haiku-5.5',k),4) for k in SIZE},"DeepSeek peak",{k:round(ask('deepseek-flash peak',k),4) for k in SIZE},"Sonnet",{k:round(ask('sonnet-5.6',k),3) for k in SIZE})
