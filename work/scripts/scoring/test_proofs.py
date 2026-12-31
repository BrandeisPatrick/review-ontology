"""Artificial ordinal metadata only. No question text or provider output."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conditions import InvalidTrials, roster_id
from proofs import Account, Verification, allocation_id, inspect
from test_conditions import catalog


class Proofs(unittest.TestCase):
    def setUp(self):
        self.make_fixture()

    def make_fixture(self, long_size=3):
        self.items, self.accounts, self.reviews = [], {}, {}
        self.source = dict(revision='fixture',practice=frozenset(str(i) for i in range(1242)),
                           main=frozenset(str(i) for i in range(2717)),copies=())
        self.cohort=[]
        for i,row in enumerate(catalog(long_size)):
            # Generate ordinal labels only. Distinct per item and per role.
            base = 4*i + (0 if i<60 else 1242)
            n = 0 if row.kind=='missing' else max(1,len(row.omit))
            rec = tuple(str(base+k) for k in range(n))
            q=row.item
            ids=frozenset(('s'+q,))
            self.items.append(replace(row,omit=rec) if row.omit else row)
            self.accounts[q]=Account(q,ids,ids if row.omit else frozenset(),frozenset(rec),'key'+q)
            if row.split=='hidden' and row.omit:
                self.cohort.append(q)
        self.roster=roster_id(self.items)
        self.new_fixture_reviews()

    def new_fixture_reviews(self):
        # Fresh artificial rows for the new input, never re-label a prior verification.
        self.reviews={}
        bound=self.bind()
        for row in self.items:
            q=row.item
            for size in (['practice','main'] if row.split=='practice' else ['main']):
                absent=True if row.kind=='missing' else None
                self.reviews[q,size]=Verification(q,size,'key'+q,bound,True,absent,absent,
                                                 False if row.omit else None)

    def bind(self):
        return allocation_id(self.items,self.accounts.values(),**self.source)

    def check(self,archived=None):
        return inspect(self.items,self.accounts.values(),self.reviews.values(),**self.source,
                       expected_roster=self.roster,expected_allocation=archived or self.bind())

    def test_complete_ordinal_roster_and_rebinding(self):
        report=self.check()
        self.assertEqual(report['hidden_answers_supported'],200)
        self.assertEqual(report['hidden_distinct_linked_support'],95)
        self.assertEqual(report['suppliers_across_splits'],0)
        self.assertEqual(report['hidden_suppliers_over_two'],0)
        saved=self.bind()
        self.accounts['0']=replace(self.accounts['0'],suppliers=frozenset())
        with self.assertRaises(InvalidTrials):
            self.check(saved)
        self.new_fixture_reviews()
        self.assertEqual(self.check()['unchecked_supplier_scope'],0)
        self.accounts['0']=replace(self.accounts['0'],suppliers=None)
        self.new_fixture_reviews()
        self.assertEqual(self.check()['unchecked_supplier_scope'],1)

    def test_supplier_in_other_roles_or_missing_question(self):
        for i,q in enumerate(('60','229','259'),1):
            row=self.accounts[q]
            self.accounts[q]=replace(row,suppliers=row.suppliers | {'s0'})
            self.new_fixture_reviews()
            result=self.check()
            self.assertEqual(result['suppliers_across_splits'],1)
            self.assertEqual(result['hidden_suppliers_over_two'],int(i>2))

    def test_missing_or_failed_answer_search_at_one_size(self):
        k='59','main'
        before=self.reviews[k]
        self.reviews[k]=replace(before,absence_program=None)
        self.assertEqual(self.check()['incomplete_answer_checks'],1)
        self.reviews[k]=replace(before,absence_helper=False)
        self.assertEqual(self.check()['failed_answer_checks'],1)
        del self.reviews[k]
        self.assertEqual(self.check()['missing_verifications'],1)

    def test_main_only_peer_requires_a_check_after_expansion(self):
        q='18'
        hidden=self.cohort[0]
        a=min(self.accounts[q].records)
        b=min(self.accounts[hidden].records)
        self.source['copies']=(frozenset((a,b)),)
        self.new_fixture_reviews()
        result=self.check()
        self.assertEqual(result['possible_cross_split_records'],1)
        self.assertEqual(result['items_with_unchecked_indexed_copies'],2)
        self.assertEqual(result['reported_alternate_proofs'],0)
        for item, peer in [(q,b),(hidden,a)]:
            k=item,'main'
            self.reviews[k]=replace(self.reviews[k],inspected=frozenset((peer,)))
        self.assertEqual(self.check()['items_with_unchecked_indexed_copies'],0)
        k=hidden,'main'
        self.reviews[k]=replace(self.reviews[k],alternate_survives=True)
        self.assertEqual(self.check()['reported_alternate_proofs'],1)
        self.assertEqual(self.check()['hidden_linked_with_structural_checks'],94)

    def test_missing_review_with_main_only_peer(self):
        q=self.cohort[0]
        a=min(self.accounts[q].records)
        b='2716'
        self.source['copies']=(frozenset((a,b)),)
        self.new_fixture_reviews()
        del self.reviews[q,'main']
        result=self.check()
        for field in ('missing_verifications','incomplete_answer_checks',
                      'items_with_unchecked_indexed_copies','unresolved_alternate_proofs'):
            self.assertEqual(result[field],1)
        self.assertEqual(result['hidden_linked_with_structural_checks'],94)

    def test_stale_row_rejected_after_new_revision_or_copy_inventory(self):
        previous=self.reviews['18','practice']
        for change in (dict(revision='next'),dict(copies=(frozenset(('0','1')),))):
            with self.subTest(change=change):
                restored=dict(self.source)
                self.source.update(change)
                self.new_fixture_reviews()
                self.reviews['18','practice']=previous
                with self.assertRaisesRegex(InvalidTrials,'different allocation'):
                    self.check()
                self.source=restored

    def test_floors_are_indicators_only(self):
        for n in (49,50):
            for i,q in enumerate(self.cohort):
                ids=frozenset(('firm'+str(i%n),))
                self.accounts[q]=replace(self.accounts[q],suppliers=ids,support=ids)
            self.new_fixture_reviews()
            result=self.check()
            self.assertEqual(result['hidden_distinct_linked_support'],n)
            self.assertEqual(result['current_linked_suppliers_below_50'],n<50)
            self.assertEqual(result['hidden_suppliers_over_two'],0)
        for i in range(51):
            del self.reviews[str(i+60),'main']
            if i>=49:
                result=self.check()
                self.assertEqual(result['hidden_answers_supported'],199-i)
                self.assertEqual(result['current_support_below_150'],i==50)
                self.assertEqual(result['missing_verifications'],i+1)

    def test_unknown_links_add_no_credit(self):
        q=self.cohort[0]
        self.accounts[q]=replace(self.accounts[q],support=None)
        self.new_fixture_reviews()
        result=self.check()
        self.assertEqual(result['hidden_distinct_linked_support'],94)
        self.assertEqual(result['unverified_link_support'],1)

    def test_unplanned_sources_keys_and_omissions(self):
        q=self.cohort[0]
        a=self.accounts[q]
        for records, reason in [(frozenset(('outside',)),'outside assigned input'),
                                (frozenset(('1','2')),'omission targets differ')]:
            self.accounts[q]=replace(a,records=records)
            self.new_fixture_reviews()
            with self.assertRaisesRegex(InvalidTrials,reason):
                self.check()
        self.accounts[q]=a
        self.new_fixture_reviews()
        k=q,'main'
        self.reviews[k]=replace(self.reviews[k],key_digest='different')
        with self.assertRaisesRegex(InvalidTrials,'different key'):
            self.check()

    def test_shortcut_status_is_separate_from_answer_support(self):
        for status in (True,None):
            index=int(self.cohort[0])
            self.items[index]=replace(self.items[index],shortcut=status)
            result=self.check()
            self.assertEqual(result['hidden_answers_supported'],200)
            self.assertEqual(result['hidden_linked_with_structural_checks'],94)
            self.assertEqual(result['hidden_distinct_linked_support'],94)

    def test_counts_only_and_source_binding(self):
        saved=self.bind()
        self.assertTrue(all(type(x) in (int,bool) for x in self.check().values()))
        self.source['revision']='other'
        with self.assertRaises(InvalidTrials):
            self.check(saved)


if __name__=='__main__':
    unittest.main()
