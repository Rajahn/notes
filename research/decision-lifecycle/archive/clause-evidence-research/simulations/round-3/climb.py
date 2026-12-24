"""Step-by-step proof with several kinds of sources. Every kind is systematically wrong on a share c of (ticket, fact) pairs: rereading does
not help there. Evidence of one kind saturates near 1/c; different kinds multiply. Verdict M when the weakest fact passes the line. (synthetic)"""
import sys
import numpy as np
seed, T = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed); K = 3; A = .9
W = np.array([.35, .45, .20])
def world(T, S, c, hard):
    m = rng.random(T) < .29
    nf = rng.choice([1, 2, 3], T, p=[.6, .3, .1]); key = rng.random((T, K)) ** (1 / W[None]); rank = np.argsort(np.argsort(-key, 1), 1)
    z = np.ones((T, K), bool); z[(rank < nf[:, None]) & ~m[:, None]] = False
    isn = (rng.random(T) < np.where(~z[:, 1], .8, .3)) & ~m
    wrong = rng.random((T, K, S)) < c
    wrong |= (rng.random((T, K)) < hard)[..., None]          # a few pairs fool every kind of source
    return m, z, isn, wrong
def logev(y, n, c):                                           # log likelihood ratio of y yes among n reads of one kind
    p1 = (1 - c) * A ** y * (1 - A) ** (n - y) + c * (1 - A) ** y * A ** (n - y)
    p0 = (1 - c) * (1 - A) ** y * A ** (n - y) + c * A ** y * (1 - A) ** (n - y)
    return np.log(p1 / p0)
def run(S, c, hard, adaptive, budget, per_kind):
    m, z, isn, wrong = world(T, S, c, hard); y = np.zeros((T, K, S)); n = np.zeros((T, K, S)); cc = c + hard; ix = np.arange(T)
    def read(k, s, on):
        p = np.where(z[ix, k] ^ wrong[ix, k, s], A, 1 - A); y[ix, k, s] += (rng.random(T) < p) & on; n[ix, k, s] += on
    if not adaptive:
        i = 0
        while i < budget:
            read(np.full(T, i % K), np.full(T, (i // K) % S), np.ones(T, bool)); i += 1
        return logev(y, n, cc).sum(2).min(1), m, isn, np.full(T, budget)
    for k in range(K): read(np.full(T, k), np.zeros(T, int), np.ones(T, bool))
    for _ in range(budget - K):
        L = logev(y, n, cc).sum(2); full = (n >= per_kind).all(2); L2 = np.where(full, 99., L); k = L2.argmin(1)
        on = (L2.min(1) < 99.) & (L.min(1) > np.log(1 / 60)) & (L.min(1) < np.log(400))
        s = np.where(n[ix, k] >= per_kind, 99., n[ix, k]).argmin(1)   # the kind asked least so far
        read(k, s, on)
    return logev(y, n, cc).sum(2).min(1), m, isn, n.sum((1, 2))
def best(s, m, isn):
    u, inv = np.unique(np.round(-s, 9), return_inverse=True); g = np.where(m, 1., np.where(isn, -20., -2.))
    c = np.cumsum(np.bincount(inv, g)); i = int(np.argmax(c)); h = inv <= i
    return (h[m].mean(), isn[h].mean(), c[i] / len(s) * 1000) if c[i] > 0 else (0., 0., 0.)
for c, hard in ((.05, .005), (.10, .01)):
    print(f"each kind always wrong on {c:.0%} of the pairs, all kinds together on {hard:.1%}")
    for S, budget, ad, pk in ((1, 9, False, 9), (1, 45, False, 99), (1, 45, True, 15), (2, 18, True, 4), (3, 18, False, 9), (3, 18, True, 3), (5, 24, True, 3)):
        s, m, isn, cost = run(S, c, hard, ad, budget, pk); r = best(s, m, isn)
        print(f"   kinds {S}, {'weakest fact first' if ad else 'all facts alike   '}, reads per ticket {cost.mean():4.1f} (max {budget}): recall at best line {r[0]:.3f}, N among hits {r[1]:.4f}, payoff per 1000 {r[2]:6.1f}")
