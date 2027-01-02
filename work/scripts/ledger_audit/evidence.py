"""Controller-only source challenges on retained unallocated proposals.

No study outcome, reclassification, answer correction or allocation. Use only
pre-approved labels in the aggregate report. Rows, values and flags stay local.
"""
from collections import Counter, defaultdict
import re

from field_gate import require
from admission import supplier_words as norm, words, day, label
from summary import summarize
from fit import CATEGORY

VIEW_DAY='2026-12-30'
TEXT={'passage','continuation','named','expansion','term'}
NO_VALUE=TEXT|{'absent_year'}
SOURCE={'header','party','different_labels','value','year','months','two_totals',
        'basis','formation_conflict'}
IDENTITY={'unconfirmed_name','expired_name','secondary_name','multi_role',
          'shared_label','other_account','former_label','history_conflict'}
CAUTION={'open_period','other_name_in_text','shared_core','possible_account',
         'earlier_history','known_rename','undated_history','future_month','extra_period','doubtful_account'}
LEVELS=(('fields',SOURCE),('identity',SOURCE|IDENTITY),('caution',SOURCE|IDENTITY|CAUTION))
TAILS=(('limited','liability','partnership'),('community','interest','company'),
       ('public','limited','company'),('limited',),('plc',),('llp',),('cic',),('lp',))
SEVERAL=re.compile(r'(?i)(?:;|\||\b(?:consortium|joint venture|trading as|t/a|on behalf of)\b)')


def core(name):
    for tail in TAILS:
        if len(name)>len(tail) and name[-len(tail):]==tail:
            return name[:-len(tail)]
    return name


def sole(items):
    return items[0] if len(items)==1 else None


def time_at(f):
    if f['year'] is not None:
        return f"{f['year']:04}-04-01"
    return sole(f['basis'])


def crosswalk(rows,keys,fields,firms,subset):
    # Reference aliases can create conflicts but never grant a match.
    registered=defaultdict(set)
    literal=defaultdict(set)
    short=defaultdict(set)
    company=defaultdict(set)
    pay=defaultdict(set)
    doubtful=defaultdict(set)
    account=defaultdict(set)
    possible=defaultdict(set)
    def add(w,n):
        if w:
            literal[w].add(n)
            short[core(w)].add(n)
    for n,r in firms.items():
        for name in [r['current']]+[x for x,t in r['earlier']]:
            name=norm(name)
            if name:
                registered[name].add(n)
                add(name,n)
        for name in r['aliases']:
            add(norm(name),n)
    for j in subset:
        f=fields[j]
        src=rows[j]['source']
        ns=keys[j]['company_numbers']
        aliases=[norm(t) for t in f['parties']+f['also']]
        for name in aliases:
            for n in (ns if len(ns)==1 and not rows[j]['flags']&4 else [None]):
                add(name,n)
        if src=='company_register':
            for n in ns:
                company[n].add(j)
        if src=='payments':
            year=f['year']
            for n in ns:
                pay[n,year].add(j)
            for suspect in keys[j].get('doubtful',()):
                doubtful[suspect['number'],year].add(j)
            for name in aliases:
                if name:
                    account[name,year].add(j)
                    possible[core(name),year].add(j)
    by_firm=defaultdict(set)
    for name,ns in literal.items():
        for n in ns:
            if n is not None:
                by_firm[n].add(name)
    starts=defaultdict(set)
    for name in registered:
        starts[name[0]].add(len(name))
    def mentioned(text,n):
        raw=words(text.replace('&',' and '))
        seq=tuple('limited' if w=='ltd' else w for w in raw)
        return any(registered.get(seq[k:k+length],set())-{n}
                   for k,w in enumerate(seq) for length in starts.get(w,())
                   if k+length<=len(seq))
    def other_accounts(j,n,year):
        holds=set()
        if year is None:
            return {'year'}
        for y in (year,None):
            if pay[n,y]-{j}:
                holds.add('other_account')
            if doubtful[n,y]-{j}:
                holds.add('doubtful_account')
            for name in by_firm[n]:
                if account[name,y]-{j}:
                    holds.add('other_account')
                if possible[core(name),y]-{j}:
                    holds.add('possible_account')
        return holds
    def inspect(j):
        ns=keys[j]['company_numbers']
        require(len(ns)==1 and not rows[j]['flags'])
        n=ns[0]
        known=firms[n]
        current=norm(known['current'])
        f=fields[j]
        src=rows[j]['source']
        when=time_at(f)
        holds=set()
        if f['header'] is not True:
            holds.add('header')
        if src!='payments' and not when:
            holds.add('basis')
        past=defaultdict(set)
        for name,end in known['earlier']:
            if not (norm(name) and day(end)):
                holds.add('undated_history')
            else:
                past[norm(name)].add(end)
        if past:
            holds.add('earlier_history')
        if when and src!='company_register' and any(end>=when for ds in past.values() for end in ds):
            holds.add('known_rename')
        if src=='company_register':
            if company[n]!={j}:
                holds.add('multi_role')
            visible=Counter((norm(x),d) for x,d in f['former'])
            expected=Counter((norm(x),d) for x,d in known['earlier'])
            if visible!=expected:
                holds.add('history_conflict')
        if not sole(f['parties']) or not norm(sole(f['parties'])):
            holds.add('party')
        for k,raw in enumerate(f['parties']+f['also']):
            name=norm(raw)
            if not name or name!=current:
                if k>=len(f['parties']):
                    holds.add('secondary_name')
                if name in past:
                    holds.add('former_label')
                    if when and max(past[name])<when:
                        holds.add('expired_name')
                else:
                    holds.add('unconfirmed_name')
            if SEVERAL.search(raw):
                holds.add('multi_role')
            if literal[name]-{n}:
                holds.add('shared_label')
            if short[core(name)]-{n}:
                holds.add('shared_core')
        if src in {'contracts_finder','find_a_tender'}:
            for raw in rows[j]['text'].splitlines():
                if raw.startswith('Awarded to:') and SEVERAL.search(raw):
                    holds.add('multi_role')
        if mentioned(rows[j]['text'],n):
            holds.add('other_name_in_text')
        if src=='payments':
            if f['consistent'] is not True:
                holds.add('months')
            if f['year'] is not None and not closed(f['year']):
                holds.add('open_period')
            if any(m>VIEW_DAY[:7] for m,_ in f['months']):
                holds.add('future_month')
            holds.update(other_accounts(j,n,f['year']))
        if len(company[n])>1:
            holds.add('multi_role')
        for q in company[n]:
            formed=sole(fields[q]['basis'])
            if not formed:
                holds.add('undated_history')
            elif src=='payments':
                if any(m<formed[:7] for m,_ in f['months']):
                    holds.add('formation_conflict')
            elif when and when<formed:
                holds.add('formation_conflict')
        return holds
    return inspect


def closed(y):
    return (y+1,3,31)<=tuple(map(int,VIEW_DAY.split('-')))


def same(a,b):
    return (type(a) is type(b) and
            (len(a)==len(b) and all(same(x,y) for x,y in zip(a,b,strict=True))
             if isinstance(a,list) else a==b))


def rebuild(op,bundle):
    if op in {'formed','supplier_date'}:
        return sole(bundle[-1]['basis'])
    if op in {'paid','supplier_spend'}:
        return bundle[-1]['total']
    if op=='supplier_pair':
        return [sole(bundle[1]['basis']),bundle[2]['total']]
    if op in {'supplier_total','fiscal_total'}:
        vals=[v['total'] for v in bundle[-2:]]
        return sum(vals) if all(type(x) is int for x in vals) else None
    if op=='age':
        formed=sole(bundle[0]['basis'])
        period=bundle[1]['first']
        if not (formed and period):
            return None
        delta=12*(int(period[:4])-int(formed[:4]))+int(period[5:])-int(formed[5:7])
        return [period,delta] if delta>=0 else None
    require(op in NO_VALUE)
    return None


def risks(claim,fields):
    holds=set()
    op=claim['op']
    bundle=[fields[j] for j in claim['refs']]
    names={norm(sole(v['parties']) or '') for v in bundle}
    if len(names)>1:
        holds.add('different_labels')
    if op=='absent_year':
        require(type(claim['year']) is int and claim['value'] is None)
        # No attempt to establish missingness or search the target year.
        if not closed(claim['year']):
            holds.add('open_period')
    expected={label(v['year']) for v in bundle if v['year'] is not None}
    if op=='absent_year':
        expected.add(label(claim['year']))
    if expected:
        require(len(claim['periods'])==3)
        for observed in claim['periods']:
            if expected-set(observed):
                holds.add('year')
            if set(observed)-expected:
                holds.add('extra_period')
    if op not in NO_VALUE:
        recomputed=rebuild(op,bundle)
        if recomputed is None or not same(recomputed,claim['value']):
            holds.add('value')
    if op in {'supplier_total','fiscal_total'}:
        early,late=bundle[-2:]
        if early['year'] is None or late['year'] is None or early['year']>=late['year']:
            holds.add('year')
        total=rebuild(op,bundle)
        if not total or any(abs(v['total'])*100<=abs(total) for v in (early,late)):
            holds.add('two_totals')
    return holds


def challenge(rows,keys,fields,firms,claims):
    require(len(rows)==len(keys)==len(fields))
    used={j for c in claims for j in c['refs']}
    overlap={j for c in claims if c['small'] for j in c['refs']}
    views={}
    for name,subset,refs in (('main',range(len(rows)),used),
                            ('practice',[j for j,r in enumerate(rows) if r['practice']],overlap)):
        inspect=crosswalk(rows,keys,fields,firms,subset)
        views[name]={j:inspect(j) for j in sorted(refs)}
    checks=[]
    for c in claims:
        anchor=c['refs'][0]
        require(len(keys[anchor]['company_numbers'])==1)
        require(all(keys[j]['company_numbers']==keys[anchor]['company_numbers'] and
                    rows[j]['firm']==rows[anchor]['firm'] and not rows[j]['flags'] for j in c['refs']))
        require(c['small']==all(rows[j]['practice'] for j in c['refs']))
        common=risks(c,fields)
        def holds(name):
            return sorted(common.union(*(views[name][j] for j in c['refs'])))
        main=holds('main')
        small=holds('practice') if c['small'] else None
        union=set(main)|set(small or ())
        require(union<=LEVELS[-1][1])
        checks.append(dict(origin=c['origin'],main=main,practice=small,all=sorted(union)))
    return checks,views


def signature(rows,claims):
    # One signature for each distinct offer in the solver, including its side.
    result=set()
    for c in claims:
        f=rows[c['refs'][0]]['firm']
        k=CATEGORY[c['op']]
        token=(-f,) if k=='missing' else tuple(sorted(c['refs']))
        for side in (('practice','hidden') if c['small'] else ('hidden',)):
            result.add((side,k,f,token))
    return result


def overview(rows,fields,claims,checks,views,*,previous=None):
    def tally(items):
        return dict(sorted(Counter(t for group in items for t in group).items()))
    def accounts(positions):
        pp=[fields[i] for i in positions if rows[i]['source']=='payments']
        return dict(summaries=len(pp),ties=sum(f['consistent'] for f in pp),
                    alternates=sum(bool(f['also']) for f in pp),
                    unclosed=sum(f['year'] is not None and not closed(f['year']) for f in pp),
                    unknown=sum(f['year'] is None for f in pp))
    operations=Counter(c['op'] for c in claims)
    typed=sum(v for op,v in operations.items() if op not in NO_VALUE)
    out=dict(retained=len(claims),recomputed=typed,prose_unchecked=sum(operations[k] for k in TEXT),
             gaps_unverified=operations['absent_year'],both=sum(c['small'] for c in claims),
             mismatched=sum('value' in x['all'] for x in checks),
             differs=sum(x['practice'] is not None and x['practice']!=x['main'] for x in checks),
             issues=tally(x['all'] for x in checks),contributing_rows=len(views['main']),
             contribution_issues=tally(views['main'].values()),payments_all=accounts(range(len(rows))),
             payments_used=accounts(views['main']),limits={})
    require(typed+out['prose_unchecked']+out['gaps_unverified']==len(claims))
    last=previous
    previous_set=signature(rows,claims)
    out['distinct_offers_with_sides']=len(previous_set)
    for label,flags in LEVELS:
        remaining=[{k:c[k] for k in ('op','refs','small')} for c,x in zip(claims,checks,strict=True)
                   if flags.isdisjoint(x['all'])]
        current=signature(rows,remaining)
        require(current<=previous_set)
        if current!=previous_set:
            res=summarize(rows,remaining)
            last={k:res[k] for k in ('filled','required_floor','isolated_linked_firms',
                 'witness_candidate_answers','witness_unverified_absences','full_screen_fit')}
            last['quota_counts']={s:w['quotas'] for s,w in res['witness'].items()}
            last['named_timelines']={s:w['operations'].get('age',0) for s,w in res['witness'].items()}
            last['linked_firms']=res['witness']['hidden']['linked_firms']
            last['pools']=res['resource_pools']
        # No re-solving the unchanged original pool or any identical subset.
        out['limits'][label]=dict(retained=len(remaining),
            candidates=dict(Counter(CATEGORY[c['op']] for c in remaining)),
            offers_with_sides=len(current),new_solution=current!=previous_set,conditional=last)
        previous_set=current
    return out
