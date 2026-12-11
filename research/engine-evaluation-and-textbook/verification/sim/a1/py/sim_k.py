"""P5(iii) extension: k-way AND of cues. Positives carry all k cues; negatives carry each cue
independently w.p. p. Continuous Bayes LR vs crisp rules with ONE common threshold per question:
AND-of-all, and best 'count >= m' (= best symmetric Boolean function of the k crisp facts),
and the naive design-doc rule: each question thresholded at its own 80%-recall point, then AND.

Threshold grid: step 0.01. (An earlier version used step 0.1 and under-reported the crisp rules:
recall at the feasibility boundary is a sawtooth in the threshold, so a coarse grid misses the peak.
The exact, closed-form version of the crisp columns is in sim/main/parta04_graded_outlet.py.)"""
import numpy as np
from math import comb
rng = np.random.default_rng(11); PI = 96 / 450; N = 200_000

def pr_metrics(tp, fp):
    prec = np.where(tp + fp > 0, tp / np.maximum(tp + fp, 1e-300), 1); rec = tp / PI
    ok = prec >= .8 - 1e-12
    return (rec[ok].max() if ok.any() else 0.0), ((2 * fp + PI - tp) * 450).min()

for k, p, d in ((2, .15, 2.0), (4, .2, 1.6), (6, .25, 1.3)):
    cues = np.r_[np.ones((N, k)), (rng.random((N, k)) < p)].astype(float)
    h = np.r_[np.ones(N), np.zeros(N)]
    s = rng.standard_normal((2 * N, k)) + d * cues
    f1 = np.exp(-(s - d) ** 2 / 2); f0 = np.exp(-s ** 2 / 2)
    l1 = f1.prod(1); l0 = (p * f1 + (1 - p) * f0).prod(1)
    post = PI * l1 / (PI * l1 + (1 - PI) * l0)
    o = np.argsort(-post); w1 = PI / N; w0 = (1 - PI) / N
    cont = pr_metrics(np.cumsum(h[o]) * w1, np.cumsum(1 - h[o]) * w0)
    best_and, best_cnt = (0, 1e9), (0, 1e9)
    for t in np.linspace(-1, 4, 501):
        c = (s > t).sum(1)
        for m in range(1, k + 1):
            pred = c >= m
            tp = (pred & (h == 1)).sum() * w1; fp = (pred & (h == 0)).sum() * w0
            r = pr_metrics(np.array([0, tp]), np.array([0, fp]))
            best_cnt = (max(best_cnt[0], r[0]), min(best_cnt[1], r[1]))
            if m == k: best_and = (max(best_and[0], r[0]), min(best_and[1], r[1]))
    t80 = np.quantile(s[:N, 0], .2)   # each question at its own 80% recall
    pred = (s > t80).all(1)
    naive = (pred[:N].mean(), (pred[N:].mean()))
    prec = PI * naive[0] / (PI * naive[0] + (1 - PI) * naive[1])
    print(f'k={k} p={p} d={d}:  cont R@P80={cont[0]:.3f} L2={cont[1]:.1f} | crisp AND(best t) R@P80={best_and[0]:.3f} L2={best_and[1]:.1f}'
          f' | crisp count>=m R@P80={best_cnt[0]:.3f} L2={best_cnt[1]:.1f} | naive per-question-80%-recall AND: recall={naive[0]:.3f} (0.8^k={0.8**k:.3f}) precision={prec:.3f}')
