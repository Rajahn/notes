"""How often can ONE real improvement be proven? Whole verdict versus the single fact that was changed. (synthetic)
Both comparisons are paired: old and new version see the same tickets. Exact one-sided sign test on tickets where they differ."""
import sys
from math import comb
import numpy as np
seed, worlds, reps = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(seed)
K = 3; W = np.array([.35, .45, .20])

def draw(n):
    m = rng.random(n) < .29
    nf = rng.choice([1, 2, 3], n, p=[.6, .3, .1])
    key = rng.random((n, K)) ** (1 / W[None]); rank = np.argsort(np.argsort(-key, 1), 1)
    z = np.ones((n, K), int); z[(rank < nf[:, None]) & ~m[:, None]] = 0
    isn = (rng.random(n) < np.where(z[:, 1] == 0, .8, .3)) & ~m
    return m, z, isn, np.sqrt(.9) * rng.standard_normal((n, K)) + np.sqrt(.1) * rng.standard_normal((n, 1))

llr = lambda z, e, d: d * (z * d + e) - d ** 2 / 2
def opt(s, m, isn):
    o = np.argsort(-s); c = np.cumsum(np.where(m[o], 1., np.where(isn[o], -20., -2.))); i = int(np.argmax(c))
    return m[o][:i + 1].sum() / m.sum(), s[o][i]
P = {}
def signp(w, l):
    M = w + l
    if M == 0: return 1.
    if (w, M) not in P: P[w, M] = sum(comb(M, i) for i in range(w, M + 1)) / 2 ** M
    return P[w, M]

BIG = draw(60000); M, Z, I, E = BIG
E2n = rng.standard_normal(60000)
out = {}; gains = []; dis = []
for _ in range(worlds):
    while True:
        d = rng.uniform(1.8, 3.0, K); k = rng.integers(K); d2 = d.copy(); d2[k] += rng.uniform(.2, .7)
        a = llr(Z, E, d); Eb = E.copy(); Eb[:, k] = .8 * E[:, k] + .6 * E2n; b = llr(Z, Eb, d2)
        r1, c1 = opt(a.min(1), M, I); r2, c2 = opt(b.min(1), M, I)
        if .05 <= r2 - r1 <= .10: break
    # single-fact line: both versions let the same 5% of false cases through (line fixed beforehand on separate data)
    z0 = Z[:, k] == 0; t1, t2 = np.quantile(a[z0, k], .95), np.quantile(b[z0, k], .95)
    gains.append(r2 - r1); dis.append(((a.min(1) >= c1) != (b.min(1) >= c2)).mean())
    for _ in range(reps):
        for n in (308, 1000):
            m, z, isn, e = draw(n); e2 = e.copy(); e2[:, k] = .8 * e[:, k] + .6 * rng.standard_normal(n)
            A, B = llr(z, e, d), llr(z, e2, d2)
            ha, hb = A.min(1) >= c1, B.min(1) >= c2
            good = lambda h: np.where(m, h, ~h)            # verdict handled correctly
            ga, gb = good(ha), good(hb)
            out.setdefault((n, "whole verdict, frozen lines"), []).append(signp(int((gb & ~ga).sum()), int((ga & ~gb).sum())))
            ya, yb = A[:, k] >= t1, B[:, k] >= t2
            for na in (0, 40, 80):
                non = np.where(~m)[0]; ans = rng.choice(non, na, replace=False)
                idx = np.r_[np.where(m)[0], ans]; tr = z[idx, k] == 1
                ca, cb = ya[idx] == tr, yb[idx] == tr
                out.setdefault((n, f"changed fact only, M tickets + {na} direct answers"), []).append(signp(int((cb & ~ca).sum()), int((ca & ~cb).sum())))
print(f"worlds {worlds}, true gain {np.mean(gains):.3f} recall, decisions differ on {np.mean(dis):.3f} of tickets")
for (n, k), v in out.items():
    v = np.array(v); print(f"  n={n:5d} {k:52s} proven at 5%: {(v <= .05).mean():.2f}   at 1.25% (first step of a corrected series): {(v <= .0125).mean():.2f}   at 0.1%: {(v <= .001).mean():.2f}")
