"""No study strings or tasks. Stand-ins to exercise complete code paths."""
from service_gate import require, compare
from phrasing import OPS, MONEY, PROSE, select, bind, check_patterns, check_topics, wording

def fake_patterns():
    def variants(tags,extra=''):
        return [' '.join(['input',letter,extra]+['{'+k+'}' for k in sorted(tags)]+['end.'])
                for letter in ('alpha','beta','gamma')]
    data=dict(single=variants({'source','window','first'}),
              pair=variants({'source','window','first','second'}),
              requests={op:variants(wording.fields(op)-{'start'},
                                    'Trafford Council GBP net summaries' if op in MONEY else '')
                        for op in OPS},
              scope='Placeholder Trafford Council net summaries credits contract zero.')
    return data


def words(n):
    return 'artificial'+chr(97+n//26)+chr(97+n%26)


def fake_vocab():
    return [dict(label=words(i)+' field',terms=[words(i),words(i)+' test']) for i in range(120)]


def example():
    def row(src,t,f,small=True):
        return dict(source=src,text=t,firm=f,flags=0,practice=small)
    def start(title,body,supplier,when='2/6/2023'):
        return '\n'.join(('Public notice, Contracts Finder','Title: '+title,'Description: '+body,
                          'Awarded to: '+supplier+', Imaginary Road','Published: '+when))
    p='Fictitious Tamarind Limited'
    doc=start('XYZZY network specification',words(0)+' '+words(1),p)
    company='Company record\nName: '+p+'\nFormed on: 1990-01-02'
    money='Payments summary, Trafford Council, financial year '
    rows=[row('contracts_finder',doc,1),
          row('company_register',company,1),
          row('payments',money+'2020-21\nSupplier: '+p,1),
          row('payments',money+'2021-22\nSupplier: '+p,1),
          row('contracts_finder',start('Appears elsewhere',words(0),'Example Rill Ltd'),2),
          row('contracts_finder',start('Still something',words(1),'Example Creek Ltd'),3),
          row('contracts_finder',start('More detail',words(2),'Other Branch Ltd'),4,False)]
    claims=[]
    for k,op in enumerate(sorted(OPS)):
        v=dict(op=op,origin=[0,k],flags=set(),extra_alias=False,year=None,small=True,
               refs=[0],base=['test '+x+' 2020-21 2021-22' for x in ('a','b','c')])
        args={}
        if op=='supplier_date':
            v['refs']+=[1]
            ans='1990-01-02'
        elif op in MONEY:
            args['year']='2020-21'
            if op=='supplier_pair':
                v['refs']+=[1,2]
                ans=['1990-01-02',459891]
            elif op=='supplier_total':
                args['other']='2021-22'
                v['refs']+=[2,3]
                ans=718915
            else:
                v['refs']+=[2]
                ans=459891
        else:
            require(op in PROSE)
            args['cue']='fictitious token'
            ans='zxqza'
        v['material']=dict(origin=v['origin'],args=args,answer=ans)
        claims.append(v)
    return rows,claims


def synthetic(programs,pins,forms):
    check_patterns(forms)
    labels,groups=check_topics(fake_vocab())
    rows,claims=example()
    outputs,totals=compare(programs,pins,rows,groups)
    require(totals['main']['rows']==4 and totals['small']['rows']==3)
    outcomes,info=bind(rows,claims,select(rows,outputs),labels,forms)
    require(len(outcomes)==8 and len({c['op'] for c in claims})==8)
    require(all(x['service']=='available' and x['choice'][2]==[0,1] and
                len(x['requests'])==3 for x in outcomes))
    require(info['scope_and_service']==3)
    return len(outcomes)
