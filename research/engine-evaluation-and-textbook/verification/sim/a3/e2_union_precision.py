"""E2: precision of an OR-union, standalone-vs-incremental counterexample, gap arithmetic and Monte Carlo.

Assumptions (stated in the report): increments of different modules are disjoint unless an overlap is
modelled explicitly; blind hits ~ Poisson; TP among hits ~ Binomial(hits, true precision).
"""
import math
import numpy as np
from fractions import Fraction

# ---- 1. weighted-average identity (exact check on random integers)
rng = np.random.default_rng(0)
for _ in range(10000):
    k = rng.integers(1, 6)
    tp = rng.integers(0, 20, k); fp = rng.integers(0, 20, k)
    if (tp + fp).min() == 0:
        continue
    n = tp + fp
    union = Fraction(int(tp.sum()), int(n.sum()))
    avg = sum(Fraction(int(n[i]), int(n.sum())) * Fraction(int(tp[i]), int(n[i])) for i in range(k))
    assert union == avg
print('identity P(union) = sum_k (n_k/N) p_k verified on 10000 random cases')

# ---- 2. minimal counterexample: each module 80% standalone (relative to P0), shared TP, private FP
A = {'t1', 't2', 't3', 't4', 'fA'}; B = {'t1', 't2', 't3', 't4', 'fB'}
u = A | B
print('counterexample: A=4TP/1FP (80%%), B=4TP/1FP (80%%), union=%d TP/%d FP = %.4f' % (
    4, 2, 4 / 6))
# smallest: a module needs >=4 TP to reach 80% with 1 FP, so 4+1 per module is minimal.

# ---- 3. gap arithmetic
def need(tp, fp, pos, p=Fraction(4, 5), r=Fraction(4, 5)):
    tp_req = math.ceil(r * pos)
    fp_max = math.floor(Fraction(tp_req) * (1 - p) / p)
    d_tp = max(0, tp_req - tp); d_fp = fp_max - fp
    return tp_req, fp_max, d_tp, d_fp, (Fraction(d_tp, d_tp + d_fp) if d_tp + max(d_fp, 0) else None)

for name, tp, fp, pos in [('visible P0', 38, 7, 96), ('blind P0', 18, 4, 44), ('visible V8', 41, 8, 96),
                          ('blind V8', 22, 5, 44), ('visible V6', 49, 7, 96), ('blind V6', 26, 5, 44)]:
    tp_req, fp_max, d_tp, d_fp, mp = need(tp, fp, pos)
    print('%-11s TP>=%d FP<=%d  -> +TP>=%d, +FP<=%d, min mean marginal precision of the additions = %s (%.4f)' % (
        name, tp_req, fp_max, d_tp, d_fp, mp, float(mp)))

# ---- 4. Monte Carlo
def blind_after(base_tp, base_fp, pis, lam, rng, overlap=0.0):
    hits = rng.poisson(lam, len(pis))
    tp = rng.binomial(hits, pis)
    fp = hits - tp
    tp_eff = rng.binomial(tp, 1 - overlap)            # TP already covered by earlier modules count once
    TP, FP = min(base_tp + tp_eff.sum(), 44), base_fp + fp.sum()   # at most 44 blind positives
    return TP, FP

def scenario_fixed(pi, lam=4.5, overlap=0.0, base=(18, 4), n=200000, seed=1):
    rng = np.random.default_rng(seed)
    hits = rng.poisson(lam, (n, 5)); tp = rng.binomial(hits, pi); fp = hits - tp
    tp = rng.binomial(tp, 1 - overlap)
    TP = np.minimum(base[0] + tp.sum(1), 44); FP = base[1] + fp.sum(1)   # at most 44 blind positives
    prec_ok = 5 * TP >= 4 * (TP + FP)          # TP/(TP+FP) >= 0.8, exact integer test
    both = prec_ok & (TP >= 36)
    return prec_ok.mean(), both.mean(), TP.mean(), FP.mean()

print('\nScenario A: 5 modules, true incremental precision pi exactly, disjoint, blind hits ~ Poisson(4.5) each')
for pi in (0.75, 0.80, 0.85, 0.90, 0.95):
    pr, both, tpm, fpm = scenario_fixed(pi)
    print('  pi=%.2f  P(blind precision>=0.8)=%.3f  P(dual 80%%)=%.3f  E[TP]=%.1f E[FP]=%.1f' % (pi, pr, both, tpm, fpm))
print('Scenario A with lam chosen so expected gain reaches TP 36 exactly (lam = 18/(5 pi))')
for pi in (0.80, 0.85, 0.90, 0.95):
    pr, both, tpm, fpm = scenario_fixed(pi, lam=18 / (5 * pi))
    print('  pi=%.2f lam=%.2f P(prec)=%.3f P(dual)=%.3f E[TP]=%.1f E[FP]=%.1f' % (pi, 18 / (5 * pi), pr, both, tpm, fpm))
print('Scenario A with TP overlap 25% between modules (FP disjoint), pi=0.8/0.9')
for pi in (0.8, 0.9):
    pr, both, tpm, fpm = scenario_fixed(pi, overlap=0.25)
    print('  pi=%.2f overlap=.25 P(prec)=%.3f P(dual)=%.3f E[TP]=%.1f E[FP]=%.1f' % (pi, pr, both, tpm, fpm))

def scenario_selected(prior_mean, t_v, prior_k=10.0, lam_v=9.0, lam_b=4.5, n=20000, seed=2, base=(18, 4)):
    """Candidate modules: pi ~ Beta(prior_mean*k, (1-prior_mean)*k). Visible hits ~ Poisson(lam_v).
    Selected iff visible TP>=3 (support proxy), observed visible precision >= t_v and 1*TP - 2*FP > 0.
    Take the first 5 selected modules; score them on the blind set (fresh hits)."""
    rng = np.random.default_rng(seed)
    a, b = prior_mean * prior_k, (1 - prior_mean) * prior_k
    ok_p = ok_both = 0; sel_pi = []; tried = 0
    for _ in range(n):
        chosen = []
        while len(chosen) < 5:
            tried += 1
            pi = rng.beta(a, b); h = rng.poisson(lam_v); tp = rng.binomial(h, pi); fp = h - tp
            if tp >= 3 and tp >= t_v * h and tp - 2 * fp > 0:
                chosen.append(pi)
        sel_pi += chosen
        TP, FP = blind_after(base[0], base[1], np.array(chosen), lam_b, rng)
        ok_p += 5 * TP >= 4 * (TP + FP); ok_both += (5 * TP >= 4 * (TP + FP)) and TP >= 36
    return ok_p / n, ok_both / n, float(np.mean(sel_pi)), tried / n

print('\nScenario B: selection on visible (Beta prior, k=10), 5 selected modules scored on blind')
for m in (0.6, 0.7, 0.8):
    for t in (0.8, 0.85, 0.9, 1.0):
        p, both, mpi, tried = scenario_selected(m, t)
        print('  prior mean=%.1f  visible threshold t_v=%.2f  mean true pi of selected=%.3f  '
              'P(blind prec>=0.8)=%.3f  P(dual)=%.3f  candidates screened/run=%.1f' % (m, t, mpi, p, both, tried))
