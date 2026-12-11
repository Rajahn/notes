"""P1/P2: 4-state value model of and/or/not/$if/$default, checked against tables extracted from
the real interpreter (t.tsv), then exhaustive checks of algebraic laws and monotonicity."""
import itertools
RANK = {'A': 1, 'U': 2, 'E': 3}
def K(b): return ('K', b)
def N(s, *r): return (s, tuple(r))
def known(v): return v[0] == 'K'
def blocked(vals):
    st = max((v[0] for v in vals if not known(v)), key=RANK.get)
    rs = []
    for v in vals:
        if not known(v):
            for r in v[1]:
                if r not in rs: rs.append(r)
    return (st, tuple(rs))
def AND(*xs):
    if any(x == K(False) for x in xs): return K(False)
    if any(not known(x) for x in xs): return blocked(xs)
    return K(True)
def OR(*xs):
    if any(x == K(True) for x in xs): return K(True)
    if any(not known(x) for x in xs): return blocked(xs)
    return K(False)
def NOT(x): return K(not x[1]) if known(x) else x
def EQ(x, y): return K(x[1] == y[1]) if known(x) and known(y) else blocked([x, y])
def IF(c, y, n):   # different branch expressions; answers available (no pending)
    if known(c): return y if c[1] else n
    if (not known(y) and not known(n) or known(y) and known(n)) and y == n: return y
    return (c[0], c[1])
def DEFAULT(x, if_unknown=None, if_absent=None):
    if x[0] == 'A' and if_absent is not None:
        x = if_absent
    if x[0] == 'U' and if_unknown is not None:
        return if_unknown
    return x

# ---- cross-check against the real interpreter tables ----
TSV = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 't.tsv')  # Tables.java 的实测运算表
rows = {k: v for k, _, v in (l.rstrip('\n').split('\t') for l in open(TSV))}
A1 = {'T': K(True), 'F': K(False), 'U': N('U', 'u1'), 'A': N('A', 'missing:inputs/a'), 'E': N('E', 'arithmetic_domain:div')}
A2 = {'T': K(True), 'F': K(False), 'U': N('U', 'u2'), 'A': N('A', 'missing:inputs/a2'), 'E': N('E', 'arithmetic_domain:div')}
def fmt(v):
    if known(v): return 'known:' + ('true' if v[1] is True else 'false' if v[1] is False else str(v[1]))
    return {'U': 'unknown', 'A': 'absent', 'E': 'error'}[v[0]] + ':[' + ', '.join(v[1]) + ']'
bad = 0; n = 0
for x in 'TFUAE':
    for y in 'TFUAE':
        for name, f in (('and', AND), ('or', OR), ('eq', EQ)):
            n += 1; bad += fmt(f(A1[x], A2[y])) != rows[f'{name}_{x}{y}']
        n += 1; bad += fmt(IF(A1[x], A2[y], K(True))) != rows[f'ifdiff_{x}{y}']
        n += 1; bad += fmt(DEFAULT(AND(A1[x], A2[y]), if_unknown=K(True))) != rows[f'defUand_{x}{y}']
    n += 1; bad += fmt(NOT(A1[x])) != rows[f'not_{x}']
    n += 1; bad += fmt(DEFAULT(A1[x], if_unknown=K(True))) != rows[f'defU_{x}']
    n += 1; bad += fmt(DEFAULT(A1[x], if_absent=K(True))) != rows[f'defA_{x}']
    n += 1; bad += fmt(DEFAULT(A1[x], if_absent=K(True), if_unknown=K(False))) != rows[f'defUA_{x}']
print(f'model vs interpreter tables: {n} cells, {bad} mismatches')

# ---- algebraic laws (state level = ignore reasons; value level = with reasons) ----
ATOMS = [K(True), K(False), N('U', 'u1'), N('U', 'u2'), N('A', 'a1'), N('A', 'a2'), N('E', 'e1'), N('E', 'e2')]
def st(v): return v if known(v) else v[0]
def nm(v): return ('T' if v[1] else 'F') if known(v) else v[0] + v[1][0][-1]
LAWS = {
    'commutativity  x&y = y&x':            (2, lambda x, y: (AND(x, y), AND(y, x))),
    'associativity  (x&y)&z = x&(y&z)':    (3, lambda x, y, z: (AND(AND(x, y), z), AND(x, AND(y, z)))),
    'idempotence    x&x = x':              (1, lambda x: (AND(x, x), x)),
    'double neg     not not x = x':        (1, lambda x: (NOT(NOT(x)), x)),
    'De Morgan      not(x&y) = not x | not y': (2, lambda x, y: (NOT(AND(x, y)), OR(NOT(x), NOT(y)))),
    'De Morgan      not(x|y) = not x & not y': (2, lambda x, y: (NOT(OR(x, y)), AND(NOT(x), NOT(y)))),
    'distributivity x&(y|z) = (x&y)|(x&z)': (3, lambda x, y, z: (AND(x, OR(y, z)), OR(AND(x, y), AND(x, z)))),
    'distributivity x|(y&z) = (x|y)&(x|z)': (3, lambda x, y, z: (OR(x, AND(y, z)), AND(OR(x, y), OR(x, z)))),
    'absorption     x&(x|y) = x':          (2, lambda x, y: (AND(x, OR(x, y)), x)),
    'absorption     x|(x&y) = x':          (2, lambda x, y: (OR(x, AND(x, y)), x)),
    'excluded mid.  x|not x = T':          (1, lambda x: (OR(x, NOT(x)), K(True))),
    'contradiction  x&not x = F':          (1, lambda x: (AND(x, NOT(x)), K(False))),
    'if-and         if(c,y,F) = c&y':      (2, lambda c, y: (IF(c, y, K(False)), AND(c, y))),
}
for name, (k, law) in LAWS.items():
    fails_state = [xs for xs in itertools.product(ATOMS, repeat=k) if st(law(*xs)[0]) != st(law(*xs)[1])]
    fails_value = [xs for xs in itertools.product(ATOMS, repeat=k) if law(*xs)[0] != law(*xs)[1]]
    ex = fails_state[0] if fails_state else (fails_value[0] if fails_value else None)
    exs = '' if ex is None else '  e.g. ' + ','.join(nm(v) for v in ex) + ' -> ' + ' vs '.join(
        (fmt(v) if known(v) else v[0] + str(list(v[1]))) for v in law(*ex))
    print(f'{name:42s} state-level:{"holds" if not fails_state else "FAILS(%d)" % len(fails_state):10s} '
          f'value-level:{"holds" if not fails_value else "FAILS(%d)" % len(fails_value):10s}{exs}')

# ---- monotonicity: refining a non-known operand to anything must not change a known output ----
def refinements(v):
    return [v] if known(v) else ATOMS
OPS = {'and': (2, AND), 'or': (2, OR), 'not': (1, NOT), 'eq': (2, EQ),
       'if(c,y,n)': (3, IF), 'default(x,if_unknown=T)': (1, lambda x: DEFAULT(x, if_unknown=K(True))),
       'default(x,if_absent=T)': (1, lambda x: DEFAULT(x, if_absent=K(True)))}
for name, (k, f) in OPS.items():
    viol = []
    for xs in itertools.product(ATOMS, repeat=k):
        out = f(*xs)
        if not known(out): continue
        for ys in itertools.product(*[refinements(x) for x in xs]):
            if f(*ys) != out: viol.append((xs, ys, out, f(*ys)))
    print(f'monotone (non-known ⊑ anything) {name:28s}: ' + ('holds' if not viol else
          f'FAILS, e.g. {",".join(nm(v) for v in viol[0][0])} -> {fmt(viol[0][2])}; refined {",".join(nm(v) for v in viol[0][1])} -> {fmt(viol[0][3])}'))
# composite: default(x and y, if_unknown=T)
f = lambda x, y: DEFAULT(AND(x, y), if_unknown=K(True))
x, y = N('U', 'u1'), N('A', 'a1')
print('composite default(U and A, if_unknown=T) =', fmt(f(x, y)), '; refine U->T gives', fmt(f(K(True), y)), '; refine U->F gives', fmt(f(K(False), y)))
