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


def errors(rule, cases, labels):
    return sum(predict(rule, x) != y for x, y in zip(cases, labels))
