"""Whole loop on synthetic tickets: label facts -> learn integer scores -> export the reading -> compile -> run on the engine
-> ask where told -> run again with the answer. World: hole facts among look-alikes, 5 independent-ish sources."""
import json, random, sys
import numpy as np
from collections import Counter
from statistics import NormalDist
from rpc import Engine, val
from v6d import *
seed, N = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed); nd = NormalDist()
SRC = {'vlm': 3, 'patch': 3, 'page': 2, 'signal': 2, 'match': 3}
def look(truth, ri=.6, ro=.1):
    n = len(truth); z = np.where(truth, nd.inv_cdf(.60), nd.inv_cdf(.15)); g = rng.standard_normal(n); out = {}
    for s, k in SRC.items():
        f = rng.standard_normal(n)
        for i in range(k): out[f'{s}{i}'] = np.sqrt(ro)*g + np.sqrt(ri-ro)*f + np.sqrt(1-ri)*rng.standard_normal(n) < z
    return out
def fit(p, q, s, k):
    a, b = (np.bincount(sum(x[f'{s}{i}'].astype(int) for i in range(k)), minlength=k+1) + .5 for x in (p, q))
    v = np.maximum.accumulate(np.round(np.log2((a/a.sum())/(b/b.sum()))).astype(int)); return [int(x) for x in v - v[0]]
def points(x, tab): return sum(np.array(t)[sum(x[f'{s}{i}'].astype(int) for i in range(SRC[s]))] for s, t in tab.items())
# 1. labelled facts -> scores and an accept level with zero errors on the second half of the look-alikes
P, Q, C = look(np.ones(200, bool)), look(np.zeros(200, bool)), look(np.zeros(200, bool))
tab = {s: fit(P, Q, s, k) for s, k in SRC.items()}; accept = int(points(C, tab).max()) + 1
if any(t[-1] >= accept for t in tab.values()): accept = max(t[-1] for t in tab.values()) + 1
# 2. export
bf = lambda f, **k: {'type': 'Bool', 'family': f, **k}
policy = {'id': 'learned', 'clauses': {'hole': '..', 'unused': '..'}, 'inputs': {**{f'{s}{i}': bf(s) for s, k in SRC.items() for i in range(k)}, 'tag': bf('ocr'), 'chat': bf('chat'), 'paperShows': bf('buyer'), 'paperTag': bf('buyer'), 'cluster': {'type': 'Integer', 'flow': 'prior'}},
          'facts': {'through_hole': {'clause': 'hole', 'single_source': False}, 'unused': {'clause': 'unused', 'single_source': True}}, 'mechanisms': {'hole': {'clause': 'hole', 'all': ['through_hole', 'unused']}}}
reading = {'readings': {'through_hole': {'accept': accept, 'reject': 1, 'against': [], 'for': [{'reads': [f'=inputs.{s}{i}' for i in range(SRC[s])], 'score': t} for s, t in tab.items()] + [{'reads': ['=inputs.paperShows'], 'score': [0, accept - 2]}]},
                        'unused': {'accept': 1, 'reject': 1, 'against': [], 'for': [{'reads': ['=inputs.tag'], 'score': [0, 1]}, {'reads': ['=inputs.chat'], 'score': [0, 1]}, {'reads': ['=inputs.paperTag'], 'score': [0, 1]}]}},
           'plan': {'paper_photo': {'resolves': ['through_hole', 'unused'], 'value': {'$if': '=inputs.cluster >= 3', 'then': 120, 'else': -15}}}}
v5, st = compile_v6(policy, reading, {'hole': {'hash': cone(policy, reading, 'hole'), 'state': 'auto'}})
# 3. fresh tickets
truth = rng.random(N) < .3; x = look(truth); tag, chat = rng.random(N) < .5, rng.random(N) < .2; cl = rng.integers(0, 6, N)
e = Engine()
def run(extra, clusters):
    out = []
    for lo in range(0, N, 100):
        body = [{'id': f'c{j}', 'execution': {'typed_inputs': {**{k: val('Bool', bool(v[j])) for k, v in x.items()}, 'tag': val('Bool', True if tag[j] else None), 'chat': val('Bool', True if chat[j] else None),
                 'paperShows': val('Bool', extra[j][0]), 'paperTag': val('Bool', extra[j][1]), 'cluster': val('Integer', int(clusters[j]))}}} for j in range(lo, min(N, lo+100))]
        r = e.call('debugExecuteBatch', dsl=v5, cases=body)
        if 'cases' not in r: print(json.dumps(r, ensure_ascii=False)[:900]); sys.exit(1)
        out += [tuple(c['response']['execution']['outputs'][f'output:{k}'].get('value') for k in ('verdict', 'next_action')) for c in r['cases']]
    return out
none = [(None, None)]*N; one = run(none, cl); pt = points(x, tab)
direct = ['M' if a >= accept and (t or c) else 'U' for a, t, c in zip(pt, tag, chat)]
print(f'learned scores {tab}, accept {accept}')
print('pass 1: engine equals the score computed outside', sum(a[0] == ('M' if d == 'M' else a[0] if a[0] != 'M' else '?') for a, d in zip(one, direct)), '/', N, dict(Counter(a[0] for a in one)), 'asks', sum(a[1] == 'paper_photo' for a in one))
ans = [((bool(rng.random() < (.85 if t else .02))), True) if a[1] == 'paper_photo' and rng.random() < .6 else (None, None) for a, t in zip(one, truth)]
two = run(ans, cl); swap = run(ans, 5 - cl)
f = lambda o: (sum(a[0] == 'M' and t for a, t in zip(o, truth)), sum(a[0] == 'M' and not t for a, t in zip(o, truth)))
print('true holes', int(truth.sum()), '| M right/wrong: pass 1', f(one), '-> pass 2', f(two), '| M taken back by the answer', sum(a[0] == 'M' and b[0] != 'M' for a, b in zip(one, two)), '| verdicts moved by swapping the prior in replay', sum(a[0] != b[0] for a, b in zip(two, swap)))
