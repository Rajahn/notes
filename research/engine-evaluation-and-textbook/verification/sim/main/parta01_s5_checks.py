"""Report 01, section 5 (optimization and operations research): independent recomputation.

Standard library only. Repo functions are imported read-only (python3 -B).
"""
import math
import os
import sys
from fractions import Fraction
from itertools import combinations, permutations
from pathlib import Path

ENGINE = os.environ.get('ENGINE_REPO')
if not ENGINE or not (Path(ENGINE) / 'cli' / 'iteration' / 'choose.py').is_file():
    raise SystemExit('ENGINE_REPO 未设置或不是引擎仓库：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')
sys.path.insert(0, str(Path(ENGINE) / 'cli' / 'iteration'))
import choose  # noqa: E402


def binom_pmf(n, k, p):
    return math.comb(n, k) * p ** k * (1 - p) ** (n - k)


def binom_sf(n, k, p):
    """P(X >= k)."""
    return sum(binom_pmf(n, j, p) for j in range(max(k, 0), n + 1))


def binom_cdf(n, k, p):
    return sum(binom_pmf(n, j, p) for j in range(0, min(k, n) + 1))


print('== S5.1 geometry of a hard double threshold ==')
NPOS, NNEG = 96, 354
pts = {'P0': (38, 7), 'A': (60, 0), 'E': (74, 12), 'X': (78, 19), 'B': (96, 25), 'D': (88, 50), 'ALLPOS': (96, 354)}
goal = {'precision': Fraction(4, 5), 'recall': Fraction(4, 5)}
for name, (tp, fp) in pts.items():
    fn = NPOS - tp
    f1 = 2 * tp / (2 * tp + fp + fn)
    feas = choose.feasible_counts(tp, fp, fn, goal)
    corr = choose.corrections_to_goal(tp, fp, fn, goal)
    print(f'  {name:7s} TP={tp:3d} FP={fp:3d} P={tp/(tp+fp):.4f} R={tp/NPOS:.4f} F1={f1:.4f} L2={fn+2*fp:4d} '
          f'feasible={feas} corrections={corr["total"]} (+TP {corr["true_positives_to_add"]}, -FP {corr["false_positives_to_remove"]})')
# hull between A and B at FP=19
theta = Fraction(19, 25)
hull_tp = 60 + theta * (96 - 60)
print(f'  mix of A and B at FP=19: TP={float(hull_tp):.2f}; X is below by {float(hull_tp) - 78:.2f}')
# scan weight ratios w_FP/w_FN over a fine grid, record the winners of w_FP*FP + w_FN*FN
winners = set()
for i in range(0, 200001):
    ratio = i / 1000
    best = min(pts, key=lambda n: ratio * pts[n][1] + (NPOS - pts[n][0]))
    winners.add(best)
print('  weighted-sum winners over w_FP/w_FN in [0,200]:', sorted(winners))
print('  A beats B iff w_FP/w_FN >', Fraction(36, 25), '=', 36 / 25)
print('  F1 argmax:', max(pts, key=lambda n: 2 * pts[n][0] / (2 * pts[n][0] + pts[n][1] + NPOS - pts[n][0])))
# epsilon-constraint: min FP s.t. TP >= c (tie -> larger TP)
found = []
for c in range(0, 97):
    cands = [n for n in pts if pts[n][0] >= c]
    best = min(cands, key=lambda n: (pts[n][1], -pts[n][0]))
    if best not in found:
        found.append(best)
print('  epsilon-constraint sweep finds:', found)
pareto = [n for n in pts if not any((pts[m][0] >= pts[n][0] and pts[m][1] <= pts[n][1] and pts[m] != pts[n]) for m in pts)]
print('  Pareto set:', pareto)
pool = [n for n in pts if choose.feasible_counts(pts[n][0], pts[n][1], NPOS - pts[n][0], goal)]
print('  feasible pool:', pool)
rest = {n: v for n, v in pts.items() if n != 'X'}
print('  without X, lowest L2:', min(rest, key=lambda n: (NPOS - rest[n][0]) + 2 * rest[n][1]),
      '; fewest corrections:', min(rest, key=lambda n: choose.corrections_to_goal(rest[n][0], rest[n][1], NPOS - rest[n][0], goal)['total']))

print('\n== S5.2 Neyman-Pearson boundary randomization (3-point example) ==')
p0, p1, alpha = (0.1, 0.1, 0.8), (0.5, 0.4, 0.1), 0.15
best = (0, None)
for r in range(0, 4):
    for S in combinations(range(3), r):
        size = sum(p0[i] for i in S)
        power = sum(p1[i] for i in S)
        if size <= alpha + 1e-12 and power > best[0]:
            best = (power, S)
print('  best deterministic test: reject', best[1], 'power', best[0])
print('  randomized: reject a, reject b w.p. 1/2 -> size', 0.1 + 0.5 * 0.1, 'power', 0.5 + 0.5 * 0.4)

print('\n== S5.3 safety margin of an at-the-threshold program ==')
# exact: true precision 0.8 and recall 0.8 on check (44 positives, 180 negatives)
npos, nneg = 44, 180
fpr = (0.2 / 0.8) * (0.8 * npos) / nneg
pr = binom_sf(npos, 36, 0.8)
joint = 0.0
pp = 0.0
for t in range(0, npos + 1):
    pt = binom_pmf(npos, t, 0.8)
    for f in range(0, nneg + 1):
        pf = binom_pmf(nneg, f, fpr)
        if t + f > 0 and Fraction(t, t + f) >= Fraction(4, 5):
            pp += pt * pf
            if t >= 36:
                joint += pt * pf
print(f'  FPR making true precision 0.8: {fpr:.4f}; P(recall>=0.8)={pr:.3f}; P(precision>=0.8)={pp:.3f}; '
      f'P(both)={joint:.3f}; product={pr*pp:.3f}')


def cp_lower(k, n, delta):
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if binom_sf(n, k, mid) > delta:
            hi = mid
        else:
            lo = mid
    return lo


for n in (97, 96, 44, 27):
    k = next(k for k in range(n + 1) if cp_lower(k, n, 0.10) >= 0.8)
    print(f'  n={n}: need k>={k} ({k/n:.3f}) for a one-sided 90% lower bound >= 0.8')

print('\n== S5.4 cost ratio versus threshold: the mismatch band ==')
for wfp, wfn in ((1, 1), (2, 1), (4, 1), (9, 1)):
    print(f'  w_FP:w_FN={wfp}:{wfn} -> a branch lowers L iff marginal precision > {Fraction(wfp, wfp+wfn)}')
for label, tp, fp, n in (('P0 visible', 38, 7, 96), ('P0 check', 18, 4, 44), ('V8 visible', 41, 8, 96), ('V8 check', 22, 5, 44)):
    slack = Fraction(tp, 5) - Fraction(4 * fp, 5)
    row = []
    for q in (Fraction(2, 3), Fraction(7, 10), Fraction(3, 4)):
        row.append(float(slack * q / (Fraction(4, 5) - q)))
    need = math.ceil(Fraction(4, 5) * n)
    allowed = need // 4 - fp
    print(f'  {label}: slack={float(slack):.1f}; TP absorbable at q=2/3,0.70,0.75: {[round(x,1) for x in row]}; '
          f'to goal: +{need-tp} TP with <= {allowed} new FP -> min avg marginal precision {(need-tp)/(need-tp+allowed):.4f}')
best = min(((t - 38) / ((t - 38) + (t // 4 - 7)), t) for t in range(77, 97))
print(f'  visible, scanning end points: lowest required marginal precision {best[0]:.4f} at TP_final={best[1]}')
for removed in (2, 4):
    print(f'  visible, purify {removed} parent FP first: {39/(39+12+removed):.4f}; check: {18/(18+5+removed):.4f}')

print('\n== S5.5 unions: what composes and what does not ==')
print('  sequential increments 38/7 +4/1 +8/2 +12/3:',
      [round(x, 4) for x in (42/50, 50/60, 62/75)])
print('  two standalone 80% modules sharing 8 TP, disjoint 2 FP each: union', round(8/12, 4))
print('  P0 + C1 + C2 (8 new TP shared; 2 and 3 new FP):', round(46/55, 4), round(46/56, 4), round(46/58, 4))
print('  leave-one-out: unique 4TP/1FP each, 5 shared FP: union', round(8/15, 4))
# precision is neither monotone, submodular nor supermodular: m1={n1}, m2={p1}, x={p2}
def prec(S):
    hit = set().union(*S) if S else set()
    tp = len([c for c in hit if c.startswith('p')])
    return Fraction(tp, len(hit)) if hit else Fraction(0)
m1, m2, x = {'n1'}, {'p1'}, {'p2'}
print('  gain of x at {m2}:', prec([m2, x]) - prec([m2]), '; at {m1,m2}:', prec([m1, m2, x]) - prec([m1, m2]),
      '; at {m1}:', prec([m1, x]) - prec([m1]))
print('  number of unions tried at 16 branches:', 2 ** 16)

print('\n== S5.6 SPRT on marginal precision, q0=2/3 vs q1=0.85, alpha=beta=0.1 ==')
q0, q1, a, b = 2 / 3, 0.85, 0.1, 0.1
zt, zf = math.log(q1 / q0), math.log((1 - q1) / (1 - q0))
A, B = math.log((1 - b) / a), math.log(b / (1 - a))
print(f'  increments: TP {zt:+.4f}, FP {zf:+.4f}; thresholds {B:+.4f} .. {A:+.4f}; one FP cancels {abs(zf)/zt:.2f} TPs')
print(f'  consecutive TPs to accept H1: {math.ceil(A/zt)}; consecutive FPs to accept H0: {math.ceil(B/zf)}')
for q, name in ((q0, 'H0'), (q1, 'H1')):
    ez = q * zt + (1 - q) * zf
    wald = ((1 - a) * B + a * A) / ez if name == 'H0' else (b * B + (1 - b) * A) / ez
    # exact by dynamic programming on (tp, fp) counts
    alive = {(0, 0): 1.0}
    en = acc = 0.0
    for step in range(1, 4000):
        nxt = {}
        for (t, f), pr_ in alive.items():
            for dt, df, w in ((1, 0, q), (0, 1, 1 - q)):
                s = (t + dt) * zt + (f + df) * zf
                p_ = pr_ * w
                if s >= A:
                    acc += p_
                    en += step * p_
                elif s <= B:
                    en += step * p_
                else:
                    nxt[(t + dt, f + df)] = nxt.get((t + dt, f + df), 0.0) + p_
        alive = nxt
        if sum(alive.values()) < 1e-13:
            break
    kl = q * math.log(q / (q1 if name == 'H0' else q0)) + (1 - q) * math.log((1 - q) / (1 - (q1 if name == 'H0' else q0)))
    print(f'  {name}: E[z]={ez:+.4f}; Wald ASN={wald:.2f}; exact E[N]={en:.2f}; P(accept H1)={acc:.4f}; '
          f'change-of-measure bound log(1/(2.4*0.1))/KL={math.log(1/(2.4*0.1))/kl:.2f}')
print(f'  pilot +2TP/0FP: {2*zt:.3f} of {A:.3f} = {2*zt/A:.0%}')
for n, kmin in ((37, None),):
    k = next(k for k in range(n + 1) if binom_sf(n, k, q0) <= a)
    print(f'  fixed-sample n={n}: reject H0 if TP>={k}; size {binom_sf(n,k,q0):.4f}; power {binom_sf(n,k,q1):.4f}')

print('\n== S5.7 rare mechanisms: the bottleneck is hits ==')
pi = 0.015
print(f'  P(0 hits in 48 random cases)={(1-pi)**48:.4f}')
n = next(n for n in range(1, 5000) if 1 - binom_cdf(n, 2, pi) >= 0.95)
print(f'  smallest n with P(>=3 hits)>=0.95: {n}')
print(f'  expected hits: visible {450*pi:.2f}; visible+check {674*pi:.2f}; check positives share {224*pi:.2f}')
for s, rho in ((0.05, 0.9), (0.10, 0.9), (0.10, 0.6), (0.20, 0.9)):
    print(f'  routing s={s:.2f}, rho={rho:.1f}: calls {s*450:.0f}, hits {rho*pi*450:.2f}, calls/hit {s/(rho*pi):.1f} '
          f'(random {1/pi:.1f}); gain x{rho/s:.1f}')
for tp_, fp_ in ((2, 0), (4, 0), (6, 0), (4, 1)):
    # Beta(1,1) prior: posterior Beta(tp+1, fp+1); P(q > 2/3)
    aa, bb = tp_ + 1, fp_ + 1
    # regularized incomplete beta via binomial identity: P(Beta(a,b) <= x) = P(Bin(a+b-1, x) >= a)
    cdf = binom_sf(aa + bb - 1, aa, 2 / 3)
    print(f'  posterior P(q>2/3 | {tp_}TP/{fp_}FP) = {1-cdf:.3f}')

print('\n== S5.8 budget book-keeping ==')
left = 4000 - 815
panel = (450 - 45) + (224 - 22)
print(f'  remaining {left}; one full panel round (visible + check) {panel}; rounds {left/panel:.2f}')

print('\n== S5.9 feasible-arm identification: the constraint gap ==')
for label, p_ in (('V8 check precision 22/27', 22 / 27), ('V8 visible precision 41/49', 41 / 49), ('P0 check 18/22', 18 / 22)):
    gap = p_ - 0.8
    print(f'  {label}: gap {gap:.4f} -> H >= {1/gap**2:,.0f}')
for delta_ in (0.05, 0.10):
    H2 = 2 / delta_ ** 2
    T = 8 * H2 * 1
    print(f'  two arms, gap {delta_}: sequential-halving exponent reaches 1 at T = 8*H2*log2(2) = {T:,.0f} pulls')
