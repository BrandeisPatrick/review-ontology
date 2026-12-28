"""Cost of the framework study. No model is called. Prices are list prices of Dec 27, 2026, US$ per million tokens (word pieces), from https://platform.claude.com/docs/en/about-claude/pricing and https://api-docs.deepseek.com/quick_start/pricing (off-peak).
Thousand tokens per text (building) and per question (asking), as (in, out), for a low, middle and high case. Sources: paper/notes/v2/12 and 14.
Building: GraphRAG 115.5M in + 36.1M out, HippoRAG 2 9.2M + 3.0M, Lightfoot $1.64, all for 11,656 MuSiQue passages (our texts are about twice as long, so all three are doubled in the middle case);
Wikontic: the makers claim about 1,000 tokens out per text (low case), Samsung measured 2.3 times GraphRAG's total (420M against 181M; high case); the middle case lies between. Asking: Samsung paper 2605.27164, table 2: GraphRAG 11.1k, HippoRAG 2 22.2k, LinearRAG 7.5k, Wikontic 138.6k.
Wikontic's questions are capped at 90k Claude word pieces (69k of ours), because Haiku costs five times more above 100k. Lightfoot and our own framework are our guess. Tuning touches the search side only, so no extra builds. CLAUDE_TOK: Claude's newer tokenizer makes about 30% more tokens than the one we counted with."""
P={'haiku':(0.10,0.50),'deepseek':(0.15,0.60)}; CLAUDE_TOK=1.3; FAIL=1.10   # failed and repeated calls
TEXTS={'small':1242,'medium':2717,'corp':353}
BUILD={'GraphRAG':((10,3.1),(20,6.2),(30,9)),'HippoRAG 2':((.8,.25),(1.6,.5),(3,1)),'LinearRAG':((0,0),)*3,'Wikontic':((5,1),(40,3),(80,10)),'Lightfoot':((.8,.3),(1.2,.5),(3,1.2)),'Ours':((.5,.2),(1.2,.5),(3,1.2))}
ASK={'GraphRAG':((6,.4),(11,.6),(20,1.5)),'HippoRAG 2':((5,.4),(10,.6),(22,1.5)),'LinearRAG':((3,.3),(6,.6),(12,1.5)),'Wikontic':((25,.8),(69,1.5),(69,4)),'Lightfoot':((4,.3),(6,.6),(12,1.5)),'Ours':((3,.3),(6,.6),(12,1.5))}
PLAIN=((3,.3),(6,.6),(12,1.5)); SQL=((6,.5),(15,1),(40,3)); AGENT=((18,1),(30,1.5),(80,4)); RIGHT=((1.5,.2),(2.5,.3),(5,.6))
FW=['GraphRAG','HippoRAG 2','LinearRAG','Wikontic','Lightfoot']; SIX=FW+['Ours']
RESERVE_BUILD={'LightRAG':((4,1),(6,2),(14,4.5)),'RAGU':((4,1),(6,2),(14,4.5))}   # RAGU: makers say about the same as LightRAG
def c(m,t): return FAIL*(CLAUDE_TOK if m=='haiku' else 1)*(t[0]*P[m][0]+t[1]*P[m][1])/1000
def b(f,s,m,k): return TEXTS[s]*c(m,BUILD[f][k])
DEAR=['GraphRAG','Wikontic']; CHEAP=[f for f in SIX if f not in DEAR]   # practice: the dear two are built once. DeepSeek builds only the cheap ones
def builds(F,s,m,k): return sum(b(f,s,m,k) for f in F)
def ask(F,m,k): return sum(c(m,ASK[f][k]) for f in F)            # one question to each framework
def one(m,k): return 3*c(m,PLAIN[k])+c(m,SQL[k])                 # one question to: no records, keyword, combined, database
def run(k):
    o={}
    o['1 Start check: 30 texts, 10 questions, each framework']=30/1242*builds(SIX,'small','haiku',k)+10*ask(SIX,'haiku',k)
    o['1 Tuning: up to 10 settings x 30 questions, all systems']=10*30*(ask(SIX,'haiku',k)+2*c('haiku',PLAIN[k])+c('haiku',SQL[k]))
    o['1 Practice builds: small set, 1 each for GraphRAG and Wikontic, 2 for others']=builds(DEAR,'small','haiku',k)+2*builds(CHEAP,'small','haiku',k)
    o['1 Practice answers: 60 questions x 3 tries per build; opponents on both sets']=60*3*ask(DEAR,'haiku',k)+60*6*ask(CHEAP,'haiku',k)+2*60*3*(one('haiku',k)+c('haiku',RIGHT[k]))
    o['1 Title and abstract screening, two models']=2500*.45*.001*(P['haiku'][0]*1.3+P['deepseek'][0])+2500*.1*.0011
    o['2 Builds: main set, 3 each, Wikontic 1']=3*builds([f for f in SIX if f!='Wikontic'],'medium','haiku',k)+b('Wikontic','medium','haiku',k)
    o['2 Answers: 200 hidden questions x 3 per build; opponents x 3']=200*9*ask([f for f in SIX if f!='Wikontic'],'haiku',k)+200*3*ask(['Wikontic'],'haiku',k)+200*3*(one('haiku',k)+c('haiku',RIGHT[k]))
    o['2 Other wordings: 60 questions x 2']=120*(ask(SIX,'haiku',k)+one('haiku',k))
    o['2 One update: 7% new records']=.07*builds(SIX,'medium','haiku',k)
    o['3 Made-up e-mails: 1 build, 100 questions x 3']=builds(SIX,'corp','haiku',k)+300*(ask(SIX,'haiku',k)+one('haiku',k))
    o['3 Second maker (DeepSeek): builds the cheap graphs, answers 200 on all']=builds(CHEAP,'medium','deepseek',k)+200*(ask(SIX,'deepseek',k)+one('deepseek',k))
    o['A EXTRA agent on search and on 6 graphs: 120 questions x 3']=120*3*7*c('haiku',AGENT[k])
    o['B EXTRA ontology: Wikontic, 2 more modes, 2 small builds, 60 questions x 3']=4*b('Wikontic','small','haiku',k)+2*60*6*c('haiku',ASK['Wikontic'][k])
    return o
if __name__=='__main__':
    R=[run(k) for k in range(3)]
    print(f"{'US$':78s}  low   middle    high")
    for n in R[0]: print(f"{n:78s}"+''.join(f"{r[n]:8.1f}" for r in R))
    for st in '123AB': print(f"{'Stage '+st+' with 15% reserve':78s}"+''.join(f"{1.15*sum(v for n,v in r.items() if n[0]==st):8.1f}" for r in R))
    t=[sum(v for n,v in r.items() if n[0] in '123') for r in R]; print(f"{'Stages 1 to 3':78s}"+''.join(f"{x:8.1f}" for x in t)); print(f"{'Stages 1 to 3 with 15% reserve':78s}"+''.join(f"{x*1.15:8.1f}" for x in t))
    print('\nFor a manager (Haiku 5.5, main set): one build | 1,000 questions | first year = 1 build + 12 updates of 7% + 12,000 questions')
    for f in SIX: print(f"  {f:11s}",' | '.join('/'.join(f"{x:.2f}" for x in v) for v in ([b(f,'medium','haiku',k) for k in range(3)],[1000*c('haiku',ASK[f][k]) for k in range(3)],[b(f,'medium','haiku',k)*1.84+12000*c('haiku',ASK[f][k]) for k in range(3)])))
    for f,v in RESERVE_BUILD.items(): print(f'  reserve {f}: one build','/'.join(f"{TEXTS['medium']*c('haiku',x):.2f}" for x in v))
    w=[2*b('Wikontic','medium','haiku',k) for k in range(3)]; g=[b('GraphRAG','medium','haiku',k) for k in range(3)]; e=[r['3 Made-up e-mails: 1 build, 100 questions x 3'] for r in R]; step1=[sum(v for n,v in r.items() if n[0]=='1') for r in R]
    half=[.5*r['1 Tuning: up to 10 settings x 30 questions, all systems']+2/3*r['1 Practice answers: 60 questions x 3 tries per build; opponents on both sets'] for r in R]
    f3=lambda v:'/'.join(f'{x:.0f}' for x in v)
    wa=[200*6*c('haiku',ASK['Wikontic'][k]) for k in range(3)]; ga=[200*3*c('haiku',ASK['GraphRAG'][k]) for k in range(3)]
    print('  OPTION, two more Wikontic builds and their answers:',f3([w[k]+wa[k] for k in range(3)]),'| total with it:',f3([t[k]+w[k]+wa[k] for k in range(3)]))
    print('  cut 1, one GraphRAG build and its answers less:',f3([g[k]+ga[k] for k in range(3)]),'| cut 2, no e-mails:',f3(e)); print('  total after cut 1 / after cut 2:',f3([t[k]-g[k]-ga[k] for k in range(3)]),'|',f3([t[k]-g[k]-ga[k]-e[k] for k in range(3)]))
    print('  stage 1:',f3(step1),'| after the practice cut (5 settings, one try each):',f3([step1[k]-half[k] for k in range(3)])); print('  DeepSeek alone:',f3([r['3 Second maker (DeepSeek): builds the cheap graphs, answers 200 on all'] for r in R]))
    print('  plain search',' | - | '+'/'.join(f"{1000*c('haiku',PLAIN[k]):.2f}" for k in range(3)),'| first year','/'.join(f"{12000*c('haiku',PLAIN[k]):.0f}" for k in range(3)))
