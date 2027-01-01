"""Invented ordinals only. No study questions, data, settings, storage or calls."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conditions import InvalidTrials
from payloads import Prompt, View, Visible, audit, settings_id, view_id
from receipts import Plan, Request, prepare
import test_proofs


def digest(raw):
    return sha256(raw).hexdigest()


def encoded(value):
    # Build the fixtures separately from the validator. Dicts are in sorted order.
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode()


class Projections(unittest.TestCase):
    def setUp(self):
        self.fixture(3)

    def fixture(self, width):
        f = self.f = test_proofs.Proofs()
        f.make_fixture(width)
        texts = tuple(Visible(str(i), f'τ — "x"\\{i}\n') for i in range(2717))
        q = tuple(Prompt(i.item, '£∑'+i.item, f.accounts[i.item].key_digest) for i in f.items)
        self.view = View(texts[:1242], texts, q, 'Ω', 11)
        self.pinned = view_id(self.view)
        req = []
        self.shells = []
        for item, row in zip(f.items, q, strict=True):
            for omitted in item.conditions():
                remaining = sorted((set(item.omit)-{omitted}) if omitted is not None else (), key=int)
                visible = [{'id':j,'text':texts[int(j)].text} for j in remaining]
                inner = {'question':row.question,'records':visible}
                body = {'max_tokens':11,'messages':[{'content':encoded(inner).decode(),'role':'user'}],
                        'model':'claude-haiku-5-5','output_config':{'effort':'low'},
                        'system':'Ω','thinking':{'type':'disabled'}}
                self.shells.append(body)
                req.append(Request(item.item, omitted, tuple(remaining),
                                   digest(row.question.encode()), digest(encoded(body))))
        self.plan = Plan(f.roster, f.bind(), 'ordinal', settings_id(self.view),
                         tuple(x.id for x in texts), tuple(req))
        self.pin = self.seal(self.plan)

    def seal(self, plan):
        return prepare(self.f.items, self.f.accounts.values(), plan, **self.f.source).digest

    def run_audit(self, plan=None, view=None, *, new_plan=False, new_view=False):
        plan = self.plan if plan is None else plan
        view = self.view if view is None else view
        return audit(self.f.items, self.f.accounts.values(), plan, view,
                     expected_manifest=self.seal(plan) if new_plan else self.pin,
                     expected_view=view_id(view) if new_view else self.pinned, **self.f.source)

    def swap(self, k, **kwargs):
        rows = list(self.plan.requests)
        rows[k] = replace(rows[k], **kwargs)
        return replace(self.plan, requests=tuple(rows))

    def test_complete_both_extremes(self):
        for width, slots in [(3,1488),(4,1602)]:
            self.fixture(width)
            self.assertEqual(self.run_audit(),dict(questions=260, conditions=slots//3,
                without_records=220, practice_conditions_checked_twice=50+32+8*width,
                planned_slots=slots, duplicate_question_texts=0, duplicate_payloads=0))

    def test_body_cannot_relabel_omitted_or_metadata(self):
        k = next(k for k,r in enumerate(self.plan.requests) if len(r.evidence)==2)
        shell = self.shells[k]
        inner = json.loads(shell['messages'][0]['content'])
        rows = inner['records']
        for unwanted in [rows[::-1], rows[:1], rows+[dict(id=self.plan.requests[k].omitted,text='x')],
                         [dict(rows[0],label='x'),rows[1]], [dict(rows[0],text='τ'),rows[1]]]:
            modified = dict(shell, messages=[dict(content=encoded(dict(inner,records=unwanted)).decode(),
                                                role='user')])
            with self.assertRaisesRegex(InvalidTrials,'body differs'):
                self.run_audit(self.swap(k, body_hash=digest(encoded(modified))), new_plan=True)

    def test_zero_evidence_and_envelope(self):
        shell = self.shells[0]
        self.assertIsNone(self.plan.requests[0].omitted)
        visible = json.loads(shell['messages'][0]['content'])
        def substitute(**fields):
            content = encoded(dict(visible,**fields)).decode('utf-8')
            return encoded(dict(shell,messages=[dict(content=content,role='user')]))
        for raw in [substitute(records=[dict(id='0',text='x')]), substitute(answer='x'),
                    substitute(question='changed'), substitute(omitted='x'),
                    encoded(dict(shell, messages=[dict(role='user', content='{}')])),
                    encoded(dict(shell, system='X')), encoded(dict(shell, temperature=0)),
                    encoded(dict(shell, max_tokens=12)), encoded(dict(shell, tools=[])),
                    encoded(shell)+b'\n', json.dumps(shell, separators=(',', ':')).encode()]:
            with self.assertRaisesRegex(InvalidTrials,'body differs'):
                self.run_audit(self.swap(0,body_hash=digest(raw)),new_plan=True)

    def test_question_and_settings_hashes(self):
        with self.assertRaisesRegex(InvalidTrials,'question bytes'):
            self.run_audit(self.swap(0,question_hash=digest(b'X')),new_plan=True)
        with self.assertRaisesRegex(InvalidTrials,'inconsistent settings'):
            self.run_audit(replace(self.plan,settings_hash=digest(b'X')),new_plan=True)

    def test_binding_and_hidden_unsent_inventory(self):
        v = self.view
        last = v.prompts[-1]
        self.assertEqual(self.f.items[-1].kind,'missing')
        with self.assertRaisesRegex(InvalidTrials,'manifest changed'):
            self.run_audit(replace(self.plan, run='other'))
        v2 = replace(v,prompts=v.prompts[:-1]+(replace(last,question='changed'),))
        with self.assertRaisesRegex(InvalidTrials,'archived view'):
            self.run_audit(view=v2)
        for change in [v.prompts[:-1],v.prompts[:-1]+(replace(last,key_digest='changed'),)]:
            with self.assertRaisesRegex(InvalidTrials,'proof inventories'):
                self.run_audit(view=replace(v,prompts=change),new_view=True)
        v3 = replace(v,prompts=v.prompts[:-1]+(replace(last,question=v.prompts[0].question),))
        self.assertEqual(self.run_audit(view=v3,new_view=True)['duplicate_question_texts'],1)

    def test_views_have_consistent_record_bytes_and_required_order(self):
        v = self.view
        r = next(r for r in self.plan.requests if len(r.evidence)==2)
        a,b = map(int,r.evidence)
        small = list(v.practice)
        small[a],small[b] = small[b],small[a]
        with self.assertRaisesRegex(InvalidTrials,'between input sizes'):
            self.run_audit(view=replace(v,practice=tuple(small)),new_view=True)
        with self.assertRaisesRegex(InvalidTrials,'inconsistent practice'):
            view_id(replace(v,practice=(replace(v.practice[0],text='x'),)+v.practice[1:]))
        for view in [replace(v, practice=v.practice[:-1]), replace(v, main=v.main[::-1])]:
            with self.assertRaisesRegex(InvalidTrials,'inventory or order'):
                self.run_audit(view=view,new_view=True)

    def test_blank_invalid_or_extra_data(self):
        v = self.view
        for change in [dict(instruction=' '),dict(max_output=True),dict(max_output=-1),
                       dict(prompts=v.prompts*2),dict(prompts=(replace(v.prompts[0],question=' '),)),
                       dict(main=v.main+v.main[:1]),dict(main=({'id':'1','text':'2','extra':3},)),
                       dict(instruction='x\ud800')]:
            with self.assertRaises(InvalidTrials):
                view_id(replace(v,**change))

    def test_no_data_in_reprs_or_errors(self):
        self.assertNotIn('£', repr(self.view.prompts[0]))
        self.assertNotIn('Ω', repr(self.view))
        self.assertNotIn('τ', repr(self.view.practice[0]))
        with self.assertRaises(InvalidTrials) as err:
            self.run_audit(view=replace(self.view, instruction='changed-Ω'))
        self.assertNotIn('Ω',str(err.exception))


if __name__ == '__main__':
    unittest.main()
