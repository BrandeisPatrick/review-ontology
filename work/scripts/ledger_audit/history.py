"""Controller-only projections. Recheck original seals, no historical process replay."""
from collections import Counter
import json
import re

from field_gate import require
import describe_once as wording
import prior_inputs as prior
import control

STAMP='8f321c276eb1e0566264f582b859b9e2601700a4'
LAST='da0272d6fe8e458fad062fe58ba3c812e01d050aac992ef7df8cc6290c997858'
MARKS=prior.MARKS+(LAST,)


def histories():
    result=prior.checked()
    info=wording.sealed()
    require(info['commit']==STAMP and info['index']['report.json']['sha256']==LAST)
    return result+[info['index']]


def registry(private,keys):
    # Purpose-limited local reference. No original study text or update aliases.
    source=control.source
    base=source.local.directory(source.local.base()/'source')
    manifest=source.local.read_local(base/'MANIFEST.csv',250000)
    require(source.records.sha(manifest)==source.records.MANIFEST)
    name='dataset/keys/companies.jsonl'
    spec,=[x for x in source.records.csv_rows(manifest) if x['file']==name]
    data=source.local.read_local(base/name.replace('/','--'),4000000)
    seal=control.digest(data)
    require(seal=={'bytes':int(spec['bytes']),'sha256':spec['sha256']})
    active={n for k in keys for n in k['company_numbers']}
    firms={}
    links=set()
    for line in data.splitlines():
        r=json.loads(line)
        n=r['company_number']
        if n not in active:
            require(r['in_update_set'] is True)
            continue
        require(n not in firms and r['in_update_set'] is False)
        firms[n]=dict(current=r['official_name'] or '',
                      earlier=[(p['name'] or '',p['until'] or '') for p in r['former_names']],
                      aliases=[x for xs in r['names'].values() for x in xs])
        for source_name,ids in r['records'].items():
            for idx in ids:
                require((idx,source_name,n) not in links)
                links.add((idx,source_name,n))
    require(len(active)==454 and set(firms)==active)
    require(links=={(r['id'],r['source'],n) for r,k in zip(private,keys,strict=True)
                    for n in k['company_numbers']})
    return firms,seal


def year_tokens(requests):
    # Check explicit period tokens only. Never return or retain wording.
    require(type(requests) is list and len(requests)==3 and all(type(x) is str for x in requests))
    return [sorted(set(re.findall(r'(?<!\w)[0-9]{4}-[0-9]{2}(?!\w|-[0-9]{2})',x))) for x in requests]


def proposals(rows,keys,indices):
    src=control.digest(control.encode(rows))
    identifiers=control.digest(control.encode(keys))
    seal=control.digest(control.source.local.read_local(
        control.source.local.base()/control.source.seal_local.NAME,8192))
    claims=[]
    for seq,((module,_,_,count,kept),index) in enumerate(zip(prior.HISTORY,indices[:3],strict=True)):
        def read(filename):
            body=control.source.local.read_local(module.HISTORY/filename,134217728)
            require(control.digest(body)==index[filename])
            return json.loads(body)
        ds=read('drafts.json')
        checks=read('validation.json')
        require(ds['source']==checks['source']==src and ds['keys']==identifiers)
        require(checks['proposal']==index['drafts.json'] and len(ds['ordered_proposals'])==count)
        if seq==0:
            require(ds['seal']==seal)
        else:
            require(ds['parent_report']==MARKS[seq-1])
        begin=len(claims)
        for i,(d,v) in enumerate(zip(ds['ordered_proposals'],checks['ordered_decisions'],strict=True)):
            if v['decision'] not in ('ok','absence_pending'):
                continue
            small=all(rows[j]['practice'] for j in d['refs'])
            require(small==(v['practice'] is not None))
            missing=d['op']=='absent_year'
            require(missing==(v['decision']=='absence_pending'))
            # No natural-language question or earlier wording is passed downstream.
            claims.append(dict(origin=[seq,i],op=d['op'],refs=d['refs'],small=small,
                     year=d['year'] if missing else None,periods=year_tokens(d['requests']),
                     value=None if missing or d['op'] in prior.PROSE|{'passage'} else d['answer']))
        require(len(claims)-begin==kept)
    counts=Counter(c['op'] for c in claims)
    require(len(claims)==3626 and counts['absent_year']==314 and counts['age']==564)
    return claims
