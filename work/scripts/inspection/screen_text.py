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
INSTITUTION=re.compile(r'(?i)\b(?:care|nursing|hospital|sheltered|lodge|centre|senior|health)\b')


def word_pairs(value):
    words=list(scan.WORD.finditer(value))
    for a,b in zip(words,words[1:]):
        if value[a.end():b.start()].isspace():
            yield a,b


def classify(field,body,a,b,official):
    left=body[:a.start()]
    right=body[b.end():]
    pair=(a[0].casefold(), b[0].casefold())
    if PERSONAL.search(left[-32:]) or PERSONAL.search(right[:16]):
        return 'hold named person near contact cue'
    if pair in official:
        return 'registered word pair'
    next_word=re.match(r'\s+(\w+)',right)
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


def screen(bundle,lex):
    registered={scan.plain(s) for comp in bundle[audit.FIRMS] for s in
                [comp.get('official_name')]+[t['name'] for t in comp.get('former_names',[])] if s}
    official={(a[0],b[0]) for s in registered for a,b in word_pairs(s)}
    trace=[]
    for fn in scan.FILES:
        for row in bundle[fn]:
            text=audit._plain(row['text'])
            addresses=set()
            for a,b,label,addr,ok in scan.award_blocks(text,registered):
                if (ok and scan.TERMS.search(label) and audit.POST.search(addr)
                        and not PERSONAL.search(addr) and not scan.address_risk(addr)):
                    # Use only continuation lines fully inside an address.
                    addresses.update(range(1+text.count('\n',0,a),1+text.count('\n',0,b)))
            for j,(field,body) in enumerate(audit._line_parts(text)):
                for a,b in word_pairs(body):
                    if not (a[0].casefold() in lex[0] and b[0].casefold() in lex[1]):
                        continue
                    if not ((a[0].istitle() and b[0].istitle())
                            or (a[0].isupper() and b[0].isupper())):
                        continue
                    why=classify(field,body,a,b,official)
                    if (why=='hold bare name pair' and not field and j in addresses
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
