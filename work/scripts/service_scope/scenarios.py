"""Separate temporal concerns from the existence of a former name."""
import re
from collections import Counter
from service_gate import require
from evidence import SOURCE, IDENTITY, CAUTION
from phrasing import MONEY
from joint import summarize

EXTRA=re.compile(r'(?i)(?:[;&|/]|\b(?:ltd|limited|plc|llp|incorporated|inc|cic|'
                 r'consortium|joint venture|t/a|trading as|partnership)\b)')
CONTEXT=CAUTION-{'open_period','earlier_history'}


def tail_issue(row):
    if row['source'] not in ('contracts_finder','find_a_tender'):
        return False
    awards=[s.partition(':')[2] for s in row['text'].splitlines() if s.startswith('Awarded to:')]
    if len(awards)!=1:
        return True
    # A comma usually introduces an address. This can flag a perfectly
    # valid address. No suffix can prove a second award or a full identity.
    raw=awards[0].partition('. Award')[0]
    tail=raw.partition(',')[2].partition(' (lots ')[0]
    return bool(EXTRA.search(tail))


def decisions(rows,claims,logs):
    labels=[]
    attributes=[]
    problems=Counter()
    for c,x in zip(claims,logs,strict=True):
        require(c['origin']==x['origin'] and c['flags']<=SOURCE|IDENTITY|CAUTION)
        has_start=x['service']=='available'
        prompt=x['scope'] in ('na','attached') or has_start
        require((c['op'] in MONEY)==(x['scope']!='na'))
        anchor=rows[c['refs'][0]]
        concern=tail_issue(anchor)
        if concern:
            problems['award_suffix']+=1
        if c['extra_alias']:
            problems['former_conflict']+=1
        if not prompt:
            problems['no_qualified_money_request']+=1
        if c['flags'] & (SOURCE|IDENTITY) or not prompt:
            level=0
        elif concern or c['extra_alias'] or c['flags'] & CONTEXT:
            level=1
        elif 'open_period' in c['flags']:
            level=2
        else:
            level=3
        labels.append(dict(last_level=level,award_suffix=concern,
                           former_conflict=c['extra_alias'],prompt=prompt))
        pick=x['choice']
        attributes.append(dict(open_period='open_period' in c['flags'],money=c['op'] in MONEY,
                               overlap=has_start and x['overlap'],
                               pair=has_start and len(pick[2])==2,
                               quarter=has_start and pick[1]>0,
                               body=has_start and pick[5]==len(pick[2])))
    return labels,attributes,dict(problems)


def measure(rows,claims,logs,labels,attributes):
    pools={}
    last=None
    old=None
    for rank,label in enumerate(('identity','timing','closed'),1):
        subset=[i for i,x in enumerate(labels) if x['last_level']>=rank]
        offers=[]
        details=[]
        for i in subset:
            c=claims[i]
            offers.append(dict(op=c['op'],refs=c['refs'],small=c['small'],
                               described=logs[i]['service']=='available'))
            details.append(attributes[i])
        if subset!=last:
            old=summarize(rows,offers,details)
        pools[label]=dict(new_solve=subset!=last,result=old)
        last=subset
    return pools
