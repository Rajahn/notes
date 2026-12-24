"""Which yardstick picks the truly better version? Adds paired win counts, and a second kind of change: one that only helps easy cases
and hurts the top of the ranking. (synthetic)"""
import sys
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
def auc(a, b):
    r = np.argsort(np.argsort(np.r_[a, b])) + 1
    return (r[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b))
BIG = draw(60000); M, Z, I, E = BIG; E2n = rng.standard_normal(60000); U = rng.random(60000)
def reading(z, e, d, d2, k, own, u, trap):
    """improved reading; trap=1: sharper on ordinary false cases, but 6% of false cases now look perfect"""
    e2 = e.copy(); e2[:, k] = .8 * e[:, k] + .6 * own
    L = llr(z, e2, d2)
    if trap: L[(z[:, k] == 0) & (u < trap), k] += 6.
    return L
res = {}
for trap in (0., .06):
    g = []
    for _ in range(worlds):
        while True:
            d = rng.uniform(1.8, 3.0, K); k = rng.integers(K); d2 = d.copy(); d2[k] += rng.uniform(.2, .7) if not trap else rng.uniform(.5, 1.0)
            a = llr(Z, E, d); b = reading(Z, E, d, d2, k, E2n, U, trap)
            r1, c1 = opt(a.min(1), M, I); r2, c2 = opt(b.min(1), M, I)
            if (not trap and .05 <= r2 - r1 <= .10) or (trap and r2 - r1 <= -.03): break
        g.append(r2 - r1); sign = 1 if r2 > r1 else -1
        z0 = Z[:, k] == 0; t1, t2 = np.quantile(a[z0, k], .95), np.quantile(b[z0, k], .95)
        for _ in range(reps):
            for n in (308, 1000, 3000):
                m, z, isn, e = draw(n); A = llr(z, e, d).copy(); B = reading(z, e, d, d2, k, rng.standard_normal(n), rng.random(n), trap)
                sa, sb = A.min(1), B.min(1)
                def note(name, x, y): res.setdefault((trap, n, name), []).append(1. if (y - x) * sign > 1e-12 else .5 if abs(y - x) <= 1e-12 else 0.)
                note("1 recall with zero false N on this set", (sa[m] > sa[isn].max()).mean(), (sb[m] > sb[isn].max()).mean())
                pay = lambda s, c: m[s >= c].sum() - 20 * isn[s >= c].sum() - 2 * (~m & ~isn)[s >= c].sum()
                note("2 payoff at frozen lines", pay(sa, c1), pay(sb, c2))
                note("3 correct decisions at frozen lines", ((sa >= c1) == m).sum(), ((sb >= c2) == m).sum())
                for q in (.03, .10): note(f"4 recall with {q:.0%} of non-M let through", (sa[m] > np.quantile(sa[~m], 1 - q)).mean(), (sb[m] > np.quantile(sb[~m], 1 - q)).mean())
                note("5 whole ordering, M above non-M", auc(sa[m], sa[~m]), auc(sb[m], sb[~m]))
                ans = rng.choice(np.where(~m)[0], 40, replace=False); a0 = ans[z[ans, k] == 0]
                if len(a0): note("6 changed fact alone, 40 direct answers", auc(A[m, k], A[a0, k]), auc(B[m, k], B[a0, k]))
    print(f"trap {trap}: mean change of recall at the best line {np.mean(g):+.3f}")
    names = sorted({k[2] for k in res if k[0] == trap})
    for nm in names: print(f"   {nm:44s}", "  ".join(f"n={n}: {np.mean(res[trap, n, nm]):.2f}" for n in (308, 1000, 3000)))
