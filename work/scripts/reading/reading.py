"""Review bookkeeping before selection. No data I/O, role admission or roster.

Keep all real handles and bindings private. Only the returned counts are
intended for reviewed reporting. No result here proves an answer or absence.
"""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
import re

HEX=re.compile(r'[0-9a-f]{64}')
COMMON=frozenset({
    'real_request','one_reading','visible_start','time_unit','all_parties',
    'source_version','visible_identity','no_unintended_cue','scope','all_applicable_facets',
})
KIND={
    'field':{'exact_field'},
    'prose':{'passage_meaning','notice_version','award_roles'},
    'two':{'distinct_contributions','join_roles'},
    'longer':{'distinct_contributions','join_roles','intermediate_steps'},
    'collection':{'membership','completeness','deduplication'},
    'missing':{'well_defined_target','no_false_premise','not_just_redaction'},
}
FACET={
    'work':{'describes_work','title_independence'},
    'register':{'edition','field_boundaries','end_role','equal_value_risk'},
    'payments':{'account_scope','credits','year_coverage'},
    'timeline':{'temporal_basis','history_at_date'},
    'notice':{'notice_version','award_roles'},
    'comparison':{'all_contributions','arithmetic'},
}


# Existing recipes. A new source-dependent use still needs a review of
# applicability by the authorized reader. No acceptance by inference.
RECIPES={
    'register_end':('field',{'register','work'}),
    'register_gap':('missing',{'register','work'}),
    'paid':('field',{'payments'}),
    'formed':('field',{'timeline'}),
    'age':('two',{'payments','timeline'}),
    'supplier_date':('two',{'timeline'}),
    'supplier_spend':('two',{'payments'}),
    'supplier_pair':('longer',{'payments','timeline'}),
    'supplier_total':('longer',{'payments','comparison'}),
    'fiscal_total':('collection',{'payments','comparison'}),
    'absent_year':('missing',{'payments','timeline'}),
    **{k:('prose',{'notice'}) for k in ('passage','term','continuation','named','expansion')},
}


class InvalidReading(ValueError):
    """Never interpolate a submitted identifier or value into an error."""


def _require(ok):
    if not ok:
        raise InvalidReading('Incomplete or inconsistent review metadata')


def _handle(value):
    _require(type(value) is str and HEX.fullmatch(value) is not None)


def _digest(parts):
    return sha256(json.dumps(parts,ensure_ascii=True,separators=(',',':')).encode()).hexdigest()


@dataclass(frozen=True,repr=False)
class Draft:
    candidate: str
    author: str
    origin: str                 # Earlier versions and dispositions as applicable
    request_digests: tuple[str,...]   # Primary first, then proposed variants
    target: str                 # Intended value or proposed gap, including time and units
    evidence: str               # Ordered claimed sources and all references
    parties: str                # Supplier roles, names, timing and identity support
    kind: str
    facets: tuple[str,...]      # Source and operation attributes for this candidate
    both_views: bool            # Check possible practice use against both sizes
    recipe: str                 # Existing operation, never derived from an answer
    start: str                  # Declared type of the leading evidence or target
    describes_work: bool


@dataclass(frozen=True,repr=False)
class Context:
    protocol: str
    main: str                    # Ordered masked inventory
    practice: str
    reference: str               # Restricted supplier table revision
    authorization: str           # Independent confirmation outside this program
    isolation: str               # Actual access verification outside this program
    reader: str


@dataclass(frozen=True,repr=False)
class Reading:
    batch: str
    candidate: str
    reader: str
    view: str
    variant: int
    receipt: str                 # Content address of the private record
    trace: str                   # Evidence and reasoning specific to this reading
    marks: tuple[tuple[str,str],...]  # Criterion to supported, rejected or unresolved


def start_types(recipe):
    if recipe in {'register_end','register_gap'}:
        return ('register',)
    if recipe.startswith('supplier_'):
        return ('register','notice')
    if recipe in {'formed','age','absent_year'}:
        return ('company',)
    if recipe in {'paid','fiscal_total'}:
        return ('payments',)
    return ('notice',)


def _draft(d):
    _require(type(d) is Draft and type(d.both_views) is bool)
    _require(type(d.kind) is str and d.kind in KIND)
    _require(type(d.facets) is tuple and all(type(f) is str and f in FACET for f in d.facets))
    _require(len(set(d.facets))==len(d.facets))
    _require(type(d.recipe) is str and d.recipe in RECIPES)
    kind,mandatory=RECIPES[d.recipe]
    _require(d.kind==kind and mandatory<=set(d.facets))
    _require(type(d.start) is str and d.start in start_types(d.recipe))
    _require(type(d.describes_work) is bool and d.describes_work==('work' in d.facets))
    if d.start=='notice':
        _require('notice' in d.facets)
    _require(type(d.request_digests) is tuple and d.request_digests)
    for value in (d.candidate,d.author,d.origin,d.target,d.evidence,d.parties,*d.request_digests):
        _handle(value)
    _require(len(set(d.request_digests))==len(d.request_digests))
    return (d.candidate,d.author,d.origin,d.request_digests,d.target,d.evidence,d.parties,
            d.kind,sorted(d.facets),d.both_views,d.recipe,d.start,d.describes_work)


def bind(context,drafts):
    """Bind a private batch, including access context. Archive before review."""
    _require(type(context) is Context)
    inputs=(context.protocol,context.main,context.practice,context.reference,
            context.authorization,context.isolation,context.reader)
    for value in inputs:
        _handle(value)
    _require(context.main!=context.practice)
    rows=sorted(_draft(d) for d in drafts)
    _require(rows and len({r[0] for r in rows})==len(rows))
    _require(all(r[1]!=context.reader for r in rows))
    return _digest(('review-drafts-v1',inputs,rows))


def checks(d,variant):
    """Checklist for an already bound item. A possible gap stays a lead."""
    _draft(d)
    _require(type(variant) is int and 0<=variant<len(d.request_digests))
    needs=COMMON|KIND[d.kind]
    if d.start=='register':
        needs|={'field_boundaries','register_version'}
    if d.recipe in ('supplier_pair','age'):
        needs|={'two_answer_components'}
    if d.recipe=='age':
        needs|={'first_listed_positive_month','calendar_month_difference'}
    if 'payments' in d.facets and d.kind!='missing':
        needs|={'signed_monthly_reconciliation'}
    if d.kind!='missing':
        needs|={'independent_value','positive_support'}
    if variant:
        needs|={'same_intent','same_references','same_answer_scope'}
    if d.both_views:
        needs|={'compatible_across_sizes'}
    for name in d.facets:
        needs|=FACET[name]
    return tuple(sorted(needs))


def _marks(values,expected):
    _require(type(values) is tuple)
    result={}
    for entry in values:
        _require(type(entry) is tuple and len(entry)==2)
        key,state=entry
        _require(type(key) is str and key in expected and key not in result)
        _require(type(state) is str and state in {'supported','rejected','unresolved'})
        result[key]=state
    # Retain explicit objections even in an incomplete submission.
    bad={k for k,v in result.items() if v=='rejected'}
    pending={k for k in expected if result.get(k,'unresolved')=='unresolved'}
    return bad,pending


def receipt_digest(r):
    """Recompute the canonical record digest, excluding its digest field.

    This is a consistency check. Only a trusted controller comparing with
    separately archived original bytes can verify the underlying record.
    """
    _require(type(r) is Reading)
    for value in (r.batch,r.reader,r.candidate,r.trace):
        _handle(value)
    _require(type(r.variant) is int and r.variant>=0)
    _require(type(r.view) is str and r.view in ('practice','main'))
    _require(type(r.marks) is tuple and all(type(k) is tuple and len(k)==2
             and all(type(s) is str for s in k) for k in r.marks))
    return _digest(('reading-receipt-v1',r.batch,r.candidate,r.reader,r.view,
                    r.variant,r.trace,r.marks))


def inspect(context,drafts,readings,*,expected_batch):
    """Return aggregate counts only. No choice of questions or acceptance flag."""
    _handle(expected_batch)
    drafts=tuple(drafts)
    _require(bind(context,drafts)==expected_batch)
    lookup={d.candidate:d for d in drafts}
    views={d.candidate:('main','practice') if d.both_views else ('main',) for d in drafts}
    owners={}
    for d in drafts:
        for form in d.request_digests:
            owners.setdefault(form,set()).add(d.candidate)
    repeated={c for group in owners.values() if len(group)>1 for c in group}
    cases={}
    used=set()
    for r in readings:
        _require(type(r) is Reading)
        for value in (r.batch,r.reader,r.candidate,r.receipt,r.trace):
            _handle(value)
        _require(r.batch==expected_batch and r.reader==context.reader and r.candidate in lookup)
        _require(type(r.view) is str and r.view in views[r.candidate])
        required=checks(lookup[r.candidate],r.variant)
        key=(r.candidate,r.view,r.variant)
        _require(key not in cases and {r.receipt,r.trace}.isdisjoint(used))
        _require(r.receipt!=r.trace and r.receipt==receipt_digest(r))
        used.update((r.receipt,r.trace))
        cases[key]=_marks(r.marks,required)

    required=missing=unknown=flagged=complete=positive=leads=0
    rejected=Counter()
    unresolved=Counter()
    for d in drafts:
        problems=set()
        pending=set()
        absent=False
        for view in views[d.candidate]:
            for n in range(len(d.request_digests)):
                required+=1
                row=cases.get((d.candidate,view,n))
                if row is None:
                    missing+=1
                    absent=True
                else:
                    problems.update(row[0])
                    pending.update(row[1])
        rejected.update(problems)
        unresolved.update(pending)
        incomplete=absent or bool(pending)
        unknown+=int(incomplete)
        flagged+=int(bool(problems))
        if not incomplete and not problems and d.candidate not in repeated:
            complete+=1
            leads+=int(d.kind=='missing')
            positive+=int(d.kind!='missing')
    _require(len(cases)+missing==required and complete==positive+leads)
    return dict(drafts=len(drafts),expected_readings=required,received=len(cases),
                missing_readings=missing,drafts_with_open_checks=unknown,
                drafts_with_objections=flagged,drafts_with_shared_wording=len(repeated),
                complete_without_objection=complete,positive_reviews=positive,
                reviewed_leads=leads,all_leads_await_formal_search=sum(d.kind=='missing' for d in drafts),
                objections=dict(sorted(rejected.items())),open_marks=dict(sorted(unresolved.items())))
