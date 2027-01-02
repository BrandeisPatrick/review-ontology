"""Count the fewest named-firm timeline questions compatible with maximum fill."""
from notice_view import require, MOTIFS
import fit
import pool
import summary
import check_frontier


def minimum(rows,claims):
    selected,floor,maximum,cap=fit.optimize(rows,claims,minimize_age=True)
    total=sum(claims[i]['op']=='age' for _,i in selected)
    hidden=sum(claims[i]['op']=='age' and s=='hidden' for s,i in selected)
    require(check_frontier.verify(rows,claims,selected,floor,maximum,cap,total,hidden) is True)
    result=summary.describe(rows,claims,selected,floor,maximum,cap)
    require(total<=81 and hidden<=65 and 0<=total-hidden<=16)
    mix=result['witness']
    require(hidden==mix['hidden']['operations'].get('age',0) and
            total-hidden==mix['practice']['operations'].get('age',0))
    result['minimum_timelines']=total
    result['minimum_hidden_at_total']=hidden
    return result


def comparison(rows,old,new):
    eligible={c['refs'][0] for c in old if fit.CATEGORY[c['op']]=='prose'}
    require(all(c['op'] in MOTIFS and c['refs'][0] not in eligible for c in new))
    extra={c['refs'][0] for c in new}
    # A previous link request and a new prose request cannot use one row together.
    anchors={c['refs'][0] for c in old if c['op'].startswith('supplier_')}
    require(len(eligible)==35)
    original=minimum(rows,old)
    require(original['filled']==255 and original['required_floor']==50 and
            original['minimum_timelines']<=62)
    combined=minimum(rows,old+new) if extra else original
    require(original['filled']<=combined['filled']<=min(260,255+len(extra)))
    if combined['filled']==original['filled']:
        require((combined['minimum_timelines'],combined['minimum_hidden_at_total'])<=
                (original['minimum_timelines'],original['minimum_hidden_at_total']))
    require(combined['required_floor']==50 and
            combined['resource_pools']['hidden']['prose']==35+len(extra))
    firms={q:set() for q in fit.QUOTAS}
    for item in old+new:
        for s in ('practice','hidden') if item['small'] else ('hidden',):
            firms[s,fit.CATEGORY[item['op']]].add(rows[item['refs'][0]]['firm'])
    concentration=pool.single_firm(firms)
    require(252<=concentration<=260 and (concentration<260 or combined['filled']==260))
    return dict(earlier=original,expanded=combined,distinct_firm_capacity=concentration,
                new_prose_also_link_starts=len(extra & anchors))
