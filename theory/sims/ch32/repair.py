"""Generate-and-validate repair on decision lists; plausible vs correct patches."""
import sys, random, math, itertools
sys.path.insert(0, '.')
from common import *

LABELS = ['S', 'B', 'O']
LITS = [lit(f, v) for f in FACTS for v in (1, 0)]

def show_c(c):
    t = c[0]
    if t == 'true': return 'else'
    if t == 'lit': return f'{c[1]}={c[2]}'
    if t == 'or': return '(' + ' or '.join(show_c(y) for y in c[1:]) + ')'
    if t == 'and': return '(' + ' and '.join(show_c(y) for y in c[1:]) + ')'

def show(rule):
    return '; '.join(f'{show_c(c)}->{l}' for c, l in rule)

def patches(rule):
    """single-edit patches with an operator tag"""
    out = []
    L = len(rule)
    # 1 change conclusion
    for j in range(L):
        for l in LABELS:
            if l != rule[j][1]:
                r = list(rule); r[j] = (rule[j][0], l); out.append(('concl', r))
    # 2 delete line (not default)
    for j in range(L-1):
        r = rule[:j] + rule[j+1:]; out.append(('del', r))
    # 3 delete a disjunct/conjunct
    for j in range(L-1):
        c = rule[j][0]
        if c[0] in ('or', 'and'):
            for k in range(1, len(c)):
                rest = c[1:k] + c[k+1:]
                nc = rest[0] if len(rest) == 1 else (c[0],) + rest
                r = list(rule); r[j] = (nc, rule[j][1]); out.append(('dellit', r))
    # 4 add literal (and / or) to condition of non-default line
    for j in range(L-1):
        c = rule[j][0]
        for conn in ('and', 'or'):
            for lt in LITS:
                nc = (conn, c, lt)
                r = list(rule); r[j] = (nc, rule[j][1]); out.append(('addlit', r))
    # 5 swap adjacent non-default lines
    for j in range(L-2):
        r = list(rule); r[j], r[j+1] = r[j+1], r[j]; out.append(('swap', r))
    # 6 insert new line lit->label before position j (j=0..L-1)
    for j in range(L):
        for lt in LITS:
            for l in LABELS:
                r = rule[:j] + [(lt, l)] + rule[j:]; out.append(('ins', r))
    return out

P = patches(H0)
print('number of single-edit patches k =', len(P))
from collections import Counter
print(Counter(t for t, _ in P))
risks = [risk(r) for _, r in P]
correct = [i for i, rk in enumerate(risks) if rk < 1e-12]
print('correct patches:', [(P[i][0], show(P[i][1])) for i in correct])
print('risk of h0', risk(H0))

def errors(rule, cases, labels):
    return sum(predict(rule, x) != y for x, y in zip(cases, labels))

cases, labels = sample60()
plaus = [i for i, (t, r) in enumerate(P) if errors(r, cases, labels) == 0]
print('plausible on 60:', len(plaus))
for i in plaus:
    print('  ', P[i][0], round(risks[i], 4), show(P[i][1]))

# Kali-like deletion of line 2
r = H0[:1] + H0[2:]
print('delete L2 risk', risk(r), 'errors on 60', errors(r, cases, labels))

# simulation with smaller repair sets
def draw(n, rng):
    xs = []
    for _ in range(n):
        x = {f: int(rng.random() < PR[f]) for f in FACTS}
        xs.append(x)
    return xs

rng = random.Random(32)
for n in [10, 20, 30, 60, 120]:
    trials = 0; nplaus = 0; ncorr = 0; firstrisk = 0; firstcorrect = 0; anyp = 0
    T = 4000
    while trials < T:
        xs = draw(n, rng)
        ys = [predict(SPEC, x) for x in xs]
        if errors(H0, xs, ys) == 0:
            continue  # need a bug-exposing case
        trials += 1
        pl = [i for i, (t, r) in enumerate(P) if errors(r, xs, ys) == 0]
        nplaus += len(pl)
        ncorr += sum(1 for i in pl if risks[i] < 1e-12)
        order = list(range(len(P))); rng.shuffle(order)
        first = next(i for i in order if i in set(pl))
        firstrisk += risks[first]
        firstcorrect += risks[first] < 1e-12
    print(f'n={n}: mean #plausible {nplaus/T:.2f}, mean #correct {ncorr/T:.2f}, '
          f'P(first plausible correct) {firstcorrect/T:.3f}, mean risk of first plausible {firstrisk/T:.4f}')
