"""Does arguable labelling change which yardstick is steady? Two versions, second truly better by 5-10 recall points;
a share of verdict labels is arguable: the recorded label is then random between M and not M. Hard cases are arguable more often. (synthetic)"""
import sys
import numpy as np
seed, worlds, reps = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); rng = np.random.default_rng(seed)
K = 3; W = np.array([.35, .45, .20])
def draw(n):
    m = rng.random(n) < .29; nf = rng.choice([1, 2, 3], n, p=[.6, .3, .1])
    key = rng.random((n, K)) ** (1 / W[None]); rank = np.argsort(np.argsort(-key, 1), 1)
    z = np.ones((n, K), int); z[(rank < nf[:, None]) & ~m[:, None]] = 0
    isn = (rng.random(n) < np.where(z[:, 1] == 0, .8, .3)) & ~m
    return m, z, isn, np.sqrt(.9) * rng.standard_normal((n, K)) + np.sqrt(.1) * rng.standard_normal((n, 1))
llr = lambda z, e, d: d * (z * d + e) - d ** 2 / 2
def opt(s, m, isn):
    o = np.argsort(-s); c = np.cumsum(np.where(m[o], 1., np.where(isn[o], -20., -2.))); i = int(np.argmax(c)); return m[o][:i + 1].sum() / m.sum()
def area(x, m, q):
    y = np.sort(x[~m])[::-1][:max(1, int(round(q * (~m).sum())))]; return (x[m][:, None] > y[None]).mean()
M, Z, I, E = draw(40000); E2 = rng.standard_normal(40000); R = {}
for _ in range(worlds):
    while True:
        d = rng.uniform(1.8, 3.0, K); k = rng.integers(K); d2 = d.copy(); d2[k] += rng.uniform(.2, .7)
        eb = E.copy(); eb[:, k] = .8 * E[:, k] + .6 * E2
        g = opt(llr(Z, eb, d2).min(1), M, I) - opt(llr(Z, E, d).min(1), M, I)
        if .05 <= g <= .10: break
    for _ in range(reps):
        n = 1000; m, z, isn, e = draw(n); e2 = e.copy(); e2[:, k] = .8 * e[:, k] + .6 * rng.standard_normal(n)
        a, b = llr(z, e, d).min(1), llr(z, e2, d2).min(1)
        hard = np.argsort(np.argsort(np.abs(a - np.median(a[m])))) / n          # near the middle of the true M cases
        for share in (0., .05, .10):
            flip = rng.random(n) < share * 2 * (1 - hard); coin = rng.random(n) < .5
            mm = np.where(flip, coin, m); nn = np.where(flip & ~coin, rng.random(n) < .6, isn & ~(flip & coin)) & ~mm
            def note(nm, x, y): R.setdefault((nm, share), []).append(1. if y > x + 1e-12 else .5 if abs(y - x) <= 1e-12 else 0.)
            f = lambda x: (x[mm] > x[nn].max()).mean(); note("recall at zero false N", f(a), f(b))
            for q in (.05, .10): note(f"area up to {q:.0%} let through", area(a, mm, q), area(b, mm, q))
            note("whole ordering", area(a, mm, 1.), area(b, mm, 1.))
for nm in dict.fromkeys(k[0] for k in R): print(f"  {nm:32s}", "  ".join(f"arguable {s:.0%}: {np.mean(R[nm, s]):.2f}" for s in (0., .05, .10)))
