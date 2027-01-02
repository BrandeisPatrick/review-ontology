"""Join isolated descriptors to eligible prior intents, preserving every outcome."""
from collections import Counter
import re

from fields_only import REGISTER, NAMES, allowed, require
from prior_inputs import OPS, PROSE
from admission import words, literal, party, supplier_words, contains, unsafe, day, normalized_day

MODES=('scope','context')
PRICE={'supplier_pair','supplier_total','supplier_spend'}
BOUNDS=re.compile(r'(?i)://|\bwww\.|\b(?:[a-z0-9-]+\.)+(?:co\.uk|uk|com|gov|org|net|eu|edu|biz)\b'
                  r'|\b(?:e[ -]?mail|phone|telephone|fax|tel|contact|redacted|masked|withheld)\b'
                  r'|(?<!\d)(?:\+44|0)(?:[ ().-]{0,3}\d){9,}(?!\d)')


def safe(s):
    return (type(s) is str and s and s.strip()==s and len(s.splitlines())==1
            and not any(c in s for c in '{}<>') and not unsafe(s) and not BOUNDS.search(s))


def norm(s):
    return words(s.replace('&',' and '))


def fields(op):
    if op in PROSE:
        return {'start','cue'}
    return {'start'}|({'year'} if op in PRICE else set())|({'other'} if op=='supplier_total' else set())


def templates(raw):
    require(type(raw) is dict and raw.keys()=={'patterns'})
    forms=raw['patterns']
    require(type(forms) is dict and forms.keys()==OPS)
    for op,items in forms.items():
        require(type(items) is list and len(items)==3)
        for sentence in items:
            require(type(sentence) is str and 1<=len(sentence)<=900)
            for tag in fields(op):
                part='{'+tag+'}'
                require(sentence.count(part)==1)
                sentence=sentence.replace(part,'xxx')
            require(safe(sentence))
            if op in PRICE:
                require(literal(sentence,'GBP') and literal(sentence,'Trafford Council'))
        require(len({norm(x) for x in items})==3)
    return forms


def locator(d,slots):
    i,mode,extra=d['ref'],d['mode'],d['extra']
    require(type(i) is int and 0<=i<len(slots) and mode in MODES and type(extra) is bool)
    return slots[i],mode,extra


def candidates(output,slots):
    require(output)
    patterns=templates(output[0])
    proposed={}
    for d in output[1:]:
        require(type(d) is dict and d.keys()=={'ref','mode','extra','starts'})
        i,mode,paired=locator(d,slots)
        starts=d['starts']
        require(type(starts) is list and len(starts)==3 and all(
            type(x) is str and 0<len(x)<=900 for x in starts))
        require((i,mode) not in proposed)
        proposed[i,mode]=paired,starts
    return patterns,proposed


def resolutions(output,slots):
    resolved={}
    for d in output:
        require(type(d) is dict and d.keys()=={'ref','mode','extra','day_count'})
        key=locator(d,slots)
        count=d['day_count']
        require(type(count) is int and 0<count<=len(slots) and key not in resolved)
        resolved[key]=count
    return resolved


def single(f,label):
    values=f[label]
    return values[0] if len(values)==1 else ''


def bound(view,starts,mode,paired):
    platform=view['source']
    names=allowed(platform)
    f=view['fields']
    title=single(f,names[0])
    raw=single(f,names[1])
    if not safe(title) or not normalized_day(raw) or mode=='context' and platform!=REGISTER:
        return 'fields'
    which=names[2:4] if mode=='scope' else names[3:5]
    qualifiers=[single(f,x) for x in (which if paired else which[:1])]
    if (not all(safe(q) and len(q)<=160 and re.search(r'[^\W\d_]{3}',q) for q in qualifiers)
            or len(set(map(norm,qualifiers)))!=len(qualifiers)):
        return 'qualifier'
    if len(set(map(norm,starts)))!=3 or not all(safe(q) for q in starts):
        return 'start'
    for q in starts:
        if not all(literal(q,t) for t in (raw,NAMES[platform],*qualifiers)):
            return 'binding'
        if contains(norm(q),norm(title)):
            return 'title'
    return 'ok'


def inspect(rows,full,positions,proposed,large,small):
    lookup=dict(zip(positions,full,strict=True))
    status={}
    for (idx,mode),(pair,starts) in proposed.items():
        key=idx,mode,pair
        if key not in large:
            s='main_conflict'
        elif pair and (idx,mode,False) in large:
            s='prefer_single'
        elif rows[idx]['practice'] and key not in small:
            s='small_conflict'
        else:
            s=bound(lookup[idx],starts,mode,pair)
        status[idx,mode]=s
    return status


def cues(question,answer,op):
    if op in PROSE:
        return contains(norm(question),norm(answer))
    for atom in answer if op=='supplier_pair' else [answer]:
        if type(atom) is int:
            pounds=str(abs(atom)//100)
            decimals=f'{abs(atom)%100:02}'
            clean=question.replace(',','')
            if (pounds+'.'+decimals in clean or
                    (decimals=='00' and re.search(r'(?<![0-9.])'+pounds+r'(?![0-9.])',clean))):
                return True
        else:
            require(day(atom))
            y,m,d=atom.split('-')
            if atom in question or re.search(
                    r'(?<!\d)0?'+str(int(d))+r'/0?'+str(int(m))+'/'+y+r'(?!\d)',question):
                return True
    return False


def aliases(rows,refs):
    result=set()
    for j in refs:
        name=supplier_words(party(rows[j]))
        result.add(name)
        # Also screen a visible corporate stem, including omitted suffixes.
        while name and name[-1] in ('limited','plc','llp','incorporated','llc'):
            name=name[:-1]
            if name:
                result.add(name)
    return result


def render(rows,view,claim,binding,starts,patterns):
    code=claim['op']
    args=binding['args']
    require(set(args)|{'start'}==fields(code) and 'start' not in args)
    if not all(safe(v) for v in args.values()):
        return 'unsafe',[]
    title=single(view['fields'],allowed(view['source'])[0])
    parties=aliases(rows,claim['refs'])
    if not all(parties):
        return 'supplier',[]
    versions=[]
    for start,form in zip(starts,patterns[code],strict=True):
        # No formatter, executable expressions, or input-defined substitutions.
        parts={**args,'start':start}
        question=re.sub(r'\{(start|year|other|cue)\}',lambda m:parts[m[1]],form)
        versions.append(question)
    def reason():
        if len({norm(q) for q in versions})!=3:
            return 'variants'
        for q,start in zip(versions,starts,strict=True):
            if len(q)>1200 or not safe(q):
                return 'unsafe'
            if not all(literal(q,v) for v in (start,*args.values())):
                return 'binding'
            if contains(norm(q),norm(title)) or set(norm(title)).issubset(norm(q)):
                return 'title'
            visible=supplier_words(q)
            if any(contains(visible,x) for x in parties):
                return 'supplier'
            if cues(q,binding['answer'],code):
                return 'answer'
        return 'ok'
    return reason(),versions


def combine(rows,claims,values,full,positions,patterns,proposed,large,small):
    lookup=dict(zip(positions,full,strict=True))
    status=inspect(rows,full,positions,proposed,large,small)
    updated=[]
    outcomes=[]
    pool=Counter()
    attempts=Counter()
    for i,c in enumerate(claims):
        profile=dict(**c,described=False,context=False,day_only=False,extra=False,
                     shared_pair=False,small_day_only=False)
        updated.append(profile)
        if c['op'] not in OPS:
            require(i not in values)
            continue
        binding=values[i]
        j=c['refs'][0]
        for mode in MODES:
            if mode=='context' and rows[j]['source']!=REGISTER:
                continue
            record=dict(origin=binding['origin'],mode=mode)
            decision=status.get((j,mode),'no_start')
            if decision=='ok':
                pair,starts=proposed[j,mode]
                decision,versions=render(rows,lookup[j],c,binding,starts,patterns)
                record.update(requests=versions,extra=pair)
                if decision=='ok' and mode=='context':
                    profile['context']=True
                elif decision=='ok':
                    v=lookup[j]
                    title=norm(single(v['fields'],allowed(v['source'])[0]))
                    shared=any(contains(norm(text),title[k:k+2])
                               for text in starts for k in range(len(title)-1))
                    if rows[j]['practice']:
                        require(0<small[j,mode,pair]<=large[j,mode,pair])
                    profile.update(described=True,day_only=large[j,mode,pair]==1,
                                   extra=pair,shared_pair=shared,
                                   small_day_only=bool(c['small'] and small[j,mode,pair]==1))
            attempts[mode,decision]+=1
            record['decision']=decision
            outcomes.append(record)
        if profile['described']:
            pool[c['op']]+=1
    available={k[:2] for k in large}
    sent=set(proposed)
    total=dict(header_rows=len(positions),small_rows=sum(rows[i]['practice'] for i in positions),
               proposals=len(proposed),dispositions=dict(Counter(status.values())),
               verifier_only=len(available-sent),author_only=len(sent-available),
               accepted_both=sum(result=='ok' and rows[i]['practice'] for (i,_),result in status.items()),
               eligible_intents=len(values),scope_variants=dict(pool),
               outcomes={mode:{s:n for (m,s),n in attempts.items() if m==mode} for mode in MODES},
               distinct_scope_rows=len({x['refs'][0] for x in updated if x['described']}),
               distinct_small_scope_rows=len({x['refs'][0] for x in updated if x['described'] and x['small']}))
    require(len(outcomes)==sum(attempts.values()) and sum(pool.values())==sum(
            x['described'] for x in updated))
    return updated,outcomes,total
