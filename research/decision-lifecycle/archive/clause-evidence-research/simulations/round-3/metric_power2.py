"""Which yardstick notices that a change is really better? Same tickets, old reading versus improved reading of one fact. (synthetic)"""
import sys
import numpy as np

seed, runs, n = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(seed)
K = 3
W = np.array([.35, .45, .20])


def draw(n):
    m = rng.random(n) < .29
    nf = rng.choice([1, 2, 3], n, p=[.6, .3, .1])
    key = rng.random((n, K)) ** (1 / W[None]); rank = np.argsort(np.argsort(-key, 1), 1)
    z = np.ones((n, K), int); z[(rank < nf[:, None]) & ~m[:, None]] = 0
    isn = (rng.random(n) < np.where(z[:, 1] == 0, .8, .3)) & ~m
    return m, z, isn, np.sqrt(.9) * rng.standard_normal((n, K)) + np.sqrt(.1) * rng.standard_normal((n, 1))


def llr(z, e, d): return d * (z * d + e) - d ** 2 / 2


def opt(s, m, isn):
    o = np.argsort(-s); c = np.cumsum(np.where(m[o], 1., np.where(isn[o], -20., -2.))); i = int(np.argmax(c))
    return m[o][:i + 1].sum() / m.sum(), s[o][i]


def auc(a, b):
    r = np.argsort(np.argsort(np.r_[a, b])) + 1
    return (r[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b))


win = {}; tie = {}
def note(k, a, b): win.setdefault(k, []).append(1. if b > a + 1e-12 else .5 if abs(b - a) <= 1e-12 else 0.)

M, Z, I, E = draw(40000)
gains = []
for _ in range(runs):
    while True:
        d = rng.uniform(1.8, 3.0, K); k = rng.integers(K); step = rng.uniform(.2, .7)
        d2 = d.copy(); d2[k] += step
        r1, c1 = opt(llr(Z, E, d).min(1), M, I); r2, c2 = opt(llr(Z, E, d2).min(1), M, I)
        if .05 <= r2 - r1 <= .10: break
    gains.append(r2 - r1)
    for _ in range(8):
        m, z, isn, e = draw(n)
        # the improved reading looks at the same ticket: mostly shared noise
        e2 = e.copy(); e2[:, k] = .8 * e[:, k] + .6 * rng.standard_normal(n) * 1.0
        a, b = llr(z, e, d).min(1), llr(z, e2, d2).min(1)
        note("recall with zero false N on this set", (a[m] > a[isn].max()).mean(), (b[m] > b[isn].max()).mean())
        pay = lambda s, c: m[s >= c].sum() - 20 * isn[s >= c].sum() - 2 * (~m & ~isn)[s >= c].sum()
        note("payoff at a frozen cut", pay(a, c1), pay(b, c2))
        non = np.where(~m)[0]
        for na in (40, 80):
            ans = rng.choice(non, min(na, len(non)), replace=False); ans0 = ans[z[ans, k] == 0]
            if len(ans0) == 0: continue
            la, lb = llr(z, e, d)[:, k], llr(z, e2, d2)[:, k]
            note(f"this fact alone, {na} direct answers", auc(la[m], la[ans0]), auc(lb[m], lb[ans0]))
        z0 = z[:, k] == 0
        note("this fact alone, all facts known", auc(la[m], la[z0]), auc(lb[m], lb[z0]))
        note("order of whole verdict (M above non-M)", auc(a[m], a[~m]), auc(b[m], b[~m]))
        for q in (.05, .10):
            ta, tb = np.quantile(a[~m], 1 - q), np.quantile(b[~m], 1 - q)
            note(f"recall with {q:.0%} of non-M let through", (a[m] > ta).mean(), (b[m] > tb).mean())
print(f"n={n} true gain {np.mean(gains):.3f} recall")
for k, v in win.items(): print(f"  {k:42s} picks the better one {np.mean(v):.3f}  ({len(v)})")
