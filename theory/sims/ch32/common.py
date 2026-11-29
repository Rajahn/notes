"""Shared definitions for chapter 32 numerical examples.
Facts: a (within 48h), b (rotten), p (leak), u (buyer admits improper storage).
Rules are decision lists: list of (cond, label); cond is function of fact dict;
last line is default (cond always True).
"""
import itertools, math

FACTS = ['a', 'b', 'p', 'u']

# spec g*: a=0->O ; u=1->B ; b=1->S ; p=1->S ; else B
def lit(f, v):
    return ('lit', f, v)

def OR(*xs):
    return ('or',) + xs

def AND(*xs):
    return ('and',) + xs

TRUE = ('true',)

def ev(c, x):
    t = c[0]
    if t == 'true':
        return True
    if t == 'lit':
        return x[c[1]] == c[2]
    if t == 'or':
        return any(ev(y, x) for y in c[1:])
    if t == 'and':
        return all(ev(y, x) for y in c[1:])
    raise ValueError

SPEC = [(lit('a', 0), 'O'), (lit('u', 1), 'B'), (lit('b', 1), 'S'), (lit('p', 1), 'S'), (TRUE, 'B')]
H0 = [(lit('a', 0), 'O'), (OR(lit('u', 1), lit('p', 1)), 'B'), (lit('b', 1), 'S'), (lit('p', 1), 'S'), (TRUE, 'B')]

def run(rule, x):
    """return (label, list of reached line indices, fired index)"""
    reached = []
    for j, (c, lab) in enumerate(rule):
        reached.append(j)
        if ev(c, x):
            return lab, reached, j
    raise ValueError('no default')

def predict(rule, x):
    return run(rule, x)[0]

def combos():
    for vals in itertools.product([0, 1], repeat=4):
        yield dict(zip(FACTS, vals))

# population distribution: independent facts
PR = {'a': 0.75, 'b': 0.35, 'p': 0.15, 'u': 0.15}

def prob(x):
    pr = 1.0
    for f in FACTS:
        pr *= PR[f] if x[f] == 1 else 1 - PR[f]
    return pr

def risk(rule, spec=SPEC):
    return sum(prob(x) for x in combos() if predict(rule, x) != predict(spec, x))

# the 60-case sample
def sample60():
    cases = []
    def add(n, a, b, p, u):
        for _ in range(n):
            cases.append({'a': a, 'b': b, 'p': p, 'u': u})
    # a=0 : 16
    add(8, 0, 0, 0, 0); add(4, 0, 1, 0, 0); add(2, 0, 0, 1, 0); add(1, 0, 0, 0, 1); add(1, 0, 1, 0, 1)
    # a=1,u=1 : 8
    add(4, 1, 0, 0, 1); add(3, 1, 1, 0, 1); add(1, 1, 0, 1, 1)
    # a=1,u=0,p=1 : 7
    add(2, 1, 1, 1, 0); add(5, 1, 0, 1, 0)
    # a=1,u=0,p=0,b=1 : 13
    add(13, 1, 1, 0, 0)
    # a=1,u=0,p=0,b=0 : 16
    add(16, 1, 0, 0, 0)
    labels = [predict(SPEC, x) for x in cases]
    return cases, labels
