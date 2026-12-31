"""Offline verification and optional retention of S2 review material only.

No study use, export, authority decision, provider access or checksum freeze.
Per-occurrence traces, input rows, private digests and all edit details stay
in memory or in the owner-only administration directory. Fail closed.
"""
import argparse
import collections
import json
import os
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import local_source as source
import independent_privacy as independent
import mask_local as scan
import prepare_review
import records
import reconcile
import report_pair
import screen_text
from records import ensure, sha

MODULES=('local_source','independent_privacy','mask_local','prepare_review',
         'records','reconcile','report_pair','screen_text','review_local')
GROUPS=independent.SOURCES+tuple(x.replace(' ','_') for x in independent.SETS)+independent.LINKAGE
# These describe events for separate reconciliation. All other differences
# in the independent before/after comparison must be zero.
DESCRIPTIVE={'edits','edited_rows','edited_same_token_count',
             'supplier_label_changes','address_edits','contact_edits','reused_supplier_codes',
             'sensitive_numeric_edits','supplier_code_outside_label'}|{'edited_'+s for s in GROUPS}
FORBIDDEN=('duplicate_ids','duplicate_firm_keys','firm_key_difference','key_property_errors',
           'near_copy_errors','trusted_cross_update','inverse_link_errors','cross_file_ids',
           'schema_errors','order_errors','split_errors','count_errors','previous_mask_target',
           'personal_identifier','ambiguous_official_alias','unexpected_supplier_number',
           'multiple_supported_prefixes','aliases_cross_update','duplicate_text_pairs',
           'number_inventory_errors','spelling_inventory_errors','key_errors','key_id_errors',
           'duplicate_key_ids','key_order_errors','duplicate_draft_ids','missing_supplier_labels')
RULE_MAPPING={'suffix without corroboration':'supplier spelling','name pattern':'supplier spelling','ambiguous two-word label':'supplier spelling',
              'initials in supplier':'supplier spelling','bare name pair':'supplier spelling',
              'numeric exposure':'unresolved contact number','number':'unresolved contact number',
              'residential signal':'potential home address','possible home':'potential home address'}


def encoded(obj):
    return (json.dumps(obj,sort_keys=True,ensure_ascii=False,allow_nan=False,
                       separators=(',',':'))+'\n').encode('utf-8')


def lines(rows):
    return b''.join(encoded(r) for r in rows)


def compare_counts(report):
    ensure(report.get('verification_error')==0,'independent comparison unavailable')
    ensure(all(type(v) is int and v>=0 for v in report.values()),'invalid counters')
    ensure(all(name in report for name in ('edits','edited_rows','replay_mismatches',
                                          'money_changed','dates_changed','key_file_changes',
                                          'residual_distinct_terms','original_number_inventory_errors',
                                          'original_spelling_inventory_errors')),
           'missing comparison checks')
    for key,value in report.items():
        if key.startswith(('original_','candidate_')):
            ensure(not (value and key.split('_',1)[1] in FORBIDDEN),'structural exception')
        elif value and key not in DESCRIPTIVE:
            ensure(False,'unexplained comparison change')
    for prefix in ('original_','candidate_'):
        for name,total in (('main',2717),('updates',190),('practice',1242),
                           ('rows',2907),('exact_notice_matches',141),('alternate_labels',9)):
            ensure(report.get(prefix+name)==total,'coverage mismatch')
    for name in ('lines','labels','awards','confirmed_label','aliases_cross_practice'):
        ensure(report['original_'+name]==report['candidate_'+name],'coverage drift')
    ensure(report.get('candidate_historical_matches')==142
           and report.get('candidate_historical_other_matches')==1,'number review needed')


def adjusted(original,candidate):
    # The pinned manifest and original sources.csv are unchanged. Recalculate
    # source-level counters separately for the derivative only.
    counts={}
    updated=[]
    for src in original['sources.csv']:
        s=src['source']
        if s=='emails':
            updated.append(dict(src))
            continue
        totals={}
        for name,fn in zip(('main','update'),scan.FILES):
            rows=[r for r in candidate[fn] if r['source']==s]
            totals[name+'_records']=len(rows)
            totals[name+'_tokens']=sum(r['tokens'] for r in rows)
        counts[s]=totals
        updated.append({k:(str(totals[k]) if k in totals else v) for k,v in src.items()})
    result=records.audit({**candidate,'sources.csv':updated})
    old=records.audit(original)
    for k in old.keys()-{'pattern_hits','phone_occurrences','phone_rows'}:
        ensure(old[k]==result[k],'source, link or duplicate discrepancy')
    ensure(result['pattern_hits']=={'phone':142,'email':0,'number_hint':0}
           and result['phone_occurrences']=={'notice_identifier_confirmed':141,
                                              'embedded_in_reference':1},'unexpected residual')
    ensure(report_pair.inspect(original)==report_pair.inspect(candidate),'overlap changed')
    return counts,result


def occurrence_coverage(original,history,report):
    orig={r['id']:r['text'] for fn in scan.FILES for r in original[fn]}
    _,names=prepare_review.collect(original)
    names={v for v,priority in names}
    labels=[]
    for rid,a,b,role,why in history:
        ensure(not why.startswith('check ') and why!='empty address','unresolved first pass')
        if role in independent.SUPPLIER:
            labels.append(orig[rid][a:b].split(',',1)[0].strip() if role=='awarded to'
                          else orig[rid][a:b])
    ensure(len(names)==321 and names<=set(labels),'uncovered spelling')
    ensure(sum(role=='address' for _,_,_,role,_ in history)==report['original_awards'],
           'winner coverage')
    ensure(sum(role=='also written' for _,_,_,role,_ in history)==report['original_alternate_labels'],
           'alternate spelling coverage')
    ensure(sum(role=='numeric' for _,_,_,role,_ in history)==145,'numeric inventory')
    return orig


def verify_edits(orig,candidate,edits,history,report):
    # Ensure the precise pre-existing spelling, not a private key or a
    # normalized hidden alias, determines each repeated code.
    label_edits={(r,a,b) for r,a,b,role,why in history if why=='personal pattern'}
    numbers={(r,a,b) for r,a,b,role,why in history if role=='numeric' and why=='potential contact'}
    addresses={(r,a,b) for r,a,b,role,why in history if role=='address' and why=='mask'}
    explicit_names={orig[r][a:b] for r,a,b in label_edits}
    mapping={}
    details=collections.defaultdict(list)
    for e in edits:
        r,a,b=e['id'],e['start'],e['end']
        details[r].append(e['reason'])
        if e['reason']=='supplier spelling':
            ensure(e['before'] in explicit_names and
                   re.fullmatch(r'\[supplier [A-P]{16}\]',e['after']),'unverified spelling edit')
            ensure(mapping.setdefault(e['before'],e['after'])==e['after'],'inconsistent code')
        elif e['reason']=='unresolved contact number':
            ensure(e['after']=='[phone]' and (r,a,b) in numbers,'noncontact edit')
        elif e['reason']=='potential home address':
            ensure(e['after']=='[private address]' and
                   any(i==r and j<=a<b<=k for i,j,k in addresses),'non-address edit')
        else:
            ensure(False,'additional edit needs review')
    spans={(e['id'],e['start'],e['end']) for e in edits}
    ensure(len(spans)==len(edits) and label_edits|numbers<=spans,'missing or repeated edit')
    all_address_spans={(r,a+m.start(),a+m.end()) for r,a,b in addresses
                       for m in re.finditer(r'[^\n\r]+',orig[r][a:b]) if m[0].strip()}
    actual_address_spans={(e['id'],e['start'],e['end']) for e in edits
                          if e['reason']=='potential home address'}
    ensure(all_address_spans==actual_address_spans,'address coverage')
    ensure(len(mapping)==len(set(mapping.values())),'repeated code')
    ensure(report.get('sensitive_numeric_edits',0)==len(numbers)==3
           and report.get('supplier_label_changes')==len(label_edits)
           and report.get('supplier_code_outside_label',0)==
           sum(e['reason']=='supplier spelling' for e in edits)-len(label_edits),
           'occurrence count mismatch')
    after={r['id']:r['text'] for fn in scan.FILES for r in candidate[fn]}
    for spelling,code in mapping.items():
        pattern=re.compile(r'(?<!\w)'+re.escape(spelling)+r'(?!\w)')
        for rid,body in orig.items():
            ensure(code not in body and len(pattern.findall(body))==after[rid].count(code),
                   'new spelling link')
    return details


def covered_holds(original,after,orig,edits):
    ensure(not any(x[-1].startswith('hold ') for x in after),'candidate exposure')
    records_by_id=collections.defaultdict(list)
    for e in edits:
        records_by_id[e['id']].append(e)
    resolved=[]
    for idx,(rid,j,offset,rule,why) in enumerate(original):
        if not why.startswith('hold '):
            continue
        reason=RULE_MAPPING.get(why[5:])
        matches=[]
        for e in records_by_id[rid]:
            if e['reason']!=reason:
                continue
            text=orig[rid]
            if j<0:
                if e['start']==offset:
                    matches.append(e['start'])
                continue
            position=independent._plain(text[:e['start']])
            if len(position.split('\n'))-1!=j:
                continue
            if rule=='possible_phone' and len(position.rsplit('\n',1)[-1])!=offset:
                continue
            if rule in ('free_pair','initials','legal_ending'):
                left=position.rsplit('\n',1)[-1]
                body=(left.partition(':')[2] if ':' in left else left).lstrip()
                if not len(body)<=offset<len(body)+len(independent._plain(e['before'])):
                    continue
            if rule in ('possible_person_label','ambiguous_award_prefix','possible_person_alternate'):
                body=list(independent._line_parts(independent._plain(text)))[j][1]
                if not body.startswith(independent._plain(e['before'])):
                    continue
            matches.append(e['start'])
        ensure(len(matches)==1,'original issue not accounted for uniquely')
        resolved.append((idx,matches[0]))
    return resolved


def prepare():
    original=source.original()
    encoder=source.tools()
    lex=scan.vocabulary()
    lengths=source.lengths(original,encoder)
    candidate,edits,history=scan.propose(original,lex,encoder)
    report=independent.verify(original,candidate,edits)
    compare_counts(report)
    orig=occurrence_coverage(original,history,report)
    details=verify_edits(orig,candidate,edits,history,report)
    for fn in scan.FILES:
        for r,s in zip(original[fn],candidate[fn]):
            ensure(s['cleaned']==r['cleaned']+list(dict.fromkeys(details.get(r['id'],[]))),
                   'unexplained cleaning history')
    before=(reconcile.reconcile(original,lex,report,history,original,'original_')+
            screen_text.screen(original,lex))
    after=(reconcile.reconcile(candidate,lex,report,history,original)+
           screen_text.screen(candidate,lex))
    resolved=covered_holds(before,after,orig,edits)
    totals=source.lengths(candidate,encoder)
    counts,structure=adjusted(original,candidate)
    rates={s:[report.get('edited_'+s,0),report.get('original_rows_'+s,0)] for s in GROUPS}
    audit=dict(original=lengths,proposed=totals,coverage=structure,groups=rates,
               source_totals=counts,independent=report,resolved=len(resolved))
    files={fn:lines(candidate[fn]) for fn in scan.FILES}
    files.update({'observations.jsonl':lines(history),'edits.jsonl':lines(edits),
                  'before.jsonl':lines(before),'after.jsonl':lines(after),
                  'resolved.jsonl':lines(resolved),'comparison.json':encoded(audit)})
    manifest=encoded(dict(use='private review only',revision=records.REVISION,original=records.MANIFEST,
                          scripts={s:sha(Path(__file__).with_name(s+'.py').read_bytes())
                                   for s in MODULES},
                          files={k:[len(v),sha(v)] for k,v in files.items()}))
    files['manifest.json']=manifest
    return files,audit


def retain(files,*,check=False):
    ensure(set(files)=={*scan.FILES,'observations.jsonl','edits.jsonl','before.jsonl','after.jsonl',
                        'resolved.jsonl','comparison.json','manifest.json'},'incomplete private bundle')
    expected={k:[len(v),sha(v)] for k,v in files.items() if k!='manifest.json'}
    ensure(json.loads(files['manifest.json'])['files']==expected,'manifest mismatch')
    folder=source.directory(source.base()/('candidate-'+sha(files['manifest.json'])),create=not check)
    for name in [*sorted(expected),'manifest.json']:
        b=files[name]
        if check:
            ensure(source.read_local(folder/name,len(b))==b,'rerun differs')
        else:
            source.write_once(folder/name,b)
    ensure({p.name for p in folder.iterdir()}==set(files),'unexpected review files')


def main():
    os.umask(0o077)
    parser=argparse.ArgumentParser()
    state=parser.add_mutually_exclusive_group()
    state.add_argument('--retain-private',action='store_true')
    state.add_argument('--check-existing',action='store_true')
    args=parser.parse_args()
    files,audit=prepare()
    if args.retain_private or args.check_existing:
        retain(files,check=args.check_existing)
    print('Review only. No study clearance.')
    print('Original flags addressed',audit['resolved'],'edits',audit['independent']['edits'],
          'rows',audit['independent']['edited_rows'])
    print('Tokens',audit['proposed'],'edited and total rows',audit['groups'])
    if args.check_existing:
        print('All private files and manifest reproduced byte for byte.')


if __name__=='__main__':
    try:
        main()
    except Exception as error:
        import traceback
        lines_seen=[x.lineno for x in traceback.extract_tb(error.__traceback__)][-3:]
        sys.exit('HOLD during private review '+type(error).__name__+' '+str(lines_seen))
