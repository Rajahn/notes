"""More read-only probes: order dependence of the 'optimal' certificate, vote free-riding,
erasure tautology versus prior-swap invariance. Synthetic records only."""
import sys, random
from fractions import Fraction
from itertools import permutations, combinations
sys.path.insert(0, __import__('os').environ['CAPE_REPO'])  # checkout of the reviewed commit
from cli.iteration import evolve_outer_v7 as o, evolve_lattice_v6 as l
from cli.iteration.evolve_hygiene import Case
from cli.iteration.evolve_signed import Rule

def rec(i, label, vals, entity=None, fold=None):
    return o.OuterRecord(case_id=f'r{i}', entity=entity or f'e{i}', group=f'g{i}',
                         fold=(i % 3) if fold is None else fold, label=label, parent_positive=False, values=vals)

print('--- 1. missing veto: search counts hits, runtime does not fire')
_rows=[rec(i,'M',{'c':True,'v':None}) for i in range(8)]; _r=Rule('c',vetoes=('v',))
print('search hits', o._rule_hit_mask(o._index_true_bits([x.values for x in _rows]),_r).bit_count(), 'of 8 | runtime fires', sum(l.evaluate_rule(x.values,_r) for x in _rows), 'of 8')
print('--- 2. smallest clean TP count that one rule needs for the full certificate (nominal min_tp 5, TPs spread evenly, one shop each)')
def _cert(n,folds): return o.cross_protocol_certify([rec(i,'M',{'c':True,'v':False},fold=i%folds) for i in range(n)]+[rec(100+i,'N',{'c':False,'v':False},fold=i%folds) for i in range(30)],['c'],['v'])['admitted_count']
print({f'{k} folds': next((n for n in range(1,30) if _cert(n,k)),None) for k in (3,5)}, '| uneven 4/1/1 over 3 folds:', o.cross_protocol_certify([rec(i,'M',{'c':True},fold=f) for i,f in enumerate((0,0,0,0,1,2))]+[rec(100+i,'N',{'c':False},fold=i%3) for i in range(30)],['c'],[])['admitted_count'], '| 5 TPs any split:', max(o.cross_protocol_certify([rec(i,'M',{'c':True},fold=f) for i,f in enumerate(fs)]+[rec(100+i,'N',{'c':False},fold=i%3) for i in range(30)],['c'],[])['admitted_count'] for fs in __import__('itertools').product(range(3),repeat=5)))
print('--- 3. certificate says optimal; hand-built better feasible set')
A, B = set(range(0, 7)), set(range(2, 12))
rows = [rec(i, 'M', {'A': i in A, 'B': i in B}) for i in range(12)] + [rec(50+i, 'N', {'A': False, 'B': False}) for i in range(10)]
res = o.fit_residual_bnb(rows, ['A', 'B'], [])
print('returned:', [r.core for r in res['admitted_new_rules']], res['train_counts'], res['certificate'])
print('A then B: A adds', len(A), 'new, B adds', len(B - A), 'new; union TP', len(A | B), '-> every step >= min_tp 5, unique slices', len(A-B), len(B-A), 'all pure')

print('--- 3b. random instances: solver vs brute force over orders with the SAME per-step eligibility')
def brute(rows, cores, policy):
    n = len(rows); idx = o._index_true_bits([r.values for r in rows])
    M = sum(1 << i for i, r in enumerate(rows) if r.label == 'M'); U = sum(1 << i for i, r in enumerate(rows) if r.label == 'U'); N = sum(1 << i for i, r in enumerate(rows) if r.label == 'N')
    def ok(mask):
        tpm = mask & M; tp = tpm.bit_count(); t = mask.bit_count()
        if tp < policy.min_tp or not t or (mask & N).bit_count() > policy.max_fp_n or Fraction(tp, t) < policy.min_precision: return False
        ent = {rows[i].entity for i in o._iter_bits(tpm)}; f = {rows[i].fold for i in o._iter_bits(tpm)}
        return len(ent) >= policy.min_entities and len(f) >= policy.min_folds
    masks = [idx.get(c, 0) for c in cores]; masks = [m for m in set(masks) if ok(m)]
    best = 0
    for k in range(1, min(policy.max_add, len(masks)) + 1):
        for perm in permutations(masks, k):
            u = 0; good = True
            for m in perm:
                if not ok(m & ~u): good = False; break
                u |= m
            if not good: continue
            for m in perm:
                only = m
                for q in perm:
                    if q != m: only &= ~q
                if only == 0 or Fraction((only & M).bit_count(), only.bit_count()) < policy.min_precision: good = False; break
            if good: best = max(best, (u & M).bit_count() - policy.fp_u_weight * (u & U).bit_count())
    return best
rng = random.Random(7); worse = total = 0; gaps = []
pol = o.OuterLoopPolicy(max_add=3)
for t in range(400):
    nM = 24; cores = ['c%d' % j for j in range(5)]
    span = {c: set(rng.sample(range(nM), rng.randint(6, 13))) for c in cores}
    rows = [rec(i, 'M', {c: i in span[c] for c in cores}) for i in range(nM)] + [rec(100+i, 'N', {c: False for c in cores}) for i in range(6)]
    got = o.fit_residual_bnb(rows, cores, [], policy=pol)
    b = brute(rows, cores, pol); total += 1
    if got['certificate']['objective'] < b: worse += 1; gaps.append(b - got['certificate']['objective'])
print('instances', total, 'certified optimal but beaten', worse, 'mean TP left behind when beaten', round(sum(gaps)/max(1,len(gaps)), 2))

print('--- 4. vote free-riding: rule X has no validation TP of its own in the fold that votes for it')
rows = []
for i in range(6): rows.append(rec(i, 'M', {'X': True, 'Y': False}, fold=i % 2))          # X only in folds 0,1
for i in range(12): rows.append(rec(20+i, 'M', {'X': False, 'Y': True}, fold=i % 3))       # Y everywhere
for i in range(12): rows.append(rec(60+i, 'N', {'X': False, 'Y': False}, fold=i % 3))
c = o.cross_protocol_certify(rows, ['X', 'Y'], [])
print('certified:', [r.core for r in c['certified_rules']])
for name, p in c['protocols'].items():
    for fr in p['folds']:
        own = {r.core: sum(1 for x in rows if x.fold == fr['fold'] and x.label == 'M' and x.values[r.core]) for r in fr['rules']}
        print(' ', name, 'fold', fr['fold'], 'selected', [r.core for r in fr['rules']], 'own validation TP', own)
only_x = [r for r in rows if not (r.label == 'M' and r.values['Y'])]
print('same X rows without Y present ->', [r.core for r in o.cross_protocol_certify(only_x, ['X'], [])['certified_rules']])

print('--- 5. erasure check passes although a statistical prior decides the verdict')
rules = [Rule('M4.zoom', vetoes=('prior.low_risk_shop',))]
hi = Case('a', 'g', 'U', False, {'M4.zoom': True, 'prior.low_risk_shop': False})
lo = Case('b', 'g', 'U', False, {'M4.zoom': True, 'prior.low_risk_shop': True})
print('erasure:', l.verify_anchor_erasure([hi, lo], rules, ['M4.zoom'])['passed'],
      '| same evidence, prior swapped ->', l.evaluate_rule(hi.values, rules[0]), l.evaluate_rule(lo.values, rules[0]))

print('--- 6. external shield: unread veto on an external packet kills the rule although runtime would not fire')
good = [rec(i, 'M', {'c': True, 'v': False}) for i in range(9)] + [rec(30+i, 'N', {'c': True, 'v': True}) for i in range(6)]
pool = o.ExternalNegativePool(records=({'c': True, 'v': None},))
r = o.fit_residual_bnb(good, ['c'], ['v'], external_pool=pool)
print('admitted', r['admitted_new_rules'], r['stats'], '| runtime fires on that packet:', l.evaluate_rule({'c': True, 'v': None}, Rule('c', vetoes=('v',))))
print('no shield ->', o.fit_residual_bnb(good, ['c'], ['v'])['admitted_new_rules'])
