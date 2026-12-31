"""Propose S2 edits in memory only. No training, provider, publication or freeze.

All per-occurrence details, even acceptances, are private. Never serialize
the rows or the logs outside the owner-only project administration directory.
"""
import hashlib
import hmac
import json
import importlib
import re
import unicodedata

from records import CONTACT, ensure, normalized

FILES = ('records.jsonl','update_records.jsonl')
PHONE = re.compile(r'(?<![\w./+-])(?:0[1-9]|(?:\+|00)44[ .(-]*(?:0\))?[ .-]*[1-9])'
                   r'(?:[ ()-]*\d){8,9}(?![\d./-])')
MAIL = re.compile(r'(?i)\b[\w.+-]+(?:@|\s*[\[(]at[\])]\s*)[\w-]+'
                  r'(?:(?:\.|\s*[\[(]dot[\])]\s*)[\w-]+)+')
TRADING = re.compile(r'(?i)\s+(?:t\s*/\s*a|trading as|ta|doing business as)\s+')
TERMS = re.compile(
    r'(?i)\b(?:ltd|limited|plc|llp|llc|cic|gmbh|inc|corp|group|service[s]?|centre|care|'
    r'bank|holdings|housing|partnership|solutions|associates|community|health|training|'
    r'estates|consult(?:ing|ants|ancy)|project|charity|club|construction|properties|'
    r'schools?|federation|network|charitable|partners|clinic|church|borough|professional|'
    r'bus|business|multimedia|digital|cleaning|utilities|electrical|pharmacy|publishing|'
    r'parking|commercial|technolog(?:y|ies)|medical|social|recycling|supply|logistics|'
    r'building|england|academy|development|industrial|transport|insurance|media|energy|'
    r'property|maintenance|security|software|civil|co|association|management|engineers|'
    r'rail|enterprise|international|support|department|contractors|sports|distribution|'
    r'recruitment|finance|motors|equipment|council|trust|university|foundation|college|'
    r'hospital|nhs|authority|legal|commission|municipal|society|schools|shop|charities)\b')
PERSON = re.compile(r"(?i)^(?:mr|mrs|ms|miss|dr|prof|mx)\.?\s+[^\W\d_]")
FIELD = re.compile(r'(?im)^(Supplier|Company|Name|Firm|Organisation|Also written|'
                   r'Awarded to|Parent organisation|Ultimate parent company|Earlier name): (.+)$')
BODY = re.compile(r'\. Award date\b|\s+\(lots\b')
CODE = re.compile(r'(?i)\[(?:phone|contact|personal contact|private address|supplier [A-Z]+)\]')
SPACE = re.compile(r'\s+')
WORD = re.compile(r"[^\W\d_]+")
LOCALES = ('en_GB','en_US','en_IN','en_IE','en_PK','fr_FR','pl_PL','de_DE',
           'es_ES','it_IT','en_NZ','tr_TR')


def plain(s):
    return SPACE.sub(' ',unicodedata.normalize('NFKC',s).casefold()).strip()


def name_words(s):
    return WORD.findall(plain(s))


def vocabulary():
    # Static lexical lookups only. Never infer nationality, gender or identity.
    first, last = set(), set()
    for locale in LOCALES:
        p=importlib.import_module('faker.providers.person.'+locale).Provider
        for words,source in ((first,p.first_names),(last,p.last_names)):
            words.update(plain(str(w)) for w in source if len(str(w))>1)
    return first,last


def award_name(whole, known):
    prefixes=[whole[:p.start()].strip() for p in re.finditer(',',whole)]
    if not prefixes:
        return whole
    supported=[p for p in prefixes if plain(p) in known]
    if supported:
        return supported[-1]
    if len(prefixes)>1 and re.fullmatch(r'(?i)\s*(?:ltd|limited|plc|llp)\.?',
                                       prefixes[1][len(prefixes[0])+1:]):
        return prefixes[1]
    return prefixes[0]


def labels(text, known):
    for hit in FIELD.finditer(text):
        role=hit[1].casefold()
        raw=hit[2]
        if role=='awarded to':
            whole=BODY.split(raw,1)[0]
            # Never rely solely on a comma to settle whether this is a name.
            a=award_name(whole,known)
            yield role,hit.start(2),a
        elif role=='also written':
            for alias in re.finditer(r'[^;|]+',raw):
                offset=hit.start(2)+alias.start()+len(alias[0])-len(alias[0].lstrip())
                yield role,offset,alias[0].strip()
        else:
            yield role,hit.start(2),raw.split(' (until ',1)[0] if role=='earlier name' else raw


def name_class(s, known, lexicon):
    first, last=lexicon
    if plain(s) in known:
        return 'registered'
    if re.search(r'(?i)\[(?:private (?:address|person)|home address|name|initials|person|redacted|supplier [A-Z]+)\]',s):
        return 'prior mask'
    words=name_words(s)
    if not words or len(words)==1:
        return 'single word'
    pair=words[0] in first and words[-1] in last
    initials=len(words[0])==1 and words[-1] in last
    professional=TERMS.search(s) and len(words)>=2
    if PERSON.search(s) or ((pair or initials) and not professional and len(words)<=5):
        return 'personal pattern'
    if professional:
        return 'business wording'
    return 'unclassified role'


def weak_pattern(label,lexicon):
    words=name_words(label)
    return (len(words)==2 and (words[0] in lexicon[0] or words[-1] in lexicon[1])
            and label.istitle() and not re.search(r'[\d&+/]',label))


def business_stem(label):
    words=name_words(label)
    while words and words[-1] in {'ltd','limited','llp','cic','plc','uk'}:
        words.pop()
    return tuple(words)


def corroboration(bundle,key,rows,known):
    # An existing register spelling plus trading evidence for that
    # same company. This says nothing about the identity of an unlinked row.
    seen=set()
    for row in rows:
        k=key[row['id']]
        if not (k['all_linked'] and len(k['company_numbers'])==1):
            continue
        for role,_,s in labels(row['text'],known):
            if (role in {'supplier','firm','company'} and
                    re.search(r'(?i)\b(?:ltd|limited|plc|llp|cic)\.?$',s)):
                seen.add((k['company_numbers'][0],business_stem(s)))
    registered=set()
    corroborated=set()
    for firm in bundle['keys/companies.jsonl']:
        current=business_stem(firm['official_name'] or '')
        for name in [firm['official_name']]+[v['name'] for v in firm.get('former_names',[])]:
            if not name:
                continue
            stem=business_stem(name)
            registered.add(stem)
            if (len(stem)==2 and current[:len(stem)]==stem
                    and (firm['company_number'],current) in seen):
                corroborated.add(stem)
    return registered,corroborated


def company_reference(line, start, value):
    return (re.fullmatch(r'Reference: [A-Za-z]+\d{10,11}',line) is not None
            and line[:start].endswith(tuple('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'))
            and line[start:]==value)


def notice(row,key,end,value):
    return (row['source']=='find_a_tender' and re.fullmatch(r'0\d{5}-20[0-2]\d',value)
            and row['text'].split('\n')[0]=='Public notice, Find a Tender '+value
            and end==len(row['text'].split('\n')[0]) and key['draft_id']=='fts-'+value
            and key['source_url']=='https://www.find-tender.service.gov.uk/Notice/'+value)


def token(value,salt):
    # No firm ID, label from another source or private answer enters the code.
    # Only identical original spelling can produce the same replacement.
    code=hmac.new(salt,('visible-spelling-v1\0'+value).encode(),hashlib.sha256).hexdigest()[:16]
    return '[supplier '+code.translate(str.maketrans('0123456789abcdef','ABCDEFGHIJKLMNOP'))+']'


def award_blocks(text,known=frozenset()):
    # The Contracts Finder address may run over several consecutive lines.
    starts=list(re.finditer(r'(?m)^Awarded to: ',text))
    for i,head in enumerate(starts):
        last=starts[i+1].start() if i+1<len(starts) else len(text)
        payload=text[head.end():last]
        end=BODY.search(payload)
        if not end or ',' not in payload[:end.start()]:
            yield head.start(),last,'','',False
            continue
        data=payload[:end.start()]
        name=award_name(data,known)
        tail=data[len(name)+1:]
        yield head.end()+len(data)-len(tail.lstrip()),head.end()+len(data.rstrip()),name,tail.strip(),True


def address_risk(address):
    visible=re.sub(r'(?i)\[(?:private |home )?address\]',' ',address)
    return bool(re.search(r'\b(?:flat|apartment|apt)\s+\d+[A-Z]?\b|'
                          r'\b(?:home|private|residential) address\b',visible,re.I))


def address_key(s):
    return ' '.join(re.findall(r'\w+',plain(s)))


def propose(bundle,lexicon,encoder):
    """Return private in-memory candidate, exact edit history and occurrence notes."""
    rows=[x for fn in FILES for x in bundle[fn]]
    key={k['id']:k for k in bundle['keys/record_keys.jsonl']}
    known={plain(s) for comp in bundle['keys/companies.jsonl']
           for s in [comp.get('official_name')]+[t['name'] for t in comp.get('former_names',[])] if s}
    aliases={c['company_number']:normalized(c['official_name']) for c in
             bundle['keys/companies.jsonl'] if c.get('official_name')}
    # Domain separation and a private input make recomputation possible for
    # authorized auditors. These codes are pseudonyms, not anonymous IDs.
    salt=hashlib.sha256(b'local-S2-spelling-1'+json.dumps(
        bundle['masks'],sort_keys=True,ensure_ascii=False).encode()).digest()
    registered,commercial=corroboration(bundle,key,rows,known)
    history=[]
    targets=set()
    def note(rid,a,b,what,why):
        history.append((rid,a,b,what,why))
    for row in rows:
        text=row['text']
        for role,offset,label in labels(text,known):
            mark=name_class(label,known,lexicon)
            # Screen the stem even for a structured business label. Do
            # not suppress personal evidence with a legal ending alone.
            core=re.sub(r'(?i)\b(?:ltd|limited|plc|llp|llc|cic|inc|co|lp)\.?\s*$','',label).strip(' ,.')
            if (mark=='business wording' and core!=label.strip(' ,.') and not TRADING.search(label)
                    and not re.search(r'[\d&+]',core) and not TERMS.search(core)
                    and (weak_pattern(core,lexicon) or name_class(core,set(),lexicon)=='personal pattern')
                    and role not in {'ultimate parent company','parent organisation','earlier name'}):
                if business_stem(core) in registered:
                    mark='registered business stem'
                else:
                    mark='personal pattern'
            personal_parts=[part for part in TRADING.split(label) if part!=label
                            and name_class(part,known,lexicon)=='personal pattern']
            if personal_parts and mark=='personal pattern':
                mark='mixed trading name'
            k=key[row['id']]
            if (mark=='unclassified role' and not k['all_linked']
                    and weak_pattern(label,lexicon)):
                abbr=business_stem(label)
                if abbr in commercial:
                    mark='registered and trading spelling'
                elif abbr in registered:
                    mark='check competing registered spelling'
                else:
                    mark='personal pattern'
            if mark=='personal pattern' and k['all_linked'] and len(k['company_numbers'])==1:
                core=normalized(label)
                authority=aliases.get(k['company_numbers'][0])
                if core and authority==core and len(core)>=4:
                    mark='corroborated business spelling'
                elif (role=='awarded to' and authority and len(name_words(label))>=4
                      and re.search(r"['’]s\b",label,re.I)
                      and re.search(r'\b(?:hall|ward|school|centre|house|court|day|way|hospital|home)\b',
                                    label,re.I)
                      and any(w in authority for w in name_words(label) if len(w)>=4)):
                    mark='institutional award'
            note(row['id'],offset,offset+len(label),role,mark)
            if mark=='personal pattern':
                targets.add(label)
            for part in personal_parts:
                targets.add(part)
                index=offset+label.index(part)
                note(row['id'],index,index+len(part),'trading name','personal pattern')
    ensure(all(s.strip() and '\n' not in s for s in targets),'invalid target')
    pattern=None
    if targets:
        pattern=re.compile(r'(?<!\w)(?:'+'|'.join(map(re.escape,sorted(targets,key=lambda x:(-len(x),x))))
                           +r')(?!\w)',re.I)
    risk_addresses=set()
    for row in rows:
        for a,b,name,address,valid in award_blocks(row['text'],known):
            if valid and address and (name in targets or address_risk(address)):
                risk_addresses.add(address_key(address))
    candidate=dict(bundle)
    edits=[]
    for fn in FILES:
        result=[]
        for row in bundle[fn]:
            rid=row['id']
            text=row['text']
            changes={}
            def put(a,b,new,reason):
                if (a,b) in changes:
                    ensure(changes[a,b]==(new,reason),'inconsistent redaction')
                changes[a,b]=(new,reason)
            if pattern:
                for hit in pattern.finditer(text):
                    put(*hit.span(),token(hit[0],salt),'supplier spelling')
            for hit in MAIL.finditer(text):
                put(*hit.span(),'[personal contact]','contact address')
            for a,b,name,address,valid in award_blocks(text,known):
                if not valid:
                    note(rid,a,b,'address','check award structure')
                elif not address:
                    note(rid,a,b,'address','empty address')
                elif address_key(address) in risk_addresses:
                    for piece in re.finditer(r'[^\n\r]+',address):
                        if piece[0].strip():
                            put(a+piece.start(),a+piece.end(),'[private address]','potential home address')
                    note(rid,a,b,'address','mask')
                else:
                    note(rid,a,b,'address','business award')
            seen=set()
            for rx in (CONTACT['phone'],PHONE):
                for hit in rx.finditer(text):
                    a,b=hit.span()
                    if (a,b) in seen:
                        continue
                    seen.add((a,b))
                    i=text.rfind('\n',0,a)+1
                    line=text[i:].split('\n',1)[0]
                    if notice(row,key[rid],b,hit[0]):
                        why='verified notice'
                    elif (row['source']=='contracts_finder' and
                          company_reference(line,a-i,hit[0])):
                        why='reference field'
                    else:
                        why='potential contact'
                        if (row['source']=='payments' and line.startswith('Line texts seen: ')):
                            put(a,b,'[phone]','unresolved contact number')
                        else:
                            why='check new contact'
                    note(rid,a,b,'numeric',why)
            if not changes:
                result.append(dict(row))
                continue
            pos=0
            pieces=[]
            flags=[]
            for (a,b),(new,reason) in sorted(changes.items()):
                ensure(pos<=a<b<=len(text) and '\n' not in text[a:b],'unexpected overlap')
                pieces.extend((text[pos:a],new))
                edits.append(dict(id=rid,start=a,end=b,before=text[a:b],after=new,reason=reason))
                pos=b
                if reason not in flags:
                    flags.append(reason)
            value=''.join(pieces)+text[pos:]
            result.append(dict(row,text=value,cleaned=row['cleaned']+flags,
                               tokens=len(encoder.encode(value,disallowed_special=()))))
        candidate[fn]=result
    return candidate,edits,history
