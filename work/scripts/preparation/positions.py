"""First-round geometry only. No item, record, question or answer identifiers."""
from collections import Counter
from dataclasses import dataclass


MIX = {
    'practice': dict(field=8, prose=10, two=16, longer=8, collection=8, missing=10),
    'hidden': dict(field=25, prose=30, two=65, longer=30, collection=20, missing=30),
}
QUOTAS = {(side, kind): n for side, row in MIX.items() for kind, n in row.items()}
LINKS = {'two', 'longer'}


def require(ok):
    if not ok:
        raise ValueError('preparation contract not met')


@dataclass(frozen=True)
class Position:
    side: str
    kind: str
    number: int                   # zero based within a category, never an issued item ID
    sizes: tuple[str, ...]
    proof_lengths: tuple[int, ...] # empty means a scoped collection, no fixed size
    no_record_tries: int


def slots():
    for (side, kind), total in QUOTAS.items():
        sizes = ('practice','main') if side == 'practice' else ('main',)
        lengths = {'field':(1,), 'prose':(1,), 'two':(2,), 'longer':(3,4),
                   'collection':(), 'missing':(0,)}[kind]
        for n in range(total):
            yield Position(side,kind,n,sizes,lengths,0 if kind=='missing' else 3)


def structure():
    plan = tuple(slots())
    require(len(set(plan)) == len(plan) == 260)
    require(Counter((p.side,p.kind) for p in plan) == QUOTAS)
    rows = {}
    for side in MIX:
        by_side = [p for p in plan if p.side == side]
        linked = [p for p in by_side if p.kind in LINKS]
        rows[side] = dict(
            slots=len(by_side), linked=len(linked),
            checks=sum(len(p.sizes) for p in by_side),
            absence_checks=sum(len(p.sizes) for p in by_side if p.kind == 'missing'),
            no_record=sum(p.no_record_tries for p in by_side),
            source_omissions=[sum(len(p.sizes)*p.proof_lengths[k] for p in linked) for k in [0,-1]],
            model_omissions=[sum(3*p.proof_lengths[k] for p in linked) for k in [0,-1]])
    require(sum(r['linked'] for r in rows.values()) == 119)
    require(sum(r['checks'] for r in rows.values()) == 320)
    require(sum(r['absence_checks'] for r in rows.values()) == 50)
    require(sum(r['no_record'] for r in rows.values()) == 660)
    require([sum(r['source_omissions'][i] for r in rows.values()) for i in [0,1]] == [332,378])
    require([sum(r['model_omissions'][i] for r in rows.values()) for i in [0,1]] == [828,942])
    return rows
