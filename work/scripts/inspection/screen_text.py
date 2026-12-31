"""Supplementary S2 checks on free text, including unlabelled lines.

Keep all returned data private. These lexical checks flag possible names and
residential contexts. They cannot establish an identity or an address type.
"""
import re
import independent_privacy as audit
import mask_local as scan

# Require an adjacent place / organization cue, not a term anywhere on a row.
PLACE=re.compile(
    r'(?i)\b(?:road|house|street|centre|hill|building|court|station|square|lodge|park|'
    r'place|mill|lane|close|gate|point|drive|walk|college|avenue|floor|suite|unit|st|'
    r'ward|brook|way|terrace|gardens|mews|town|grove|view|estate|school|hall|nursery|'
    r'store|business|farm|heights|plaza|manor|church|bridge|city|wood|library|village|'
    r'exchange|campus|tower|county|hotel|offices|cottage|university|bank|hospital|'
    r'industrial|plc|ltd|limited|trust|home|community|trading|castle)\b')
PERSONAL=re.compile(r'(?i)\b(?:attn|fao|contact|signed|phone|email|manager|individual|'
                    r'director|officer|care of|call|ask for|private person|my name is|c/o)\b')
RESIDENCE=re.compile(r'(?i)\b(?:residen(?:ce|tial)|private|person(?:al)?|home|'
                     r'ap(?:ar)?t(?:ment)?|flat|suite|cottage|care of|c/o)\b.{0,25}\b'
                     r'(?:[a-z]{1,2}\d[a-z\d]?\s*\d[a-z]{2}|(?:\d|no\.)\s*\d+\s+'
                     r'\w+\s+(?:lane|way|court|road|street))\b')
INDUSTRY=re.compile(
    r'(?i)\b(?:agency|trade|insurance|park|coach|event|strategy|consultancy|staffing|care|'
    r'management|social|travel|group|education|food|design|training|homes|property|club|'
    r'fitness|sport|resources|data|healthcare|market|medical|environmental|law|surveys|'
    r'restaurant|art|audit|construction|plumbing|media|building|technology|solutions|builders|'
    r'software|business|access|finance|capital|school|partnership|energy|lighting|employment|'
    r'architects|commercial|support|networks|consulting|it|recruitment|transport|digital|'
    r'expert|legal|works)\b')
INSTITUTION=re.compile(r'(?i)\b(?:care|nursing|hospital|sheltered|lodge|centre|senior|health)\b')


def word_pairs(value):
    words=list(scan.WORD.finditer(value))
    for a,b in zip(words,words[1:]):
        if value[a.end():b.start()].isspace():
            yield a,b


def organization_list(body,a,b):
    # Additional evidence for an unstructured notice list. A legal ending
    # by itself, even on a supplier line, can never clear a name pair.
    return (re.search(r'(?i)\b(?:suppliers?|tenderers?|awarded|firms?|providers?|lots?|'
                      r'contractors?|organisations?|parties|appointed|partners|framework|'
                      r'consortium)\b',body)
            and not (PERSONAL.search(body) or audit.CONTACT.search(body) or audit.TITLE.search(body))
            and INDUSTRY.search(body[:a.start()])
            and re.search(r'(?i)\b(?:ltd|limited|llp|plc|cic|llc|inc)\b\s*,\s*$',body[:a.start()])
            and re.match(r'(?i)\s+(?:ltd|limited|llp|plc|cic|llc|inc)\b\s*,',body[b.end():])
            and len(re.findall(r'(?i)\b(?:ltd|limited|llp|plc|cic|llc|inc)\b\s*,',body))>=3)


def classify(field,body,a,b,official):
    left=body[:a.start()]
    right=body[b.end():]
    pair=(a[0].casefold(), b[0].casefold())
    if PERSONAL.search(left[-32:]) or PERSONAL.search(right[:16]):
        return 'hold named person near contact cue'
    if pair in official:
        return 'registered word pair'
    next_word=re.match(r'\s+(\w+)',right)
    if (audit.LEGAL.fullmatch(b[0]) or
            (next_word and audit.LEGAL.fullmatch(next_word[1]))):
        if organization_list(body,a,b):
            return 'enumerated businesses with procurement and sector terms'
        return 'hold free pair with legal ending'
    if (PLACE.fullmatch(b[0]) or scan.TERMS.fullmatch(b[0])
        or next_word and (PLACE.fullmatch(next_word[1]) or scan.TERMS.fullmatch(next_word[1]))):
        return 'adjacent property or business term'
    if (field in {'registered address','awarded to'} and
            (PLACE.search(right[:40]) or PLACE.search(left[-30:]))
            and (audit.POST.search(body) or INSTITUTION.search(body)
                 or scan.TERMS.search(body))):
        return 'address or award and nearby premises cue'
    if PLACE.search(left[-30:]) and scan.TERMS.search(body) and next_word:
        return 'commercial wording after premises cue'
    return 'hold bare name pair'


def suffix_review(bundle,lex):
    """Look through legal endings. A suffix in isolation never settles a name."""
    keys={k['id']:k for k in bundle[audit.KEYS]}
    firms={f['company_number']:f for f in bundle[audit.FIRMS]}
    exact={audit._key(s) for f in firms.values() for s in [f['official_name']]+[
           v['name'] for v in f.get('former_names',[])] if s}
    findings=[]
    trading={}
    for fn in scan.FILES:
        for row in bundle[fn]:
            for j,(field,body) in enumerate(audit._line_parts(audit._plain(row['text']))):
                if field not in audit.SUPPLIER|audit.EXTRA:
                    continue
                for label in audit._labels(field,body,exact):
                    parts=audit.TRADING.split(label)
                    for part in parts:
                        text=part.strip(' ,.')
                        core=audit.LEGAL.sub('',text).strip(' ,.')
                        words=scan.name_words(core)
                        if not words or core==text:
                            continue
                        initials=audit.INITIAL.match(core) or (len(words[0])==1 and len(words)>1)
                        if not (scan.name_class(core,set(),lex)=='personal pattern' or
                                scan.weak_pattern(core,lex) or initials or audit.TITLE.search(core)):
                            continue
                        linked_names=[s for n in keys[row['id']]['company_numbers']
                                      for f in [firms[n]] for s in [f['official_name']]+
                                      [v['name'] for v in f.get('former_names',[])] if s]
                        if audit._key(text) in exact:
                            why='registered spelling'
                        elif (scan.business_stem(text) and
                              any(scan.business_stem(text)==scan.business_stem(s) for s in linked_names)):
                            why='registered business stem'
                        elif audit.TITLE.search(core):
                            why='hold title before suffix'
                        elif (scan.TERMS.search(core) or audit.ORG.search(core)):
                            why='commercial words within stem'
                        elif (re.search(r'[A-Za-z]\d|\d[A-Za-z]',core) and
                              len(words)>=2 and field=='awarded to'):
                            why='alphanumeric trading label in award'
                        elif (field in {'ultimate parent company','parent organisation'} and
                              re.search(r'(?i)\b(?:llp|ltd|limited|plc|cic)$',text)
                              and linked_names and len([w for w in words if len(w)==1])>=2):
                            why='corporate parent and acronym'
                        elif (field=='awarded to' and len(words)>=4 and
                              all(len(s)==1 for s in words[:3]) and INDUSTRY.fullmatch(words[-1])
                              and words[-1] not in lex[1] and audit.POST.search(body)):
                            why='business sector with acronym and postal award'
                        elif (len(parts)>1 and re.search(r'[&+]',core)):
                            why='check repeated trading organization'
                        else:
                            why='hold suffix without corroboration'
                        identity=scan.plain(text)
                        trading.setdefault(identity,set()).add(row['source'])
                        findings.append((row['id'],j,body.find(part),'legal_ending',why,identity,field))
    for rid,j,pos,rule,why,word,field in findings:
        if why=='check repeated trading organization':
            why=('trading organization repeated across sources' if len(trading[word])>1
                 else 'hold trading name')
        elif (why=='hold suffix without corroboration' and len(trading[word])>1
              and field in {'ultimate parent company','parent organisation'}):
            why='parent field corroborated across sources'
        yield rid,j,pos,rule,why


def screen(bundle,lex):
    registered={scan.plain(s) for comp in bundle[audit.FIRMS] for s in
                [comp.get('official_name')]+[t['name'] for t in comp.get('former_names',[])] if s}
    official={(a[0],b[0]) for s in registered for a,b in word_pairs(s)}
    trace=list(suffix_review(bundle,lex))
    for fn in scan.FILES:
        for row in bundle[fn]:
            text=audit._plain(row['text'])
            addresses=[]
            starts=[0]+[z.end() for z in re.finditer(r'\r\n|[\n\r\v\f\x1c-\x1e\x85\u2028\u2029]',text)]
            for a,b,label,addr,ok in scan.award_blocks(text,registered):
                if (ok and scan.TERMS.search(label) and audit.POST.search(addr)
                        and not PERSONAL.search(addr) and not scan.address_risk(addr)):
                    addresses.append((a,b))
            for j,(field,body) in enumerate(audit._line_parts(text)):
                for a,b in word_pairs(body):
                    if not (a[0].casefold() in lex[0] and b[0].casefold() in lex[1]):
                        continue
                    if not ((a[0].istitle() and b[0].istitle())
                            or (a[0].isupper() and b[0].isupper())):
                        continue
                    why=classify(field,body,a,b,official)
                    if (why=='hold bare name pair' and not field and
                            any(x<=starts[j]+a.start() and starts[j]+b.end()<=y
                                for x,y in addresses)
                            and re.fullmatch(r'(?i)north|east|west|south|green|industrial|uk',b[0])):
                        why='place ending within verified address boundary'
                    trace.append((row['id'],j,a.start(),'free_pair',why))
                for p in RESIDENCE.finditer(audit.OLD_MASK.sub(' ',body)):
                    why='hold possible home'
                    if (field=='registered address' and re.match(r'(?i)suite\b',p[0])
                            and not PERSONAL.search(body)):
                        why='registered office suite'
                    elif field=='awarded to' and not PERSONAL.search(body):
                        name=scan.award_name(body,registered)
                        if (INSTITUTION.search(name) and p.start()<len(name)
                                and re.match(r'(?i)(?:home|private)\b',p[0])):
                            why='institutional award name'
                        elif (INSTITUTION.search(name) and
                              re.search(r'(?i)\b(?:care|nursing)\s+home\b',body[len(name):])
                              and re.match(r'(?i)home\b',p[0])):
                            why='care premises'
                    trace.append((row['id'],j,p.start(),'residence_context',why))
    return trace
