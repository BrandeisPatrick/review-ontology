"""Combined intake, witness, and independent optimization on invented rows."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import frontier
from positions import slots


def pool():
    rows=[]
    old=[]
    new=[]
    code={'field':'formed','two':'supplier_date','longer':'supplier_pair',
          'collection':'fiscal_total','prose':'passage','missing':'absent_year'}
    sources={'formed':'c','supplier_date':'tc','supplier_pair':'tcp',
             'passage':'n','fiscal_total':'pp','absent_year':'c'}
    tags={'c':('company_register','Name'),'p':('payments','Supplier'),
          't':('contracts_register','Supplier'),'n':('contracts_finder','Awarded to')}
    for f,slot in enumerate(slots(),1):
        practice=slot.side=='practice'
        op=code[slot.kind]
        refs=[]
        for kind in sources[op]:
            source,label=tags[kind]
            refs.append(len(rows))
            rows.append(dict(source=source,text=label+': Unit '+str(f),
                             flags=0,firm=f,practice=practice))
        c=dict(op=op,refs=refs,small=practice)
        if op=='passage' and practice and slot.number<5:
            new.append({**c,'op':'named'})
            new.append({**c,'op':'continuation'})
        else:
            old.append(c)
    return rows,old,new


class Combined(unittest.TestCase):
    def test_combination(self):
        rows,old,new=pool()
        proof=frontier.comparison(rows,old,new)
        first=proof['earlier']
        full=proof['expanded']
        self.assertEqual(first['filled'],255)
        self.assertEqual(full['filled'],260)
        self.assertEqual(full['witness_candidate_answers'],220)
        self.assertEqual(full['witness_unverified_absences'],40)
        self.assertEqual(full['minimum_timelines'],0)
        self.assertEqual(full['minimum_hidden_at_total'],0)
        self.assertEqual(full['witness']['hidden']['linked_firms'],95)
        self.assertEqual(proof['distinct_firm_capacity'],260)

    def test_duplicate_does_not_add(self):
        rows,old,new=pool()
        proof=frontier.comparison(rows,old,new[:2])
        self.assertEqual(proof['expanded']['filled'],256)
        with self.assertRaises(ValueError):
            frontier.comparison(rows,old,[{**next(c for c in old if c['op']=='passage'),'op':'named'}])

    def test_existing_link_start_can_only_contribute_once(self):
        rows,old,new=pool()
        idx=new[0]['refs'][0]
        f=rows[idx]['firm']
        rows.append(dict(source='company_register',text='Name: Ordinal',flags=0,
                         firm=f,practice=True))
        old.append(dict(op='supplier_date',refs=[idx,len(rows)-1],small=True))
        proof=frontier.comparison(rows,old,new)
        self.assertEqual(proof['new_prose_also_link_starts'],1)
        self.assertEqual(proof['expanded']['filled'],260)
        # An isolated collision has only one slot in either formulation.
        isolated=frontier.minimum(rows,[old[-1],new[0]])
        self.assertEqual(isolated['filled'],1)

    def test_no_double_solve(self):
        rows,old,new=pool()
        with patch.object(frontier,'minimum',wraps=frontier.minimum) as check:
            proof=frontier.comparison(rows,old,[])
            self.assertEqual(check.call_count,1)
            self.assertEqual(proof['expanded'],proof['earlier'])

    def test_required_check(self):
        rows,old,new=pool()
        with patch.object(frontier.check_frontier,'verify',return_value=False):
            with self.assertRaises(ValueError):
                frontier.comparison(rows,old,new)


if __name__=='__main__':
    unittest.main()
