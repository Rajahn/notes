"""Same stream of 30 proposals, same labelled tickets, different acceptance yardsticks: where does the loop end up? (synthetic)
Line of every version: best payoff on 700 development tickets. Yardsticks look at 308 other tickets, reused in every round."""
import sys
from math import comb, sqrt
import numpy as np
seed, runs, STEPS = int(sys.argv[1]), int(sys.argv[2]), 30
K = 3; W = np.array([.35, .45, .20]); NB, ND, NH = 24000, 700, 308; N = NB + ND + NH
big, dev, hold = slice(0, NB), slice(NB, NB + ND), slice(NB + ND, N)
def world(rng):
    m = rng.random(N) < .29
    nf = rng.choice([1, 2, 3], N, p=[.6, .3, .1])
    key = rng.random((N, K)) ** (1 / W[None]); rank = np.argsort(np.argsort(-key, 1), 1)
    z = np.ones((N, K), int); z[(rank < nf[:, None]) & ~m[:, None]] = 0
    isn = (rng.random(N) < np.where(z[:, 1] == 0, .8, .3)) & ~m
    return m, z, isn, np.sqrt(.9) * rng.standard_normal((N, K)) + np.sqrt(.1) * rng.standard_normal((N, 1))
def col(z, e, d, trap): return d * (z * d + e) - d * d / 2 + 6. * (trap & (z == 0))
def best_line(s, m, isn):
    o = np.argsort(-s); c = np.cumsum(np.where(m[o], 1., np.where(isn[o], -20., -2.))); i = int(np.argmax(c))
    return s[o][i] if c[i] > 0 else np.inf
def value(s, c, m, isn): h = s >= c; return m[h].sum() - 20. * isn[h].sum() - 2. * (h & ~m & ~isn).sum()
def potential(s, m, isn):
    o = np.argsort(-s); c = np.cumsum(np.where(m[o], 1., np.where(isn[o], -20., -2.))); i = int(np.argmax(c))
    return c[i] / len(s) * 1000, m[o][:i + 1].sum() / m.sum()
def signp(w, l): return sum(comb(w + l, i) for i in range(w, w + l + 1)) / 2 ** (w + l) if w + l else 1.
def delong(pa, na, pb, nb):
    f = lambda p, q: (p[:, None] > q[None]).mean(1); g = lambda p, q: (p[:, None] > q[None]).mean(0)
    d1, d0 = f(pb, nb) - f(pa, na), g(pb, nb) - g(pa, na)
    se = sqrt(d1.var(ddof=1) / len(d1) + d0.var(ddof=1) / len(d0)) if len(d0) > 1 else 9.
    return d1.mean() / max(se, 1e-9)
NAMES = ["recall at zero false N, 308", "recall at zero false N, all 1008", "recall with 3% let through, all 1008", "whole ordering, all 1008",
         "changed fact 80 answers, z>0 + guard", "changed fact 80 answers, z>0.7 + guard", "changed fact 240 answers, z>0.7 + guard", "both: fact z>0.7 + guard, ordering not worse"]
out = {n: [] for n in NAMES}; start = []
for r in range(runs):
    for name in NAMES:
        rng = np.random.default_rng([seed, r])
        m, z, isn, e = world(rng); d = rng.uniform(1.9, 2.5, K); trap = np.zeros((N, K), bool)
        L = np.stack([col(z[:, k], e[:, k], d[k], trap[:, k]) for k in range(K)], 1)
        s = L.min(1); c = best_line(s[dev], m[dev], isn[dev]); v = value(s[big], c, m[big], isn[big])
        p = potential(s[big], m[big], isn[big])
        if name == NAMES[0]: start.append((p[1], p[0]))
        nm = np.where(~m[dev])[0] + NB; ans = rng.choice(nm, 80, replace=False); ans3 = np.r_[ans, rng.choice(np.setdiff1d(nm, ans), 160, replace=False)]; Mk = np.where(m[NB:])[0] + NB
        acc = harm = 0
        for _ in range(STEPS):
            k = rng.integers(K); u = rng.random(); own = rng.standard_normal(N); t = rng.random(N)
            dd = rng.uniform(.15, .5) if u < .3 else 0. if u < .6 else -rng.uniform(.1, .4) if u < .8 else rng.uniform(.2, .5)
            share = rng.uniform(.03, .08) if u >= .8 else 0.
            d2 = max(d[k] + dd, .5); e2 = .8 * e[:, k] + .6 * own; t2 = t < share if share else trap[:, k] & (t < .5)
            new = col(z[:, k], e2, d2, t2); L2 = L.copy(); L2[:, k] = new
            s2 = L2.min(1); c2 = best_line(s2[dev], m[dev], isn[dev]); v2 = value(s2[big], c2, m[big], isn[big])
            ok = None; h = hold; a0 = ans[z[ans, k] == 0]
            H = slice(NB, N)
            def auc(x):
                r = np.argsort(np.argsort(x[H])) + 1; mm = m[H]; n1 = mm.sum(); return (r[mm].sum() - n1 * (n1 + 1) / 2) / (n1 * (~mm).sum())
            if name in NAMES[:2]:
                q = hold if name == NAMES[0] else H
                f = lambda x: (x[q][m[q]] > x[q][isn[q]].max()).mean(); ok = f(s2) > f(s)
            elif name == NAMES[2]:
                f = lambda x: (x[H][m[H]] > np.quantile(x[H][~m[H]], .97)).mean(); ok = f(s2) > f(s)
            elif name == NAMES[3]: ok = auc(s2) > auc(s)
            else:
                a0 = (ans3 if name == NAMES[6] else ans); a0 = a0[z[a0, k] == 0]
                ok = delong(L[Mk, k], L[a0, k], new[Mk], new[a0]) > (0. if name == NAMES[4] else .7)
                if ok: ok = (new[a0] > np.median(new[Mk])).sum() <= (L[a0, k] > np.median(L[Mk, k])).sum()
                if ok and name == NAMES[7]: ok = auc(s2) >= auc(s)
            p2 = potential(s2[big], m[big], isn[big]) if ok is not False else None
            if ok:
                acc += 1; harm += p2[0] < p[0] - .5; p = p2; L, s, c, v, d[k], trap[:, k] = L2, s2, c2, v2, d2, t2; e[:, k] = e2
        hb = s[big] >= c
        out[name].append((p[1], p[0], acc, harm, v / NB * 1000, v < 0))
st = np.array(start); print(f"start: recall {st[:,0].mean():.3f}, payoff per 1000 {st[:,1].mean():.1f}   runs {runs}")
for n, v in out.items():
    v = np.array(v, float); se = v.std(0, ddof=1) / sqrt(len(v))
    print(f"  {n:42s} recall {v[:,0].mean():.3f}+-{se[0]:.3f}  payoff {v[:,1].mean():7.1f}+-{se[1]:.1f}  accepted {v[:,2].mean():4.1f} of which harmful {v[:,3].mean():4.2f}  payoff at the line set on 700 tickets {v[:,4].mean():6.1f}, losing {v[:,5].mean():.2f}")
