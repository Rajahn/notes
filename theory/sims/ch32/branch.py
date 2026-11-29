import sys
sys.path.insert(0, '.')
from common import *
from spectrum import spectra, FORMS
from ddmin import ddmin

cases, labels = sample60()
# two of the 13 (a=1,u=0,p=0,b=1) cases recorded B (unobserved reason) -- indices
idx = [i for i, x in enumerate(cases) if x == {'a': 1, 'b': 1, 'p': 0, 'u': 0}]
lab = list(labels)
for i in idx[:2]:
    lab[i] = 'B'
print('relabeled', idx[:2])
for name, rule in [('h0', H0), ('h1=spec', SPEC)]:
    ef, ep, F, P = spectra(rule, cases, lab)
    print(name, 'F', F, 'P', P, list(zip(ef, ep)))
    for fn_name, fn in FORMS:
        print('  ', fn_name, [round(fn(ef[j], ep[j], F, P), 3) for j in range(len(rule))])
    # per-branch: fired cases
    for j in range(len(rule)):
        C = [i for i, x in enumerate(cases) if run(rule, x)[2] == j]
        err = sum(predict(rule, cases[i]) != lab[i] for i in C)
        best_const = min(sum(lab[i] != l for i in C) for l in 'SBO') if C else 0
        groups = {}
        for i in C:
            key = tuple(cases[i][f] for f in FACTS)
            groups.setdefault(key, []).append(lab[i])
        coll = sum(len(g) - max(g.count(l) for l in 'SBO') for g in groups.values())
        print('   line', j+1, 'fired', len(C), 'errors', err, 'best const', best_const, 'collision LB', coll)

# ddmin over cases: test = collision exists (infeasible for all functions of phi)
def infeasible(sub):
    g = {}
    for i in sub:
        key = tuple(cases[i][f] for f in FACTS)
        g.setdefault(key, set()).add(lab[i])
    return any(len(v) > 1 for v in g.values())
res, k, log = ddmin(list(range(60)), infeasible)
print('ddmin cases', res, [cases[i] for i in res], [lab[i] for i in res], 'tests', k)
