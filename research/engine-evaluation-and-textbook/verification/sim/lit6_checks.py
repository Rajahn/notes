"""Numerical checks for lit-6 report (LLM programs & self-evolving agents).

Run: python3 -I lit6_checks.py
All inputs are copied from verified sources (paper tables) or the repository's experiment postmortem.
"""
import itertools, math, random
from fractions import Fraction as F

print('=' * 70)
print('1. Reflector paper (arXiv:2609.32452) Table 2: Acr (%) by strategy x dataset')
datasets = ['LiveBench-Math', 'OlympiadBench', 'GPQA', 'HotpotQA', 'IFBench']
acr = {  # copied from Table 2 (initial paired test evaluation)
    'Failures-only':   [7.5, 2.2, 19.6, 0.0, 19.2],
    'Natural-mix':     [17.5, 0.0, 10.3, 7.3, 19.2],
    'Balanced-mix':    [25.0, 5.4, 16.5, 0.0, 11.5],
    'No-examples':     [20.0, 2.2, 17.5, 0.0, 42.3],
    'No-examples+Val': [22.5, 5.4, 19.6, 0.0, 23.1],
    'Alternating':     [10.0, 9.7, 15.5, 3.6, 23.1],
    'LLM-judge':       [20.0, 0.0, 0.0, 0.0, 19.2],
    'No-knowledge':    [17.5, 3.2, 11.3, 0.0, 23.1],
    'With-knowledge':  [27.5, 8.6, 14.4, 5.5, 19.2],
}
for j, d in enumerate(datasets):
    col = [v[j] for v in acr.values()]
    print(f'  {d:15s} min={min(col):5.1f} max={max(col):5.1f}')
allv = [x for v in acr.values() for x in v]
print(f'  ALL 45 cells    min={min(allv):.1f} max={max(allv):.1f} '
      f'zeros={sum(x == 0 for x in allv)} median={sorted(allv)[len(allv)//2]:.1f}')

print('=' * 70)
print('2. GEPA SelectCandidate f[Phi] vs dossier gepa_leadership.instance_wins (binary scores)')


def gepa_f(S):
    """S: list of candidate score vectors (0/1). Returns dict idx->f for non-dominated."""
    n = len(S[0])
    best = [max(s[i] for s in S) for i in range(n)]
    P = [{k for k, s in enumerate(S) if s[i] == best[i]} for i in range(n)]
    C = set().union(*P)
    front = {k: {i for i in range(n) if k in P[i]} for k in C}
    D = set()
    changed = True
    while changed:  # remove candidates whose front-set is a strict subset of another's
        changed = False
        for k in sorted(C - D):
            if any(front[k] < front[q] for q in C - D if q != k):
                D.add(k); changed = True; break
    return {k: sum(1 for i in range(n) if k in P[i]) for k in C - D}


def dossier_wins(S):
    correct = [{i for i, v in enumerate(s) if v} for s in S]
    leaders = [k for k in range(len(S)) if not any(correct[k] < correct[q] for q in range(len(S)))]
    solved = set().union(*(correct[k] for k in leaders))
    tied = len(S[0]) - len(solved)
    return {k: len(correct[k]) + tied for k in leaders}


random.seed(0)
mismatch = 0
for trial in range(3000):
    m, n = random.randint(2, 6), random.randint(3, 12)
    S = [[int(random.random() < .5) for _ in range(n)] for _ in range(m)]
    g, d = gepa_f(S), dossier_wins(S)
    if g != d:
        # only empty-correct-set corner case is expected to differ
        mismatch += 1
print(f'  random trials with differing (frontier set, weights): {mismatch}/3000')
# corner case: a candidate solving nothing while another solves something
S = [[0, 0, 0], [1, 0, 0]]
print('  corner case S=[[0,0,0],[1,0,0]] gepa', gepa_f(S), 'dossier', dossier_wins(S))

print('=' * 70)
print('3. dossier STEPPING_STONE band vs 2:1 break-even (dossier.py:488-490, 354-363)')
fp_w, fn_w = F(2), F(1)
for goal_p in (None, F(8, 10)):
    margin = max(float(goal_p or 0), min(.85, float(fp_w / (fp_w + fn_w) + F(1, 10))))
    print(f'  goal precision={goal_p}: default target_margin={margin:.4f}')
be = fp_w / (fp_w + fn_w)
print(f'  break-even marginal precision for gain=fn_w*TP-fp_w*FP>0 : >{float(be):.4f}')
print('  => STEPPING_STONE band [0.40, 0.80): sub-band [0.40, 0.6667] is net cost-increasing,'
      ' (0.6667, 0.80) is already net cost-decreasing')
for tp, fp in [(5, 3), (2, 1), (3, 1), (4, 1)]:
    print(f'   TP={tp} FP={fp} precision={tp/(tp+fp):.3f} gain(2:1)={int(fn_w*tp - fp_w*fp)}')

print('=' * 70)
print('4. Check-set resolution (numbers from the repository postmortem)')


def wilson(k, n, z=1.959963984540054):
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


for name, tp, fp, fn in [('P0', 18, 4, 26), ('V8', 22, 5, 22), ('V6', 26, 5, 18)]:
    r = wilson(tp, tp + fn); p = wilson(tp, tp + fp)
    print(f'  {name}: recall {tp}/{tp+fn}={tp/(tp+fn):.4f} 95%Wilson[{r[0]:.3f},{r[1]:.3f}]  '
          f'precision {tp}/{tp+fp}={tp/(tp+fp):.4f} [{p[0]:.3f},{p[1]:.3f}]  L2={2*fp+fn}')
# best case for V8 vs P0: 4 discordant positives all favouring V8, none favouring P0
for k in (4, 8):
    p_two = min(1.0, 2 * (0.5 ** k))
    print(f'  exact sign test, {k} discordant all in favour: two-sided p={p_two:.4f}')

print('=' * 70)
print('5. Occam bound (Blumer et al. 1987) with K bytes of description, consistent learner')
for K_bytes in (200, 1000, 4000):
    bits = 8 * K_bytes
    for n in (224, 450):
        eps = (bits * math.log(2) + math.log(1 / 0.05)) / n
        print(f'  K={K_bytes:5d}B n={n}: eps <= {eps:.2f}' + ('  (vacuous)' if eps >= 1 else ''))

print('=' * 70)
print('6. Non-adaptive union bound for k holdout queries (lower bound on what adaptivity costs)')
for n_label, n in (('check all 224', 224), ('check positives 44', 44)):
    for k in (1, 12):
        eps = math.sqrt(math.log(2 * k / 0.05) / (2 * n))
        print(f'  {n_label}: k={k:2d} queries, delta=0.05 -> |err| <= {eps:.3f}')

print('=' * 70)
print('7. Four-state AND-guard counterexamples (semantics.md operator table)')
T, Fa, U, A, E = 'T', 'F', 'U', 'A', 'E'
rank = {A: 1, U: 2, E: 3}


def merge(*xs):
    return max((x for x in xs if x not in (T, Fa)), key=lambda x: rank[x])


def AND(*xs):
    if Fa in xs: return Fa
    if all(x == T for x in xs): return T
    return merge(*xs)


def OR(*xs):
    if T in xs: return T
    if all(x == Fa for x in xs): return Fa
    return merge(*xs)


def DEFAULT(x, if_unknown=None, if_absent=None):
    if x == U and if_unknown is not None: return if_unknown
    if x == A and if_absent is not None:
        return if_absent
    return x


states = [T, Fa, U, A, E]
changed_outside = []
for a, b, g in itertools.product(states, repeat=3):
    before = DEFAULT(OR(a, b), if_unknown=T)
    after = DEFAULT(OR(AND(a, g), b), if_unknown=T)
    if before != after and a != T:
        changed_outside.append((a, b, g, before, after))
print('  out = $default(A or B, if_unknown:true); guard A := A and G')
print('  output changes on cases where A is NOT known-true (outside A hit set):')
for row in changed_outside:
    print('   A=%s B=%s G=%s : %s -> %s' % row)
plain = [(a, b, g) for a, b, g in itertools.product([T, Fa], repeat=3)
         if OR(a, b) != OR(AND(a, g), b) and a != T]
print('  two-valued (known only) case, changes outside A hit set:', plain)
