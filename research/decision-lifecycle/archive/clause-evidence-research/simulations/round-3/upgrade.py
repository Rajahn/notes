"""Which fact deserves a better observer? Three ways to choose, against the true gain. (synthetic)"""
import sys
import numpy as np

seed, runs = int(sys.argv[1]), int(sys.argv[2])
rng = np.random.default_rng(seed)
K = 4


def world():
    d = rng.uniform(1.8, 3.4, K); w = rng.dirichlet(np.full(K, 1.2)) * .94 + .015
    return d, w


def draw(n, d, w):
    m = rng.random(n) < .29
    z = np.ones((n, K), int)
    nf = rng.choice([1, 2, 3], n, p=[.65, .25, .10])
    key = rng.random((n, K)) ** (1 / w[None])          # weighted sampling without replacement
    rank = np.argsort(np.argsort(-key, 1), 1)
    z[(rank < nf[:, None]) & ~m[:, None]] = 0
    e = rng.standard_normal((n, K)); c = rng.standard_normal((n, 1))
    noise = np.sqrt(.9) * e + np.sqrt(.1) * c
    isn = (rng.random(n) < .55) & ~m
    return m, z, noise, isn


def llr(z, noise, d):
    x = z * d + noise
    return d * x - d ** 2 / 2


def best(score, m, isn, base):
    o = np.argsort(-score, kind="stable"); g = np.where(m[o], 1., np.where(isn[o], -20., -2.))
    g[~np.isfinite(score[o])] = -1e9
    c = np.cumsum(g); i = int(np.argmax(c))
    return max(0, c[i]) / base * 1000


out = {}
for _ in range(runs):
    d, w = world()
    M, Z, E, I = draw(60000, d, w)
    base = best(llr(Z, E, d).min(1), M, I, len(M))
    gain = np.array([best(llr(Z, E, d + np.eye(K)[k] * 1.0).min(1), M, I, len(M)) - base for k in range(K)])
    m, z, e, i = draw(1000, d, w); L = llr(z, e, d)
    top = gain.max()
    if top < 3: continue
    out.setdefault(("pick at random", 0), []).append((gain.mean() / top, 1 / K))
    loo = np.stack([np.delete(L, k, 1).min(1) for k in range(K)], 1)
    s = L.min(1); non = np.where(~m)[0]
    # blame count: among missed M tickets, the fact with the lowest reading
    cut = np.sort(s[non])[::-1][2]
    miss = m & (s <= cut); c = np.bincount(np.argmin(L[miss], 1), minlength=K); k = int(np.argmax(c))
    out.setdefault(("blame the lowest fact on missed M", 0), []).append((gain[k] / top, k == gain.argmax()))
    for na in (40, 80, 160):
        ans = rng.choice(non, na, replace=False)
        err = [(L[m, k] < 0).mean() + ((L[ans, k] > 0) & (z[ans, k] == 0)).sum() / max(1, (z[ans, k] == 0).sum()) for k in range(K)]
        k = int(np.argmax(err)); out.setdefault(("highest error rate", na), []).append((gain[k] / top, k == gain.argmax()))
        near = non[np.argsort(-loo[non].max(1))][:na]
        v = []
        for k in range(K):
            sc = np.r_[loo[m, k], np.where(z[near, k] == 0, -np.inf, loo[near, k])]
            v.append(best(sc, np.r_[np.ones(m.sum(), bool), np.zeros(na, bool)], np.r_[np.zeros(m.sum(), bool), i[near]], 1000))
        k = int(np.argmax(v)); out.setdefault(("replace by the true answer", na), []).append((gain[k] / top, k == gain.argmax()))
for k in out:
    a = np.array(out[k], float); print(f"{k[0]:36s} fact answers {k[1]:4d}  share of best gain {a[:,0].mean():.2f}  best picked {a[:,1].mean():.2f}  (runs {len(a)})")
