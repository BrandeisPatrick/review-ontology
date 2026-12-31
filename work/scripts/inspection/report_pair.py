"""Compare only the header and labelled facts in payment reports spanning the two sizes."""
from collections import defaultdict
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import records as m


def parts(text):
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    m.ensure(lines.pop(0) == 'Payment practices report', 'unrecognized report layout')
    fields = defaultdict(list)
    for line in lines:
        name, sep, value = line.partition(': ')
        m.ensure(sep and name and value, 'unparsed field')
        fields[name].append(value)
    header = {k:fields.pop(k, []) for k in ['Company','Start date','End date','Filed']}
    m.ensure(all(len(v)==1 for v in header.values()) and fields, 'report coverage')
    return header, fields


def compare(a,b):
    ha, fa = parts(a)
    hb, fb = parts(b)
    common = fa.keys() & fb.keys()
    return dict(same_supplier_label=ha['Company']==hb['Company'],
                same_period=all(ha[k]==hb[k] for k in ['Start date','End date']),
                same_filing_date=ha['Filed']==hb['Filed'],
                identical_fact_fields=sum(fa[k]==fb[k] for k in common),
                differing_fact_fields=sum(fa[k]!=fb[k] for k in common),
                one_sided_fact_fields=len(fa.keys()^fb.keys()))


def inspect(d):
    rows = {r['id']:r for r in d['records.jsonl']}
    groups = [[rows[i] for i in g['ids']] for g in d['keys/near_copies.jsonl']]
    cross = [g for g in groups if len({r['set'] for r in g})>1]
    m.ensure(len(cross)==1 and len(cross[0])==2, 'unexpected crossing group')
    a,b = sorted(cross[0],key=lambda r:r['set']!='practice')
    m.ensure(a['set']=='practice' and b['set']=='main only', 'unexpected split labels')
    m.ensure(a['source']==b['source']=='payment_reports','unexpected crossing source')
    check=compare(a['text'],b['text'])
    _, first=parts(a['text'])
    _, second=parts(b['text'])
    keys={k['id']:k for k in d['keys/record_keys.jsonl']}
    ka,kb=keys[a['id']],keys[b['id']]
    ids_a,ids_b=map(set,(ka['company_numbers'],kb['company_numbers']))
    check.update(practice_only_fields=len(first.keys()-second.keys()),
                 main_only_fields=len(second.keys()-first.keys()),
                 same_single_link=len(ids_a)==1 and ids_a==ids_b,
                 different_source_urls=bool(ka['source_url'] and kb['source_url'] and ka['source_url']!=kb['source_url']))
    return check


if __name__=='__main__':
    try:
        if sys.argv[1:]!=['--inspect']:
            print('No reads requested.')
        else:
            d=m.load(m.get)
            m.ensure(m.audit(d)==json.loads((m.ROOT/'work/inspection/summary.json').read_text()),'source check')
            print(json.dumps(inspect(d),sort_keys=True))
    except m.AuditError as e:
        sys.exit('STOP: '+str(e))
    except Exception as e:
        sys.exit('STOP: '+type(e).__name__+'. No private fields shown.')
