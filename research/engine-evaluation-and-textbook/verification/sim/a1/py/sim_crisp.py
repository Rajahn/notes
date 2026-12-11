"""P5(iii)/P6: how much does crisp (Bool / yes-unknown-no) truncation lose before a downstream AND/OR,
compared with combining the continuous scores?  Base rate pi = 96/450 (visible clean benchmark).
Metrics per scenario (population Monte Carlo, N per class large):
  R@P80 = max recall subject to precision >= 0.80;   L2/450 = min expected (2 FP + FN) on 450 cases;
  I(H;.) mutual information in bits (Blackwell: a garbling can only lose information).
Rules compared:
  cont   : Bayes-optimal statistic on the continuous scores (exact likelihood ratio of the model)
  bool   : each score thresholded once (two thresholds, grid); best of AND / OR / single
  bool*  : same thresholds, best arbitrary Boolean function of the 4 cells (LR-ordered cells)
  tern*  : each score cut into yes/unknown/no (two thresholds each, grid); best arbitrary function of 9 cells
"""
import numpy as np
rng = np.random.default_rng(2026)
PI = 96 / 450
N = 150_000

def mi(h, cells_or_post, is_post=False):
    p1 = h.mean()
    Hy = -(p1 * np.log2(p1) + (1 - p1) * np.log2(1 - p1))
    if is_post:
        post = np.clip(cells_or_post, 1e-12, 1 - 1e-12)
        Hc = -(post * np.log2(post) + (1 - post) * np.log2(1 - post)).mean()
        return Hy - Hc
    tot = 0.0
    for c in np.unique(cells_or_post):
        m = cells_or_post == c; w = m.mean(); q = np.clip(h[m].mean(), 1e-12, 1 - 1e-12)
        tot += w * -(q * np.log2(q) + (1 - q) * np.log2(1 - q))
    return Hy - tot

def curve_from_score(h, s):
    """precision/recall over all thresholds of a continuous score (h weighted to base rate PI)."""
    o = np.argsort(-s, kind='stable'); hs = h[o]
    w1 = PI / h.sum(); w0 = (1 - PI) / (len(h) - h.sum())
    tp = np.cumsum(hs) * w1; fp = np.cumsum(1 - hs) * w0
    return tp, fp

def metrics_from_tp_fp(tp, fp):
    prec = np.where(tp + fp > 0, tp / np.maximum(tp + fp, 1e-300), 1)
    rec = tp / PI
    ok = prec >= 0.8 - 1e-12
    r80 = rec[ok].max() if ok.any() else 0.0
    l2 = (2 * fp + (PI - tp)) * 450
    return r80, min(l2.min(), PI * 450)

def cell_rule(h, cells):
    """best arbitrary function of discrete cells: order cells by LR, sweep."""
    keys, inv = np.unique(cells, return_inverse=True)
    w1 = PI / h.sum(); w0 = (1 - PI) / (len(h) - h.sum())
    tpc = np.bincount(inv, weights=h) * w1; fpc = np.bincount(inv, weights=1 - h) * w0
    order = np.argsort(-(tpc + 1e-15) / (fpc + 1e-15))
    tp = np.concatenate([[0], np.cumsum(tpc[order])]); fp = np.concatenate([[0], np.cumsum(fpc[order])])
    return metrics_from_tp_fp(tp, fp)

def andor(h, a, b):
    best = (0.0, PI * 450)
    w1 = PI / h.sum(); w0 = (1 - PI) / (len(h) - h.sum())
    for rule in (a & b, a | b, a, b):
        tp = (rule & (h == 1)).sum() * w1; fp = (rule & (h == 0)).sum() * w0
        r80, l2 = metrics_from_tp_fp(np.array([0, tp]), np.array([0, fp]))
        best = (max(best[0], r80), min(best[1], l2))
    return best

def evaluate(name, h, s1, s2, post):
    tp, fp = curve_from_score(h, post)
    cont = metrics_from_tp_fp(tp, fp)
    grid = np.quantile(np.concatenate([s1, s2]), np.linspace(0.02, 0.98, 21))
    best_b, best_bs, best_t = (0, 1e9), (0, 1e9), (0, 1e9)
    mib = mit = 0.0
    for t1 in grid:
        a = s1 > t1
        for t2 in grid:
            b = s2 > t2
            r = andor(h, a, b); best_b = (max(best_b[0], r[0]), min(best_b[1], r[1]))
            cells = a.astype(int) * 2 + b
            r = cell_rule(h, cells); best_bs = (max(best_bs[0], r[0]), min(best_bs[1], r[1]))
            mib = max(mib, mi(h, cells))
    tg = grid[::3]  # 7 cut points
    for lo1 in tg:
        for hi1 in tg[tg > lo1]:
            t1c = np.digitize(s1, [lo1, hi1])
            for lo2 in tg:
                for hi2 in tg[tg > lo2]:
                    cells = t1c * 3 + np.digitize(s2, [lo2, hi2])
                    r = cell_rule(h, cells); best_t = (max(best_t[0], r[0]), min(best_t[1], r[1]))
                    mit = max(mit, mi(h, cells))
    print(f'{name}')
    print(f'   I(H;cont)={mi(h, post, True):.4f} bits  max I(H;bool cells)={mib:.4f}  max I(H;ternary cells)={mit:.4f}')
    for label, (r80, l2) in (('cont ', cont), ('bool ', best_b), ('bool*', best_bs), ('tern*', best_t)):
        print(f'   {label}: R@P80={r80:6.3f}   min L2/450={l2:6.1f}')

def gauss2(n, mu, rho):
    z = rng.standard_normal((n, 2)); z[:, 1] = rho * z[:, 0] + np.sqrt(1 - rho ** 2) * z[:, 1]
    return z + np.asarray(mu)

from scipy.stats import multivariate_normal as mvn
# S1: two conditionally independent cues, each must be present (AND); negatives may have one cue (30% each)
h = np.r_[np.ones(N), np.zeros(N)].astype(int)
d = 2.0
cue1 = np.r_[np.ones(N), rng.random(N) < .15].astype(int); cue2 = np.r_[np.ones(N), rng.random(N) < .15].astype(int)
s1 = rng.standard_normal(2 * N) + d * cue1; s2 = rng.standard_normal(2 * N) + d * cue2
f = lambda s, c: np.exp(-(s - d * c) ** 2 / 2)
l1 = f(s1, 1) * f(s2, 1)
l0 = sum(p * f(s1, a) * f(s2, b) for a, b, p in ((0, 0, .7225), (1, 0, .1275), (0, 1, .1275), (1, 1, .0225)))
evaluate('S1 AND-of-cues (d=2, negatives carry each cue w.p. .15)', h, s1, s2, PI * l1 / (PI * l1 + (1 - PI) * l0))
# S2: OR-of-mechanisms: a positive shows exactly one of two damage types; negatives none
which = rng.random(N) < .5
cue1 = np.r_[which, np.zeros(N)].astype(int); cue2 = np.r_[~which, np.zeros(N)].astype(int)
s1 = rng.standard_normal(2 * N) + d * cue1; s2 = rng.standard_normal(2 * N) + d * cue2
l1 = .5 * f(s1, 1) * f(s2, 0) + .5 * f(s1, 0) * f(s2, 1); l0 = f(s1, 0) * f(s2, 0)
evaluate('S2 OR-of-mechanisms (d=2)', h, s1, s2, PI * l1 / (PI * l1 + (1 - PI) * l0))
# S3: two near-synonymous probes of ONE cue, negative-class correlation .683 (measured), positives .3
mu = 1.6
X1 = gauss2(N, (mu, mu), .3); X0 = gauss2(N, (0, 0), .683)
S = np.r_[X1, X0]
p1 = mvn([mu, mu], [[1, .3], [.3, 1]]).pdf(S); p0 = mvn([0, 0], [[1, .683], [.683, 1]]).pdf(S)
evaluate('S3 two correlated probes of one cue (mu=1.6, rho_neg=.683, rho_pos=.3)', h, S[:, 0], S[:, 1], PI * p1 / (PI * p1 + (1 - PI) * p0))
