"""E3: budgeted coverage over modules: standalone-precision greedy vs incremental greedy vs exact enumeration.
Also runs the repository's combine.best_union on the same masks."""
import itertools
from a3_common import combine

mods = {
    'M1': ({'a%d' % i for i in range(1, 9)}, {'x1'}),               # 8/1  88.9% standalone
    'M2': ({'a%d' % i for i in range(1, 7)} | {'b1'}, {'x2'}),      # 7/1  87.5%, overlaps M1
    'M3': ({'c%d' % i for i in range(1, 7)}, {'x3', 'x4'}),         # 6/2  75%
    'M4': ({'d%d' % i for i in range(1, 7)}, {'x3', 'x4'}),         # 6/2  75%, same FPs as M3
    'M5': ({'e1', 'e2', 'e3'}, {'x5'}),                              # 3/1  75%
}
B = 4   # FP budget for the additions


def union(S):
    tp = set().union(*(mods[m][0] for m in S)) if S else set()
    fp = set().union(*(mods[m][1] for m in S)) if S else set()
    return tp, fp


def standalone_greedy():
    order = sorted(mods, key=lambda m: (-len(mods[m][0]) / (len(mods[m][0]) + len(mods[m][1])), m))
    S, used = [], 0
    for m in order:                      # costs taken as standalone FP counts, as in the dossier table
        if used + len(mods[m][1]) <= B:
            S.append(m); used += len(mods[m][1])
    return S


def incremental_greedy():
    S = []
    while True:
        tp0, fp0 = union(S)
        best = None
        for m in mods:
            if m in S:
                continue
            tp, fp = union(S + [m])
            dtp, dfp = len(tp) - len(tp0), len(fp) - len(fp0)
            if len(fp) > B or dtp == 0:
                continue
            key = (dtp / (dtp + dfp), dtp)
            if best is None or key > best[0]:
                best = (key, m)
        if best is None:
            return S
        S.append(best[1])


def exact():
    best = None
    for k in range(len(mods) + 1):
        for S in itertools.combinations(mods, k):
            tp, fp = union(S)
            if len(fp) <= B and (best is None or (len(tp), -len(fp)) > best[0]):
                best = ((len(tp), -len(fp)), S)
    return list(best[1])


for name, S in [('standalone-precision greedy', standalone_greedy()), ('incremental greedy', incremental_greedy()),
                ('exact enumeration', exact())]:
    tp, fp = union(S)
    print('%-28s %-20s TP+%d FP+%d (union precision of additions %.3f)' % (name, S, len(tp), len(fp), len(tp) / (len(tp) + len(fp))))

# Knapsack-style failure of ratio greedy even with incremental marginals.
mods2 = {'A': ({'p1', 'p2', 'p3'}, {'q1'}), 'B': ({'r%d' % i for i in range(10)}, {'s1', 's2', 's3', 's4'})}
mods, saved = mods2, mods
print('\nratio-greedy failure: A=3TP/1FP (75%), B=10TP/4FP (71.4%), budget 4 FP')
for name, S in [('incremental greedy', incremental_greedy()), ('exact', exact())]:
    tp, fp = union(S)
    print('  %-20s %s TP+%d FP+%d' % (name, S, len(tp), len(fp)))
mods = saved

# Supermodular FP sharing: standalone sum of FP vs union FP
print('\nM3+M4: standalone FP sum = %d, union FP = %d' % (len(mods['M3'][1]) + len(mods['M4'][1]), len(union(['M3', 'M4'])[1])))

# Repository combine.best_union on the same five modules plus a base branch (P0-like 10 TP / 2 FP).
cases = sorted(set().union(*(t | f for t, f in mods.values())) | {'base%d' % i for i in range(10)} | {'bfp1', 'bfp2'} |
               {'fn%d' % i for i in range(10)})
idx = {c: i for i, c in enumerate(cases)}
positives = sum(1 << idx[c] for c in cases if not (c.startswith('x') or c.startswith('bfp')))
masks = [sum(1 << idx[c] for c in {'base%d' % i for i in range(10)} | {'bfp1', 'bfp2'})]
names = ['base']
for m, (t, f) in mods.items():
    masks.append(sum(1 << idx[c] for c in t | f)); names.append(m)
scope = (1 << len(cases)) - 1
total = bin(positives).count('1')
for floor in (0.5, 0.7):
    chosen = combine.best_union(masks, positives, scope, floor, own=(0,))
    u = 0
    for i in chosen:
        u |= masks[i]
    tp = bin(u & positives).count('1'); fp = bin(u & ~positives).count('1')
    print('combine.best_union floor=%.2f -> %s : TP %d FP %d precision %.3f recall %.3f (positives %d)' % (
        floor, [names[i] for i in chosen], tp, fp, tp / (tp + fp), tp / total, total))
