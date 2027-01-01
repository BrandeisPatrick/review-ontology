"""Offline audit of the proposed first-round challenge bytes.

No file or network access, model, dispatch, request logs or approval path.
Inputs must be supplied independently within the private validator's view.
Do not export views, digests, reconstructed bytes or item-level findings.
"""
from dataclasses import dataclass
from hashlib import sha256
import json

from conditions import InvalidTrials, check, identifier
from receipts import prepare


@dataclass(frozen=True, repr=False)
class Visible:
    id: str
    text: str


@dataclass(frozen=True, repr=False)
class Prompt:
    item: str
    question: str
    key_digest: str


@dataclass(frozen=True, repr=False)
class View:
    practice: tuple[Visible, ...]
    main: tuple[Visible, ...]
    prompts: tuple[Prompt, ...]
    instruction: str
    max_output: int


def _encode(value):
    try:
        return json.dumps(value, ensure_ascii=False, allow_nan=False,
                          sort_keys=True, separators=(',', ':')).encode('utf-8')
    except (ValueError, TypeError, OverflowError):
        raise InvalidTrials('invalid encoding in projected inputs') from None


def _digest(value):
    return sha256(_encode(value)).hexdigest()


def _settings(view):
    # An offline candidate for the known Messages surface. No default text or
    # output limit. Those still need independent review before any real use.
    check(type(view) is View and type(view.max_output) is int and view.max_output > 0
          and type(view.instruction) is str and bool(view.instruction.strip()),
          'invalid instructions or limit')
    return dict(model='claude-haiku-5-5', system=view.instruction, max_tokens=view.max_output,
                output_config={'effort':'low'}, thinking={'type':'disabled'})


def settings_id(view):
    return _digest(('challenge-settings-v1', _settings(view)))


def _records(rows):
    check(type(rows) is tuple, 'invalid projected input')
    result = {}
    for row in rows:
        check(type(row) is Visible and type(row.id) is str and identifier(row.id)
              and row.id not in result and type(row.text) is str and bool(row.text.strip()),
              'invalid or repeated projected record')
        result[row.id] = row.text
    return result


def _parts(view):
    settings = settings_id(view)
    practice, main = _records(view.practice), _records(view.main)
    check(all(main.get(i) == text for i, text in practice.items()), 'inconsistent practice view')
    prompts = {}
    check(type(view.prompts) is tuple, 'invalid prompt inventory')
    for p in view.prompts:
        check(type(p) is Prompt and type(p.item) is str and identifier(p.item)
              and p.item not in prompts and type(p.question) is str and bool(p.question.strip())
              and type(p.key_digest) is str and identifier(p.key_digest),
              'invalid or repeated prompt')
        prompts[p.item] = (p.question, p.key_digest)
    identity = _digest(('visible-inputs-v1', settings, list(practice.items()),
                        list(main.items()), sorted(prompts.items())))
    return identity, practice, main, prompts


def view_id(view):
    """For prior independent archival only. This is not a proof of source authenticity."""
    return _parts(view)[0]


def _expected_hash(view, question, evidence, records):
    # Reconstruct exactly the approved inner user content. An omitted row,
    # source metadata, question IDs and proof annotations are never rendered.
    rows = [dict(id=i, text=records[i]) for i in evidence]
    content = _encode(dict(question=question, records=rows)).decode('utf-8')
    return _digest(dict(**_settings(view), messages=[dict(role='user', content=content)]))


def audit(items, accounts, plan, view, *, expected_view, expected_manifest,
          revision, practice, main, copies):
    """Cross-check frozen visible inputs against a separately prepared trial plan."""
    items, accounts = tuple(items), tuple(accounts)
    original = prepare(items, accounts, plan, revision=revision, practice=practice,
                       main=main, copies=copies)
    check(type(expected_manifest) is str and original.digest == expected_manifest,
          'trial manifest changed')
    binding, small, full, texts = _parts(view)
    check(type(expected_view) is str and binding == expected_view, 'archived view changed')
    check(plan.settings_hash == settings_id(view), 'inconsistent settings')
    check(frozenset(small) == practice and tuple(full) == plan.order,
          'inconsistent visible inventory or order')
    check({k: v[1] for k, v in texts.items()} == {a.item:a.key_digest for a in accounts},
          'prompt and proof inventories differ')
    practice_ids = {i.item for i in items if i.split == 'practice'}
    small_index = {key:j for j,key in enumerate(small)}
    count = dual = empty = 0
    for r in plan.requests:
        question = texts[r.item][0]
        check(sha256(question.encode('utf-8')).hexdigest() == r.question_hash,
              'question bytes changed')
        # prepare() already checked the exact remaining record IDs and main order.
        check(_expected_hash(view, question, r.evidence, full) == r.body_hash,
              'body differs from expected projection')
        if r.item in practice_ids:
            remaining = sorted(r.evidence, key=small_index.__getitem__)
            check(_expected_hash(view, question, remaining, small) == r.body_hash,
                  'practice request differs between input sizes')
            dual += 1
        count += 1
        empty += r.omitted is None
    return dict(questions=len(texts), conditions=count, without_records=empty,
                practice_conditions_checked_twice=dual, planned_slots=len(original.slots),
                duplicate_question_texts=len(texts)-len({v[0] for v in texts.values()}),
                duplicate_payloads=count-len({r.body_hash for r in plan.requests}))
