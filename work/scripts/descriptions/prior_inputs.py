"""Closed, immutable preparation records. The local controller only, never workers."""
import json
from collections import Counter

from fields_only import require
import execute_notices as latest
import control
import dispatch
from pool import ORIGINAL, INDEX
from resources import SECOND, CHAIN
from admission import fy, label

THIRD='760b8801d662edd7cd8892e79905c921e062a661'
REPORT='b75b4dfb215269c5aea791914ff8786cefdd24a6dfb19be976d4adb9d1b084df'
HISTORY=((control,ORIGINAL,INDEX,3036,3007),
         (dispatch,SECOND,CHAIN,599,583),
         (latest,THIRD,REPORT,63,36))
MARKS=(INDEX,CHAIN,REPORT)
LINKS={'supplier_date','supplier_spend','supplier_pair','supplier_total'}
PROSE={'term','named','continuation','expansion'}
OPS=LINKS|PROSE


def checked():
    all_files=[]
    for module,revision,checksum,_,_ in HISTORY:
        info=control.sealed_index() if module is control else module.sealed()
        require(info['commit']==revision and info['index']['report.json']['sha256']==checksum)
        all_files.append(info['index'])
    return all_files


def components(row_list,source,proposals,decisions,labels):
    claims=[]
    values={}
    for i,(item,reply) in enumerate(zip(proposals,decisions,strict=True)):
        if reply['decision'] not in ('ok','absence_pending'):
            continue
        kind=item['op']
        refs=item['refs']
        small=all(row_list[n]['practice'] for n in refs)
        require((reply['practice'] is not None)==small)
        require((reply['decision']=='absence_pending')==(kind=='absent_year'))
        claim=dict(op=kind,refs=refs,small=small)
        if kind in OPS:
            args={}
            if kind in ('supplier_pair','supplier_spend','supplier_total'):
                args['year']=label(fy(row_list[refs[1 if kind!='supplier_pair' else 2]]))
                if kind=='supplier_total':
                    args['other']=label(fy(row_list[refs[2]]))
                    require(args['year']<args['other'])
            if kind in ('named','expansion'):
                args['cue']=item['cue']
            if kind in ('term','continuation'):
                args['cue']=labels[item['group' if kind=='term' else 'cue']]
            # Keep bindings only inside the controller. No previous wording.
            values[len(claims)]=dict(origin=[source,i],args=args,answer=item['answer'])
        claims.append(claim)
    return claims,values


def load_pools(rows,keys,labels):
    all_files=checked()
    src=control.digest(control.encode(rows))
    identifiers=control.digest(control.encode(keys))
    seal=control.digest(control.source.local.read_local(
        control.source.local.base()/control.source.seal_local.NAME,8192))
    claims=[]
    values={}
    for n,((module,_,_,offered,kept),index) in enumerate(zip(HISTORY,all_files,strict=True)):
        def read(name):
            body=control.source.local.read_local(module.HISTORY/name,134217728)
            require(control.digest(body)==index[name])
            return json.loads(body)
        items=read('drafts.json')
        log=read('validation.json')
        require(items['source']==log['source']==src and items['keys']==identifiers)
        require(log['proposal']==index['drafts.json'])
        if n==0:
            require(items['seal']==seal)
        else:
            require(items['parent_report']==MARKS[n-1])
        require(len(items['ordered_proposals'])==offered)
        part,binding=components(rows,n,items['ordered_proposals'],log['ordered_decisions'],labels)
        require(len(part)==kept)
        values.update({len(claims)+i:entry for i,entry in binding.items()})
        claims.extend(part)
    counts=Counter(c['op'] for c in claims)
    require(counts['absent_year']==314 and counts['age']==564 and counts['passage']==37)
    require(len(claims)==3626 and len(values)==sum(counts[op] for op in OPS))
    return claims,values,all_files
