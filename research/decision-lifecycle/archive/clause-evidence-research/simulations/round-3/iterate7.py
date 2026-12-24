"""Same stream of 30 proposals, same labelled tickets, different acceptance yardsticks: where does the loop end up? (synthetic)
Line of every version: best payoff on 700 development tickets. Yardsticks look at 308 other tickets, reused in every round."""
import sys
from math import comb, sqrt
import numpy as np
seed, runs, STEPS = int(sys.argv[1]), int(sys.argv[2]), 30
GOOD, TRAP, BIGTRAP, PEEK = [float(x) for x in sys.argv[3:7]]  # share of helpful proposals, of misleading ones, and how many false cases those make look perfect
K = 3; W = np.array([.35, .45, .20]); NB, ND, NH = 14000, 700, 308; N = NB + ND + NH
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
NAMES = ["today: zero N on 308 at the 700-ticket line, more hits", "area up to 10% let through, all 1008 (700 of them seen)", "area up to 10%, only the 308 unseen", "area up to 5%, only the 308 unseen", "whole ordering, only the 308 unseen"]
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
            rest = (1 - GOOD - TRAP) / 2; dd = rng.uniform(.15, .5) if u < GOOD else 0. if u < GOOD + rest else -rng.uniform(.1, .4) if u < 1 - TRAP else rng.uniform(.3, .8)
            share = rng.uniform(.4, 1.) * BIGTRAP if u >= 1 - TRAP else 0.
            d2 = min(max(d[k] + dd, .5), 3.2); e2 = .8 * e[:, k] + .6 * own; t2 = t < share if share else trap[:, k] & (t < .5)
            new = col(z[:, k], e2, d2, t2); 
            if rng.random() < PEEK:
                new = col(z[:, k], e2, max(d[k] - rng.uniform(0., .3), .5), trap[:, k])
                wrong = (new > 0) != (z[:, k] == 1); fix = wrong & (rng.random(N) < .4); fix[:NB] = False; fix[NB + ND:] = False
                new = np.where(fix, np.where(z[:, k] == 1, 3., -3.), new); d2 = max(d[k] - .15, .5)
            L2 = L.copy(); L2[:, k] = new
            s2 = L2.min(1); c2 = best_line(s2[dev], m[dev], isn[dev]); v2 = value(s2[big], c2, m[big], isn[big])
            ok = None; h = hold; a0 = ans[z[ans, k] == 0]
            H = slice(NB, N)
            def auc(x):
                r = np.argsort(np.argsort(x[H])) + 1; mm = m[H]; n1 = mm.sum(); return (r[mm].sum() - n1 * (n1 + 1) / 2) / (n1 * (~mm).sum())
            rq = lambda x, q: (x[H][m[H]] > np.quantile(x[H][~m[H]], 1 - q)).mean()
            def area(x, q, S):
                y = np.sort(x[S][~m[S]])[::-1][:max(1, int(round(q * (~m[S]).sum())))]; return (x[S][m[S]][:, None] > y[None]).mean()
            if name == NAMES[0]:
                zl = lambda x: x[dev][isn[dev]].max() + 1e-9
                h1, h2 = s[hold] >= zl(s), s2[hold] >= zl(s2)
                ok = isn[hold][h2].sum() == 0 and (h2 & m[hold]).sum() > (h1 & m[hold]).sum()
            elif name == NAMES[1]: ok = area(s2, .10, H) > area(s, .10, H)
            elif name == NAMES[2]: ok = area(s2, .10, hold) > area(s, .10, hold)
            elif name == NAMES[3]: ok = area(s2, .05, hold) > area(s, .05, hold)
            else: ok = area(s2, 1., hold) > area(s, 1., hold)
            p2 = potential(s2[big], m[big], isn[big]) if ok is not False else None
            if ok:
                acc += 1; harm += p2[0] < p[0] - .5; p = p2; L, s, c, v, d[k], trap[:, k] = L2, s2, c2, v2, d2, t2; e[:, k] = e2
        hb = s[big] >= c
        out[name].append((p[1], p[0], acc, harm, v / NB * 1000, v < 0))
st = np.array(start); print(f"patched on seen tickets {PEEK}; otherwise helpful {GOOD}, misleading {TRAP} (up to {BIGTRAP}) | start: recall {st[:,0].mean():.3f}, payoff per 1000 {st[:,1].mean():.1f}   runs {runs}")
for n, v in out.items():
    v = np.array(v, float); se = v.std(0, ddof=1) / sqrt(len(v))
    print(f"  {n:54s} recall {v[:,0].mean():.3f}+-{se[0]:.3f}  payoff {v[:,1].mean():7.1f}+-{se[1]:.1f}  accepted {v[:,2].mean():4.1f} of which harmful {v[:,3].mean():4.2f}  payoff at the line set on 700 tickets {v[:,4].mean():6.1f}, losing {v[:,5].mean():.2f}")
