"""Typed input adapter for the independently specified synthetic audit.

Do not store cases in the public tree. This module has no file or model I/O.
Only a complete inventory with two matching keys may enter score_all().
"""
from collections import Counter
from fractions import Fraction as F
import json

from answers import NeedsReview, Reply, Rubric, Value, blind_decision, summarize
from comparison import Estimate, build_component, monthly_break_even
from evidence import Attempt, Delivery, Fact, Need, Piece, alias_snapshot, assess
from hops import Graph, Move, Node


OPS = (('grade',)*13 + ('ballot',) + ('repeated',)*6 + ('path',)*2 +
       ('visible',)*2 + ('cost',)*2 + ('verdict',)*3 + ('build',))
KINDS = {'money','percentage','count','year','days','date','month','company',
         'text','list','pair','missing'}


def check(condition):
    if not condition:
        raise ValueError('invalid synthetic case structure or inconsistent inventory')


def canonical(data):
    """JSON comparison keeps booleans distinct from integer values."""
    return json.dumps(data, ensure_ascii=False, sort_keys=True,
                      separators=(',', ':'), allow_nan=False).encode('utf-8')


def parse(data):
    def unique(pairs):
        obj = dict(pairs)
        check(len(obj) == len(pairs))
        return obj

    def reject(_):
        raise ValueError('use integers or decimal strings only')

    return json.loads(data.decode('utf-8'), object_pairs_hook=unique,
                      parse_float=reject, parse_constant=reject)


def _fields(x, *names):
    check(type(x) is dict and x.keys() == set(names))


def _rational(x):
    check(type(x) in (int, str))
    return F(x)


def _text(x):
    return str(x) if x is not None else None


def _value(entry):
    check(type(entry) is list and len(entry)==2)
    kind, data = entry
    check(kind in KINDS)
    if kind in ('pair','list'):
        check(type(data) is list)
        data = tuple(_value(x) for x in data)
    else:
        check(type(data) in (int, str, type(None)))
    return Value(kind, data)


def _rubric(aliases):
    check(type(aliases) is list)
    for entry in aliases:
        check(type(entry) is list and len(entry)==2 and type(entry[1]) is list and entry[1]
              and all(type(s) is str for s in entry[1]))
    return Rubric(tuple((k,tuple(s)) for k,s in aliases))


def run_one(op, data):
    """Compute the specified output vector. Never consult expected values."""
    if op == 'grade':
        _fields(data, 'key', 'reply', 'aliases')
        key, reply = _value(data['key']), _value(data['reply'])
        rubric = _rubric(data['aliases'])
        rubric.normalize(key)
        try:
            result = rubric.score(key, reply)
        except NeedsReview:
            return {'review': True}
        return {'correct': result.correct, 'abstained': result.abstained,
                'recall': _text(result.item_recall)}
    if op == 'ballot':
        _fields(data, 'votes')
        check(type(data['votes']) is list)
        return {'correct': blind_decision(tuple(data['votes']))}
    if op == 'repeated':
        _fields(data, 'key', 'replies', 'builds', 'aliases')
        check(type(data['builds']) is list and type(data['replies']) is list)
        builds = tuple(data['builds'])
        slots = [(b,k) for b in builds or ('control',) for k in (1,2,3)]
        replies = tuple(Reply(b,k,_value(v)) for (b,k),v in
                        zip(slots,data['replies'],strict=True))
        result = summarize(_rubric(data['aliases']), _value(data['key']), replies, builds=builds)
        return {k: _text(getattr(result,k)) for k in ('correct','same','dependable','same_wrong')}
    if op == 'path':
        _fields(data, 'nodes', 'moves', 'starts', 'required')
        check(all(type(v) is list for v in data.values()))
        check(all(type(r[-1]) is list for r in data['nodes'] + data['moves']))
        nodes = tuple(Node(n,k,tuple(s)) for n,k,s in data['nodes'])
        moves = tuple(Move(a,b,k,tuple(s)) for a,b,k,s in data['moves'])
        g = Graph({str(i): 'row' for i in range(100)}, nodes, moves,
                  complete=True,native_shared_text=False)
        d = g.distances(tuple(data['starts']))
        return {'distance': d.farthest(tuple(data['required']))}
    if op == 'visible':
        _fields(data, 'required', 'addends', 'total', 'shown')
        check(all(type(data[k]) is list for k in ('required','addends','shown')))
        check(len(data['shown'])==3)

        def money(x):
            check(type(x) in (str, int))
            return Fact(Value('money',x),'GBP')

        need = Need('synthetic', True, tuple(map(money,data['required'])),
                    tuple(map(money,data['addends'])),
                    None if data['total'] is None else money(data['total']))
        manifest = tuple(Attempt(need.item,'fixture','control',k,f'r{k}',f'p{k}',256)
                         for k in range(1,4))
        deliveries = []
        for a,values in zip(manifest,data['shown'],strict=True):
            check(values is None or (type(values) is list and len(values)<=8))
            pieces = None if values is None else tuple(
                Piece('row',money(v),32*i,32*i+1) for i,v in enumerate(values))
            deliveries.append(Delivery(a,pieces))
        rubric = Rubric()
        result = assess(rubric, need, tuple(deliveries), system='fixture', builds=(),
                        manifest=manifest, sealed_need=need, sealed_aliases=alias_snapshot(rubric))
        return {'complete':result.complete, 'unresolved':result.unresolved, 'rate':_text(result.rate)}
    if op == 'cost':
        _fields(data,'gain','extra_answer_cost','build','update','days')
        return {'monthly':monthly_break_even(**{k:_rational(v) for k,v in data.items()})}
    if op == 'verdict':
        _fields(data,'gap','group_variance','build_variance')
        est = Estimate(**{k:_rational(v) for k,v in data.items()})
        return {'verdict':est.verdict(family='control')}
    if op == 'build':
        _fields(data,'rates')
        check(type(data['rates']) is list and len(data['rates'])==3)
        return {'variance':str(build_component(tuple(map(_rational,data['rates']))))}
    raise ValueError('unknown operation')


def inputs_only(rows):
    """Remove expectations for the second independent checker, without scoring."""
    check(type(rows) is list and len(rows)==len(OPS))
    result = []
    for index,(op,row) in enumerate(zip(OPS,rows,strict=True),1):
        _fields(row,'id','op','input','expected')
        check(type(row['id']) is int and row['id']==index and row['op']==op
              and type(row['input']) is dict and type(row['expected']) is dict)
        result.append({k:row[k] for k in ('id','op','input')})
    check(len({(r['op'],canonical(r['input'])) for r in result})==len(OPS))
    return result


def verify_keys(rows, blind, key):
    check(canonical(inputs_only(rows))==canonical(blind))
    check(type(key) is list and len(key)==len(OPS))
    mismatches = []
    for index,(row,entry) in enumerate(zip(rows,key,strict=True),1):
        _fields(entry,'id','expected')
        check(type(entry['id']) is int and entry['id']==index and type(entry['expected']) is dict)
        if canonical(row['expected']) != canonical(entry['expected']):
            mismatches.append(index)
    return mismatches


def score_all(rows, blind, key):
    check(not verify_keys(rows,blind,key))
    results = []
    for row in rows:
        try:
            actual = run_one(row['op'], row['input'])
            state = 'correct' if canonical(actual)==canonical(row['expected']) else 'different'
        except Exception as exc:
            actual = {'error_type':type(exc).__name__}
            state = 'error'
        results.append({'id':row['id'], 'state':state, 'actual':actual})
    return results


def totals(results):
    check(type(results) is list and len(results)==len(OPS))
    counts = Counter(r['state'] for r in results)
    check(set(counts)<={'correct','different','error'})
    return {k:counts[k] for k in ('correct','different','error')}
