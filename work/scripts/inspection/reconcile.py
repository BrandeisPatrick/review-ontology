"""Context checks on the independent S2 flags. No data display or sending.

Classifications here are screening results and remain subject to separate
review. A context signal is not a legal or anonymity decision. A candidate
with open issues must not be frozen or used as study input.
"""
import collections
import re

import independent_privacy as audit
import mask_local as scan

EXPLICIT = re.compile(
    r'(?i)(?:\b(?:contact (?:name|person)|please ask for|for the attention of|'
    r'signed by|private individual|direct dial|personal telephone|my name is|'
    r'private address|home address|residential address|phone number\b|mobile number\b|'
    r'tel(?:ephone)?\s*[:=]|call me)\s*[:=#-]?\s*(?!\[)\w+)')
TITLE_BUSINESS = re.compile(
    r'(?i)\b(?:services?|business|systems?|office|licen[cs]es?|contract|medical|'
    r'software|training|digital|technical|education|programme|course|project|'
    r'procurement|council|school|commission|supply|engineering|development|'
    r'centre|hospital|centre|buildings?|server|team|online|professional|fees?|licen[cs]es?|'
    r'management|street|road|house|support|trust|microsoft|payments?)\b')
MONEY_FIELDS = re.compile(
    r'(?i)^(?:value|average yearly value|value with changes|value range|'
    r'total paid|by month|main categories|estimated value|contract signed .+)$')
NAME_FIELDS = audit.SUPPLIER|audit.EXTRA
HOLD = 'hold '
COUNTS = {
    'honorific': audit.TITLE, 'initials': audit.INITIAL,
    'contact_context': audit.CONTACT,
}


def reference_context(row,key,line,start,value):
    # Independent check of the role, full line, source and stored URL.
    ref=key.get('draft_id','')
    return (row['source']=='contracts_finder' and ref.startswith('cf-') and len(ref)>3
            and key['source_url']=='https://www.contractsfinder.service.gov.uk/Notice/'+ref[3:]
            and re.fullmatch(r'Reference: [A-Za-z]+',line[:start])
            and line[start:]==value and re.fullmatch(r'[0-9]{10,11}',value))


def email_context(match, known_at):
    term=match[0]
    if term=='@':
        return 'existing substituted text' if known_at else HOLD+'at sign'
    if re.search(r'(?i)\bat www\.',term):
        return 'web reference'
    if re.search(r'\.\s+',term) and not re.search(r'(?i)\s+dot\s+|\[dot\]|\(dot\)',term):
        return 'ordinary sentence boundary'
    return HOLD+'email shape'


def context(role,hit,field,body,lex):
    words=scan.name_words(hit[0])
    first,last=lex
    if role=='honorific':
        if field in {'registered address','earlier name'} and TITLE_BUSINESS.search(body):
            return 'company or premises wording'
        if (words[0] in {'ms','prof','dr'} and TITLE_BUSINESS.search(body)
                and words[-1] not in first and words[-1] not in last):
            return 'business abbreviation'
        return HOLD+'title'
    if role=='initials':
        if field in NAME_FIELDS and scan.TERMS.search(body):
            return 'organization with initials'
        if (len(words)>1 and words[-1] in last and
                ('.' in hit[0] or words[0] not in {'a','i'})):
            if field in {'paying units','registered address','business','earlier name'}:
                return 'business unit or place'
            if field in NAME_FIELDS:
                return 'check supplier classification'
            if re.search(r'\b(?:call|email|named|contact|signed|person|manager)\b',body,re.I):
                return HOLD+'initial with contact cue'
            return 'initial in other business text'
        return 'abbreviation or title case fragment'
    after=body[hit.end():].lstrip()
    if (field=='main categories' and hit[0].strip().casefold()=='mobile' and
            re.fullmatch(r'-?\d+\.\d\d(?:;.*)?',after)):
        return 'category amount'
    if after.startswith('['):
        return 'previously masked'
    words=scan.name_words(after)[:3]
    if len(words)>1 and words[0] in first and words[1] in last:
        return HOLD+'contact name'
    if re.match(r'(?i)(?:\+?[\d(][\d (.-]{6,}\d|(?:Mr|Mrs|Miss|Dr|Ms)\.?\s+\w+)',after):
        return HOLD+'contact value'
    return 'contact language'


def commercial_context(row,part,field,key,lex,prior):
    why=scan.name_class(part,set(),lex)
    if why=='personal pattern':
        if (row['id'],field,part) in prior:
            return prior[row['id'],field,part]
        return HOLD+'name pattern'
    if why=='prior mask' or audit.CODE.search(part):
        return 'substitution'
    if why=='business wording':
        return 'business context and structured label'
    words=scan.name_words(part)
    if not words:
        return 'nonword label'
    if scan.PERSON.search(part) or re.search(r'(?i)\b(?:sole trader|proprietor|private person)\b',part):
        return HOLD+'personal role'
    if (len(words)==2 and (words[0] in lex[0] or words[-1] in lex[1])
            and part.istitle() and not key['all_linked'] and not re.search(r'[\d&+/]',part)):
        if prior.get((row['id'],field,part))=='registered and trading spelling':
            return 'registered and trading spelling'
        return HOLD+'ambiguous two-word label'
    if field in ('ultimate parent company','parent organisation','earlier name'):
        return 'company relationship field'
    if field=='also written':
        return 'alternate business spelling'
    return 'supplier field without corroborating personal cues'


def reconcile(bundle,lex,report,history=(),original=None,prefix='candidate_'):
    """Return a private record of each match, and counts for group review.

    Indices refer to the normalized text or line/body in the independent
    checker. Never use them to edit the original records.
    """
    trace=[]
    fields=collections.Counter()
    def log(rid,idx,pos,rule,why):
        fields[rule]+=1
        trace.append((rid,idx,pos,rule,why))
    keys={x['id']:x for x in bundle[audit.KEYS]}
    known={x['company_number'] for x in bundle[audit.FIRMS]}
    all_rows=bundle[audit.MAIN]+bundle[audit.UPDATE]
    _,businesses,_=audit._companies(all_rows,bundle[audit.KEYS],bundle[audit.FIRMS],
                                    bundle[audit.NEAR],collections.Counter())
    reference={r['id']:r['text'] for name in scan.FILES for r in (original or bundle)[name]}
    prior={(rid,kind,reference[rid][a:b]):why for rid,a,b,kind,why in history
           if why in {'corroborated business spelling','institutional award','registered and trading spelling'}}
    masks=[re.compile(r'(?<!\w)'+re.escape(audit._plain(x['find']))+r'(?!\w)',re.I)
           for x in bundle['masks'] if x['find'] and x['find']!=x['put']]

    previous=[x['put'] for x in bundle['masks'] if '@' in x['put']]
    former={(firm['company_number'],scan.plain(n['name']))
            for firm in bundle[audit.FIRMS] for n in firm.get('former_names',[])}

    for name in scan.FILES:
        for row in bundle[name]:
            rid=row['id']
            key=keys[rid]
            text=audit._plain(row['text'])
            # Remove only an exact existing mask, never a new literal at-sign.
            stripped=text
            for old in previous:
                stripped=stripped.replace(old,' ')
            hidden='@' not in stripped
            for rx in masks:
                for m in rx.finditer(text):
                    log(rid,-1,m.start(),'previous_mask_target',HOLD+'prior removal')
            for m in audit.IDENTIFIER.finditer(text):
                log(rid,-1,m.start(),'personal_identifier',HOLD+'identifier')
            for m in audit.HIST.finditer(row['text']):
                heading=audit._exact_notice(row,key)
                if heading and m[0]==heading and m.end()==len(row['text'].partition('\n')[0]):
                    why='exact notice heading'
                elif reference_context(row,key,
                        row['text'][row['text'].rfind('\n',0,m.start())+1:].partition('\n')[0],
                        m.start()-row['text'].rfind('\n',0,m.start())-1,m[0]):
                    why='alphanumeric reference'
                else:
                    why=HOLD+'numeric exposure'
                log(rid,-1,m.start(),'historical_matches',why)
            for m in audit.MAIL.finditer(text):
                log(rid,-1,m.start(),'email',email_context(m,hidden))
            for m in audit.NUMBER.finditer(text):
                code=m[0].upper().zfill(8)
                if code in known:
                    field=text[text.rfind('\n',0,m.start())+1:m.start()].partition(':')[0]
                    ok=(len(m[0])<8 and m[0].isdigit() and MONEY_FIELDS.fullmatch(field)
                        and code not in key['company_numbers'])
                    log(rid,-1,m.start(),'trusted_number_in_text',
                        'amount in money field' if ok else HOLD+'identifier')
            for j,line in enumerate(text.splitlines()):
                if j==0 and audit._exact_notice(row,key):
                    continue
                dates=[m.span() for m in audit.DATE.finditer(line)]
                amounts=[m.span() for m in audit.MONEY.finditer(line)]
                for m in audit.PHONE.finditer(line):
                    category='possible_phone'
                    if audit._overlaps(m.span(),dates):
                        category+='_date_overlap'
                    elif audit._overlaps(m.span(),amounts):
                        category+='_amount_overlap'
                    if reference_context(row,key,line,m.start(),m[0]):
                        reason='alphanumeric reference'
                    elif (category!='possible_phone'
                          and not audit.PHONE.search(audit.DATE.sub('Q',audit.MONEY.sub('Q',line)))
                          and not re.search(r'\b(?:phone|mobile|tel|call)\s*[:#]?\s*\d',line,re.I)):
                        reason='numeric overlap'
                    else:
                        reason=HOLD+'number'
                    log(rid,j,m.start(),category,reason)
            for j,(field,body) in enumerate(audit._line_parts(text)):
                if not body:
                    continue
                prose=audit.OLD_MASK.sub(' ',body)
                if audit.CONTACT.fullmatch(field):
                    reason='masked contact' if audit.PLACEHOLDER.fullmatch(body) else HOLD+'contact field'
                    log(rid,j,0,'explicit_contact_fields',reason)
                    if not body.startswith('[') and audit._key(body) not in businesses and audit._person(body):
                        log(rid,j,0,'personal_contact_fields',HOLD+'personal contact field')
                for hit in audit.CONTACT.finditer(body):
                    after=body[hit.end():]
                    if not after.startswith('[') and audit._person(' '.join(after.split()[:2])):
                        log(rid,j,hit.start(),'personal_contact_context',
                            context('contact_context',hit,field,body,lex))
                if field=='awarded to':
                    parts=audit._prefixes(body)
                    if (len(parts)>1 and not any(audit._key(x) in businesses for x in parts)
                        and not (audit.LEGAL.search(parts[0]) or audit.ORG.search(parts[0]))
                        and not audit.CODE.fullmatch(parts[0])):
                        reason=commercial_context(row,parts[0],field,key,lex,prior)
                        if len(parts)>1 and scan.PERSON.search(parts[1].split(',',1)[1].strip()):
                            reason=HOLD+'additional title'
                        log(rid,j,0,'ambiguous_award_prefix',reason)
                if field in NAME_FIELDS:
                    for offset,label in enumerate(audit._labels(field,body,businesses)):
                        for idx,part in enumerate(audit.TRADING.split(label)):
                            if audit._key(part) not in businesses and audit._person(part):
                                reason=commercial_context(row,part,field,key,lex,prior)
                                log(rid,j,(offset,idx),'possible_person_label',reason)
                                if field=='also written':
                                    log(rid,j,(offset,idx),'possible_person_alternate',reason)
                for rule,regex in COUNTS.items():
                    for hit in regex.finditer(prose):
                        why=context(rule,hit,field,prose,lex)
                        if why=='check supplier classification':
                            why=prior.get((rid,field,body),HOLD+'initials in supplier')
                        if (rule=='honorific' and field=='earlier name' and
                            any((num,scan.plain(body.split(' (until ',1)[0])) in former
                                for num in key['company_numbers'])):
                            why='verified earlier registered name'
                        log(rid,j,hit.start(),rule,why)
                if audit.POST.search(prose) or audit.STREET.search(prose):
                    if scan.address_risk(prose):
                        why=HOLD+'residential signal'
                    elif field=='registered address':
                        why='registered office without residential cue'
                    elif field=='awarded to':
                        why='award wording without residential cue'
                    else:
                        why='other address wording without residential cue'
                    log(rid,j,0,'address_rows_by_line',why)
                for hit in EXPLICIT.finditer(audit.PLACEHOLDER.sub(' ',body)):
                    if (re.fullmatch(r'(?i)contact (?:person|name)\s+(?:for|is|to|and|or|in|of|the|at|us|on|as|within|from|can|that|by|email|via)',hit[0]) and
                            row['source']=='payment_reports' and
                            not re.search(r'\b(?:[A-Z][a-z]+)\s+[A-Z][a-z]+\b',body[hit.end():hit.end()+32])):
                        why='payment report generic language'
                    else:
                        why=HOLD+'direct personal cue'
                    log(rid,j,hit.start(),'explicit_cue',why)
    for rule in (*COUNTS,'ambiguous_award_prefix','possible_person_label','possible_person_alternate',
                 'personal_contact_context','explicit_contact_fields','personal_contact_fields',
                 'previous_mask_target','personal_identifier','historical_matches',
                 'email','trusted_number_in_text','possible_phone',
                 'possible_phone_date_overlap','possible_phone_amount_overlap',
                 'address_rows_by_line'):
        if fields[rule]!=report.get(prefix+rule,0):
            raise ValueError('incomplete independent flag reconciliation')
    return trace
