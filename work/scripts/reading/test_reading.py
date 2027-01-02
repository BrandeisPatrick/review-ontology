"""Only ordinal identifiers and invented dispositions. No benchmark input."""
from dataclasses import replace
import hashlib
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reading import Draft, Context, Reading, InvalidReading, bind, checks, inspect, RECIPES, receipt_digest, start_types


def opaque(n):
    return hashlib.sha256(str(n).encode('ascii')).hexdigest()


def ctx():
    return Context(*(opaque(i) for i in range(7)))


def draft(n,kind='field',forms=1,both=False,facets=()):
    recipe={'field':'register_end','prose':'term','two':'supplier_date','longer':'supplier_pair',
            'collection':'fiscal_total','missing':'absent_year'}[kind]
    facets=tuple(sorted(set(facets)|RECIPES[recipe][1]))
    return Draft(opaque(('case',n)),opaque('writer'),opaque(('lineage',n)),
                 tuple(opaque(('wording',n,j)) for j in range(forms)),
                 opaque(('target',n)),opaque(('source',n)),opaque(('roles',n)),
                 kind,facets,both,recipe,start_types(recipe)[0],'work' in facets)


def synthetic_receipt(row,**updates):
    entry=replace(row,**updates)
    return replace(entry,receipt=receipt_digest(entry))


def reviewed(inputs,context=None):
    context=context or ctx()
    batch=bind(context,inputs)
    result=[]
    for d in inputs:
        for size in (('main','practice') if d.both_views else ('main',)):
            for v in range(len(d.request_digests)):
                states=tuple((k,'supported') for k in checks(d,v))
                key=(d.candidate,size,v)
                result.append(synthetic_receipt(Reading(batch,d.candidate,context.reader,size,v,
                    opaque(('audit',key)),opaque(('documentation',key)),states)))
    return result


def report(inputs,readings,context=None):
    c=context or ctx()
    return inspect(c,inputs,readings,expected_batch=bind(c,inputs))


class ReaderBookkeeping(unittest.TestCase):
    def setUp(self):
        self.d=draft(1,'field',3,True,('work','register'))
        self.all=[self.d,draft(2,'missing',1,False,('payments',))]
        self.rows=reviewed(self.all)

    def test_multiple_sources_and_requests(self):
        summary=report(self.all,self.rows)
        self.assertEqual(summary['expected_readings'],7)
        self.assertEqual(summary['positive_reviews'],1)
        self.assertEqual(summary['reviewed_leads'],1)
        self.assertEqual(summary['all_leads_await_formal_search'],1)
        self.assertNotIn('pass',summary)
        self.assertNotIn('verified_absence',summary)
        self.assertNotIn('independent_value',checks(self.all[1],0))

    def test_only_proposed_forms_count(self):
        entries=[draft(1,'field'),draft(2,'field',3)]
        summary=report(entries,reviewed(entries))
        self.assertEqual((summary['drafts'],summary['expected_readings']),(2,4))

    def test_independent_source_views(self):
        summary=report(self.all,[r for r in self.rows if r.view=='main'])
        self.assertEqual(summary['missing_readings'],3)
        self.assertEqual(summary['drafts_with_open_checks'],1)
        self.assertEqual(summary['reviewed_leads'],1)
        self.assertEqual(summary['positive_reviews'],0)

    def test_missing_case_is_never_a_review(self):
        summary=report(self.all,[])
        self.assertEqual(summary['complete_without_objection'],0)
        self.assertEqual(summary['drafts_with_open_checks'],2)
        self.assertEqual(summary['missing_readings'],7)

    def test_old_proof_does_not_bind(self):
        for key in ('target','author','origin','evidence','parties','candidate'):
            other=replace(self.d,**{key:opaque('new')})
            with self.assertRaises(InvalidReading):
                report([other,self.all[1]],self.rows)
        for other in (replace(self.d,kind='two'),replace(self.d,both_views=False),
                      replace(self.d,facets=('register',)),
                      replace(self.d,request_digests=self.d.request_digests[::-1])):
            with self.assertRaises(InvalidReading):
                report([other,self.all[1]],self.rows)

    def test_known_history_is_pinned(self):
        for key in ('protocol','main','practice','reference','isolation','reader','authorization'):
            c=replace(ctx(),**{key:opaque('new')})
            with self.assertRaises(InvalidReading):
                report(self.all,self.rows,c)
        with self.assertRaises(InvalidReading):
            inspect(ctx(),self.all,[],expected_batch=opaque('wrong'))

    def test_order_of_responses_and_inputs(self):
        self.assertEqual(report(self.all,self.rows),report(self.all[::-1],self.rows[::-1]))

    def test_unresolved_or_missing_and_objection_same_candidate(self):
        for partial in ((),(('end_role','unresolved'),)):
            row=synthetic_receipt(self.rows[0],marks=(('field_boundaries','rejected'),)+partial)
            summary=report(self.all,[row]+self.rows[1:])
            self.assertEqual(summary['drafts_with_objections'],1)
            self.assertEqual(summary['drafts_with_open_checks'],1)
            self.assertEqual(summary['objections'],dict(field_boundaries=1))
            self.assertEqual(summary['open_marks']['end_role'],1)
            self.assertEqual(summary['complete_without_objection'],1)

    def test_known_objection_survives_another_missing_view(self):
        row=synthetic_receipt(self.rows[0],marks=(('visible_start','rejected'),))
        summary=report(self.all,[row,self.rows[-1]])
        self.assertEqual(summary['drafts_with_objections'],1)
        self.assertEqual(summary['missing_readings'],5)

    def test_same_objection_counts_once_per_case(self):
        rejected=[synthetic_receipt(r,marks=(('visible_start','rejected'),)) for r in self.rows]
        summary=report(self.all,rejected)
        self.assertEqual(summary['objections']['visible_start'],2)
        self.assertEqual(summary['reviewed_leads'],0)
        self.assertEqual(summary['positive_reviews'],0)

    def test_variant_semantics_and_field_ties(self):
        common=set(checks(self.d,0))
        variant=set(checks(self.d,2))
        self.assertTrue({'end_role','equal_value_risk','time_unit','title_independence',
                         'compatible_across_sizes'}<=common)
        self.assertEqual(variant-common,{'same_intent','same_references','same_answer_scope'})
        for n in (True,-1,3,1.5):
            with self.assertRaises(InvalidReading):
                checks(self.d,n)

    def test_review_requires_independence(self):
        with self.assertRaises(InvalidReading):
            bind(ctx(),[replace(self.d,author=ctx().reader)])
        bad=replace(self.rows[0],reader=self.d.author)
        with self.assertRaises(InvalidReading):
            report(self.all,[bad])

    def test_incorrect_view_ordinal_or_identity(self):
        for k,v in (('view','hidden'),('candidate',opaque('missing')),('trace',None),
                    ('variant',True),('variant',2),('view','practice')):
            with self.assertRaises(InvalidReading):
                report(self.all,[replace(self.rows[-1],**{k:v})])

    def test_repeated_case_reading_or_receipt(self):
        with self.assertRaises(InvalidReading):
            bind(ctx(),self.all+self.all)
        with self.assertRaises(InvalidReading):
            report(self.all,self.rows+[self.rows[0]])
        dupe=replace(self.rows[1],receipt=self.rows[0].receipt)
        with self.assertRaises(InvalidReading):
            report(self.all,[self.rows[0],dupe])

    def test_same_wording_across_drafts_affects_both(self):
        collision=replace(self.all[1],request_digests=(self.d.request_digests[1],))
        items=[self.d,collision]
        summary=report(items,reviewed(items))
        self.assertEqual(summary['drafts_with_shared_wording'],2)
        self.assertEqual(summary['complete_without_objection'],0)

    def test_malformed_drafts_held(self):
        for k,v in [('both_views',1),('kind','other'),('request_digests',()),
                    ('request_digests',self.d.request_digests*2),('facets',('work','work')),
                    ('facets',('unrecognized',)),('parties','visible text')]:
            with self.assertRaises(InvalidReading):
                bind(ctx(),[replace(self.d,**{k:v})])
        with self.assertRaises(InvalidReading):
            bind(replace(ctx(),main=ctx().practice),self.all)
        with self.assertRaises(InvalidReading):
            bind(ctx(),[])

    def test_unknown_decisions_extra_questions_and_duplicate_criteria(self):
        for marked in ((('scope','yes'),),(('new_rule','supported'),),
                       (('scope','supported'),('scope','rejected')),
                       (('positive_support','supported'),)):
            with self.assertRaises(InvalidReading):
                report(self.all,[synthetic_receipt(self.rows[-1],marks=marked)])

    def test_only_aggregate_output_even_on_error(self):
        summary=report(self.all,self.rows)
        for raw in (self.d.candidate, self.d.target, self.d.parties,
                    self.rows[0].receipt, self.rows[0].trace, ctx().reader):
            self.assertNotIn(raw,repr(summary))
            self.assertNotIn(raw,repr(self.all)+repr(self.rows)+repr(ctx()))
        with self.assertRaises(InvalidReading) as outcome:
            report(self.all,[replace(self.rows[-1],trace='untrusted text')])
        self.assertNotIn('untrusted',str(outcome.exception))

    def test_recipe_demands_and_unknowns(self):
        for recipe,(kind,needed) in RECIPES.items():
            one=replace(self.d,kind=kind,recipe=recipe,facets=tuple(needed),
                        start=start_types(recipe)[0],describes_work='work' in needed)
            self.assertIn('all_applicable_facets',checks(one,0))
            for f in needed:
                with self.assertRaises(InvalidReading):
                    bind(ctx(),[replace(one,facets=tuple(needed-{f}))])
        with self.assertRaises(InvalidReading):
            bind(ctx(),[replace(self.d,recipe='unknown')])
        with self.assertRaises(InvalidReading):
            bind(ctx(),[replace(self.d,recipe='register_gap')])

    def test_reused_private_trace(self):
        second=synthetic_receipt(self.rows[1],trace=self.rows[0].trace)
        with self.assertRaises(InvalidReading):
            report(self.all,[self.rows[0],second])

    def test_cross_receipt_and_trace_in_both_orders(self):
        x=self.rows[0]
        other=synthetic_receipt(self.rows[1],trace=x.receipt)
        for pair in ([x,other],[other,x]):
            with self.assertRaises(InvalidReading):
                report(self.all,pair)

    def test_changed_findings_with_original_digest(self):
        for edits in (dict(marks=(('visible_start','rejected'),)),dict(view='practice'),
                      dict(variant=2),dict(trace=opaque('new'))):
            with self.assertRaises(InvalidReading):
                report(self.all,[replace(self.rows[0],**edits)])

    def test_role_specific_requirements(self):
        pair=draft(11,'longer')
        self.assertIn('two_answer_components',checks(pair,0))
        self.assertIn('register_version',checks(pair,0))
        with self.assertRaises(InvalidReading):
            checks(replace(pair,start='notice'),0)
        self.assertIn('award_roles',checks(replace(pair,start='notice',
                      facets=pair.facets+('notice',)),0))
        age=replace(draft(10,'two'),recipe='age',facets=('payments','timeline'),start='company')
        self.assertTrue({'two_answer_components','calendar_month_difference',
                        'signed_monthly_reconciliation','first_listed_positive_month'}<=set(checks(age,0)))
        with self.assertRaises(InvalidReading):
            checks(replace(age,start='notice'),0)
        with self.assertRaises(InvalidReading):
            checks(replace(pair,describes_work=True),0)

    def test_whole_size_without_a_real_roster(self):
        labels=['field','prose','two','longer','collection','missing']
        entries=[]
        for both,quotas in ((True,(8,10,16,8,8,10)),(False,(25,30,65,30,20,30))):
            for label,quota in zip(labels,quotas,strict=True):
                for _ in range(quota):
                    # Arbitrary ordinal fixtures. No prescribed choice of repeats.
                    forms=3 if 60<=len(entries)<120 else 1
                    entries.append(draft(len(entries),label,forms,both))
        readings=reviewed(entries)
        summary=report(entries,readings)
        self.assertEqual(len(entries),260)
        self.assertEqual(sum(len(d.request_digests) for d in entries),380)
        self.assertEqual(summary['expected_readings'],440)
        self.assertEqual(summary['positive_reviews'],220)
        self.assertEqual(summary['reviewed_leads'],40)
        self.assertEqual(sum(r.candidate in {d.candidate for d in entries if d.kind=='missing'}
                             for r in readings),50)


if __name__=='__main__':
    unittest.main()
