"""Invented layouts exercise projection, date agreement, joins and resource accounting."""
from date_gate import compare, require, REGISTER
import offers
import date_fit
from service_examples import fake_patterns, fake_vocab
import phrasing


def fake_questions():
    return {key:['artificial '+key+' edition {edition} token '+n+'.' for n in ('a','b','c')]
            for key in offers.MODES}


def fixture():
    def row(i,current,more=''):
        header='Contracts register entry, Trafford Council, 2026-27-Q2'
        fields=[header,'Contract ID: fabricated'+str(i),'Contract: Quill '+chr(97+i)+' distinct topic',
                'Supplier: Mythical Quokka Ltd',
                'Start date: 1/4/2022','First end date: 2023-05-08']
        if current:
            fields.append('Current end date: '+current)
        fields.append('Last possible end date: 2025-02-11')
        return dict(source=REGISTER,text='\n'.join(fields)+more,flags=0,practice=True,firm=1)
    rows=[row(0,'2023-05-08'),row(1,None),row(2,'29/02/2024'),
          row(3,'31/02/2024'),row(4,'1/2/2020'),
          row(5,None,'\nStart date: 1/4/2022')]
    picks={i:[2022,2 if i==2 else 0,[i] if i!=2 else [i,8],5,0,1,0]
           for i in range(len(rows))}
    return rows,picks,{i:set() for i in picks}


def synthetic(programs,pins,templates,forms):
    offers.validate(forms)
    phrasing.check_patterns(templates)
    labels,_=phrasing.check_topics(fake_vocab())
    rows,picks,flags=fixture()
    result,counts=compare(programs,pins,rows)
    require(counts['practice']==counts['main']==dict(records=6,ordered=3,malformed=1,repeated=1))
    checked,options=offers.build(rows,result,picks,flags,labels,templates,forms)
    detail=offers.summary(rows,checked,options)
    require(detail['anchors']==3 and detail['statuses']=={'offer':9})
    require(detail['listed']['offered']==8 and detail['listed']['same_date']==2 and
            detail['leads']['offered']==1 and detail['leads']['modes']=={'current':1})
    for item in options:
        require(len(item['requests'])==3)
    pools=date_fit.compare_pools(rows,[],[],options)
    require(all(x['current']['coverage']==3 and x['current']['services']==3
                and x['current']['full'] is False for x in pools.values()))
    return len(options)
