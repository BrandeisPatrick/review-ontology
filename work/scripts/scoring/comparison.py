"""Exact decision boundaries and paired group resampling for offline development.

No experiment, data access or I/O on import. Statistical conventions are a
draft until reviewed and locked. Ratios (not percentage points) are used here.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
import hashlib
import json
from math import sqrt
from statistics import variance

import numpy as np

DRAWS = 10_000
Z90, Z_CONTROL = F('1.645'), F('2.72')


class Incomplete(ValueError):
    pass


def require(ok, msg):
    if not ok:
        raise Incomplete(msg)


def exact(x):
    require(type(x) in (F, int), 'expected an exact fraction or integer')
    return F(x)


@dataclass(frozen=True)
class Estimate:
    gap: F
    group_variance: F
    build_variance: F
    metric: str = "accuracy"

    def __post_init__(self):
        require(self.metric in ('accuracy','same','dependable'), 'unknown measure')
        require(self.metric=='accuracy' or self.build_variance==0, 'unexpected build term')
        require(-1 <= exact(self.gap) <= 1, 'gap out of range')
        require(exact(self.group_variance)>=0 and exact(self.build_variance)>=0,
                'negative variance')

    @property
    def variance(self):
        return self.group_variance + self.build_variance

    def display_range(self, *, interval):
        """Floating-point interval endpoints for display only."""
        multipliers = {'90':Z90, 'control':Z_CONTROL}
        require(interval in multipliers, 'unknown interval')
        width = float(multipliers[interval]) * sqrt(self.variance)
        return float(self.gap) - width, float(self.gap) + width

    def reaches_five(self):
        """Exact inclusive comparison of the 90% upper endpoint for the volume caveat."""
        require(self.metric=='accuracy', 'only accuracy uses the volume caveat')
        return self.gap>=F('0.05') or (F('0.05')-self.gap)**2 <= Z90**2*self.variance

    def verdict(self, *, family):
        """Use squared comparisons to avoid square-root rounding at strict bounds."""
        require(family=='control' and self.metric=='accuracy',
                'only accuracy against a fixed control is supported')
        beyond_zero = self.gap**2 > Z_CONTROL**2*self.variance
        if self.gap >= F('0.05') and beyond_zero:
            return 'better'
        if self.gap <= -F('0.05') and beyond_zero:
            return 'worse'
        if self.gap < F('0.05') and (F('0.10')-self.gap)**2 > Z90**2*self.variance:
            return 'no big gain'
        return 'cannot tell'


def build_component(build_rates, *, largest_peer_variance=None):
    """Rates for a graph against a fixed control, one rate per build.

    For one/two builds the caller must separately verify the donor set and supply
    the largest full sample variance of the eligible peer builds, in ratio units.
    """
    rates = tuple(exact(x) for x in build_rates)
    b = len(rates)
    require(1<=b<=3 and all(0<=x<=1 for x in rates), 'invalid build rates')
    own = F(variance(rates)) / b if b>=2 else F(0)
    if b==3:
        return own
    peer = exact(largest_peer_variance)
    require(0 <= peer <= F(1,2), 'invalid peer variance')
    return max(own,peer)


@dataclass(frozen=True, repr=False)
class Row:
    item: str
    # For accuracy, three attempts per graph build and three per control.
    # For stability, graph hits across the three rotated sets, control a single 0/1.
    graph_hits: tuple[int, ...]
    control_hits: int


@dataclass(frozen=True)
class _Groups:
    totals: tuple[int, ...]
    sizes: tuple[int, ...]
    denominator: int
    build_rates: tuple[F, ...]

    @property
    def gap(self):
        return F(sum(self.totals),self.denominator*sum(self.sizes))

    def resamples(self, indices):
        """Compute one integer numerator and one denominator for each joint draw."""
        width = len(self.sizes)
        require(isinstance(indices,np.ndarray) and indices.ndim==2
                and indices.shape[1]==width and len(indices)>1
                and indices.dtype.kind in 'iu' and indices.min()>=0 and indices.max()<width,
                'invalid cluster indices')
        total = np.asarray(self.totals,dtype=np.int64)[indices].sum(axis=1)
        n = np.asarray(self.sizes,dtype=np.int64)[indices].sum(axis=1)
        return total, n*self.denominator


def _id(x):
    return type(x) is str and bool(x) and x.strip()==x


def _prepare(rows, roster, *, metric, builds):
    """Pair by item against the entire independently fixed item-to-group mapping."""
    require(metric in ('accuracy','same','dependable'), 'unsupported measure')
    require(type(builds) is int and builds in (1,2,3), 'invalid build count')
    accuracy = metric=='accuracy'
    require(accuracy or builds==3, 'consistency requires three builds')
    require(isinstance(roster,dict) and 2<=len(roster)<=200
            and all(_id(q) and _id(g) for q,g in roster.items()), 'invalid roster')
    width = builds if accuracy else 1
    totals = defaultdict(int)
    sizes = Counter()
    hits = [0]*width
    seen = set()
    for r in rows:
        require(isinstance(r,Row) and _id(r.item) and r.item in roster and r.item not in seen,
                'invalid or repeated paired item')
        require(type(r.graph_hits) is tuple and len(r.graph_hits)==width
                and all(type(x) is int and 0<=x<=3 for x in r.graph_hits),
                'missing build or ungraded graph inputs')
        require(type(r.control_hits) is int and 0<=r.control_hits<=(3 if accuracy else 1),
                'missing or ungraded control input')
        seen.add(r.item)
        group = roster[r.item]
        sizes[group] += 1
        totals[group] += sum(r.graph_hits) - r.control_hits*(builds if accuracy else 3)
        for i,v in enumerate(r.graph_hits):
            hits[i] += v
    require(seen==roster.keys() and len(sizes)>=2, 'missing items or too few groups')
    labels = sorted(sizes)
    rates = tuple(F(x,3*len(seen)) for x in hits) if accuracy else ()
    return _Groups(tuple(totals[g] for g in labels),tuple(sizes[g] for g in labels),
                   3*width,rates)


def _sample_variance(numerators, denominators):
    """Exact sample variance of the resampled ratios, condensed by denominator."""
    require(len(numerators)==len(denominators)>1, 'incomplete resamples')
    sums = defaultdict(int)
    squares = defaultdict(int)
    for num,den in zip(numerators.tolist(),denominators.tolist(),strict=True):
        require(type(num) is int and type(den) is int and den>0, 'invalid resample')
        sums[den] += num
        squares[den] += num*num
    n = len(numerators)
    first = sum(F(t,d) for d,t in sums.items())
    second = sum(F(t,d*d) for d,t in squares.items())
    return (second-first**2/n)/(n-1)


def from_measures(item,graph,control,*,metric):
    """Convert two complete per-item summaries, preserving original build order."""
    require(graph.build_order in (('A',),('A','B'),('A','B','C'))
            and control.build_order==(), 'incorrect system roles')
    if metric=='accuracy':
        return Row(item,graph.correct_by_build,control.correct_by_build[0])
    require(metric in ('same','dependable') and len(graph.build_order)==3,
            'unsupported comparison')
    value,ref = exact(getattr(graph,metric))*3, exact(getattr(control,metric))
    require(value.denominator==ref.denominator==1, 'unresolved stability count')
    return Row(item,(int(value),),int(ref))


def comparison_id(roster, *, graph, control, builds, metric, seed):
    """Bind an independently reviewed comparison manifest before results are read."""
    require(isinstance(roster,dict) and all(_id(k) and _id(v) for k,v in roster.items()),
            'invalid manifest')
    require(_id(graph) and _id(control) and control!=graph, 'ambiguous comparison')
    require(type(builds) is int and builds in (1,2,3) and type(seed) is int and seed>=0
            and metric in ('accuracy','same','dependable'), 'invalid configuration')
    manifest=(sorted(roster.items()),graph,control,builds,metric,seed)
    return hashlib.sha256(json.dumps(manifest,separators=(',',':')).encode()).hexdigest()


def against_control(rows, roster, *, graph, control, builds, metric, seed,
                    expected_id, largest_peer_variance=None, audit_resamples=None):
    """Draft function for later controlled use. No trial launcher or default seed."""
    require(expected_id==comparison_id(roster,graph=graph,control=control,
                                       builds=builds,metric=metric,seed=seed),
            'comparison manifest mismatch')
    groups = _prepare(rows,roster,metric=metric,builds=builds)
    extra = (build_component(groups.build_rates,largest_peer_variance=largest_peer_variance)
             if metric=='accuracy' else F(0))
    rng = np.random.Generator(np.random.PCG64(seed))
    n = len(groups.sizes)
    draws = rng.integers(n,size=(DRAWS,n),dtype=np.int64)
    result = Estimate(groups.gap,_sample_variance(*groups.resamples(draws)),extra,metric)
    if audit_resamples is not None:
        draws.flags.writeable = False
        audit_resamples(draws,result.group_variance)
    return result


def monthly_break_even(*, gain, extra_answer_cost, build, update, days,
                       manual=5, daily_rate=800):
    """Minimum whole monthly volume for year-one cost recovery, or None."""
    gain, extra_answer_cost, build, update, days, manual, daily_rate = map(
        exact, (gain,extra_answer_cost,build,update,days,manual,daily_rate))
    require(-1<=gain<=1 and min(build,update,days,manual,daily_rate)>=0, 'invalid cost input')
    unit = gain*manual - extra_answer_cost
    if unit <= 0:
        return None
    cost = days*daily_rate + build + 12*update
    return -(-cost // (12*unit))
