"""Can the choice of yardstick be checked on old frozen data, without new labels or model calls? (synthetic)
V versions of the program, 774 old held-out tickets, lines set on 700 other tickets. Random halves A/B, many times:
 agree  = share of version pairs that A and B order the same way (ties count half)
 payB   = payoff per 1000 on half B of the version that the yardstick picked on half A (line from the 700 tickets)
 true   = recall at the best line, on a big sample, of the version picked with all 774 tickets"""
import sys
from math import sqrt
import numpy as np
seed, runs, V, GOOD, TRAP = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
K = 3; W = np.array([.35, .45, .20]); NB, ND, NH = 14000, 700, 774; N = NB + ND + NH; SPL = 30
big, dev, hold = slice(0, NB), slice(NB, NB + ND), slice(NB + ND, N)
rng = np.random.default_rng(seed)
def world():
    m = rng.random(N) < .29; nf = rng.choice([1, 2, 3], N, p=[.6, .3, .1]); key = rng.random((N, K)) ** (1 / W[None]); rank = np.argsort(np.argsort(-key, 1), 1)
    z = np.ones((N, K), int); z[(rank < nf[:, None]) & ~m[:, None]] = 0; isn = (rng.random(N) < np.where(z[:, 1] == 0, .8, .3)) & ~m
    return m, z, isn, np.sqrt(.9) * rng.standard_normal((N, K)) + np.sqrt(.1) * rng.standard_normal((N, 1))
def col(z, e, d, trap): return d * (z * d + e) - d * d / 2 + 6. * (trap & (z == 0))
def line(s, m, isn):
    o = np.argsort(-s); c = np.cumsum(np.where(m[o], 1., np.where(isn[o], -20., -2.))); i = int(np.argmax(c)); return s[o][i] if c[i] > 0 else np.inf
def best_recall(s, m, isn):
    o = np.argsort(-s); c = np.cumsum(np.where(m[o], 1., np.where(isn[o], -20., -2.))); i = int(np.argmax(c)); return m[o][:i + 1].sum() / m.sum() if c[i] > 0 else 0.
def area(x, mm, q):
    y = np.sort(x[~mm])[::-1][:max(1, int(round(q * (~mm).sum())))]; return (x[mm][:, None] > y[None]).mean()
def zeroN(x, mm, ii): t = x[ii].max() if ii.any() else -np.inf; return (x[mm] > t).mean()
YS = ["recall at zero false N", "area up to 5%", "area up to 10%", "whole ordering", "payoff at the 700-ticket line"]
A1 = {y: [] for y in YS}; P1 = {y: [] for y in YS}; T1 = {y: [] for y in YS}; base = []; top = []
for r in range(runs):
    m, z, isn, e = world(); d0 = rng.uniform(1.9, 2.5, K); S = []
    for v in range(V):
        d = d0.copy(); L = np.stack([col(z[:, k], e[:, k], d[k], np.zeros(N, bool)) for k in range(K)], 1)
        for _ in range(0 if v == 0 else rng.integers(1, 4)):
            k = rng.integers(K); u = rng.random(); rest = (1 - GOOD - TRAP) / 2
            dd = rng.uniform(.15, .5) if u < GOOD else 0. if u < GOOD + rest else -rng.uniform(.1, .4) if u < 1 - TRAP else rng.uniform(.3, .8)
            tr = rng.random(N) < rng.uniform(.03, .09) if u >= 1 - TRAP else np.zeros(N, bool)
            d[k] = min(max(d[k] + dd, .5), 3.2); L[:, k] = col(z[:, k], .8 * e[:, k] + .6 * rng.standard_normal(N), d[k], tr)
        S.append(L.min(1))
    S = np.array(S); ln = np.array([line(s[dev], m[dev], isn[dev]) for s in S]); tr = np.array([best_recall(s[big], m[big], isn[big]) for s in S])
    H = S[:, hold]; mh, ih = m[hold], isn[hold]; g = np.where(mh, 1., np.where(ih, -20., -2.)); hit = H >= ln[:, None]
    def score(ix):
        mm, ii = mh[ix], ih[ix]; X = H[:, ix]
        return {YS[0]: np.array([zeroN(x, mm, ii) for x in X]), YS[1]: np.array([area(x, mm, .05) for x in X]), YS[2]: np.array([area(x, mm, .10) for x in X]),
                YS[3]: np.array([area(x, mm, 1.) for x in X]), YS[4]: (hit[:, ix] * g[ix]).mean(1) * 1000}
    iu = np.triu_indices(V, 1); ag = {y: 0. for y in YS}; pb = {y: 0. for y in YS}
    for _ in range(SPL):
        p = rng.permutation(NH); a, b = score(p[:NH // 2]), score(p[NH // 2:]); pay = b[YS[4]]
        for y in YS:
            da, db = np.sign(a[y][iu[0]] - a[y][iu[1]]), np.sign(b[y][iu[0]] - b[y][iu[1]]); ag[y] += np.where(da * db == 0, .5, da == db).mean() / SPL
            best = np.flatnonzero(a[y] == a[y].max()); pb[y] += pay[best].mean() / SPL
    full = score(np.arange(NH))
    for y in YS:
        A1[y].append(ag[y]); P1[y].append(pb[y]); best = np.flatnonzero(full[y] == full[y].max()); T1[y].append(tr[best].mean())
    base.append(tr[0]); top.append(tr.max())
print(f"versions {V}, helpful {GOOD}, misleading {TRAP}, worlds {runs} | first version recall {np.mean(base):.3f}, best of the versions {np.mean(top):.3f}")
z0 = np.array(A1[YS[0]]); q0 = np.array(P1[YS[0]])
for y in YS:
    a, p, t = np.array(A1[y]), np.array(P1[y]), np.array(T1[y])
    print(f"  {y:30s} agree {a.mean():.3f} (sd over worlds {a.std():.3f}; above zero-N in {(a > z0).mean():.2f})   payB {p.mean():6.1f} (above zero-N in {(p > q0).mean():.2f})   true recall of the pick {t.mean():.3f}")
