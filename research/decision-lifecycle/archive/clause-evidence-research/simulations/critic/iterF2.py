"""Red team, claim F: iterate5.py with its assumptions adjustable. Differences are marked ##."""
import sys, argparse
from math import sqrt
import numpy as np
ap = argparse.ArgumentParser()
ap.add_argument("--seed", type=int, default=1); ap.add_argument("--runs", type=int, default=24); ap.add_argument("--steps", type=int, default=30)
ap.add_argument("--good", type=float, default=.3); ap.add_argument("--trap", type=float, default=.2); ap.add_argument("--big", type=float, default=.08)
ap.add_argument("--topfix", type=float, default=0.)      ## share of proposals that only clean the top: remove half of the look-perfect false cases, cost a little sharpness
ap.add_argument("--keep", type=int, default=0)           ## 1: look-perfect cases stay and add up; 0: as in iterate5 (any later proposal on the fact heals half, a new trap replaces the old)
ap.add_argument("--start_trap", type=float, default=0.)  ## share of false cases that look perfect at the start (lace read as a hole)
ap.add_argument("--noise", type=float, default=0.)       ## share of labels (both ways, on 1,008 labelled tickets) that are arguable
ap.add_argument("--dlo", type=float, default=1.9); ap.add_argument("--dhi", type=float, default=2.5)
ap.add_argument("--tdlo", type=float, default=.3); ap.add_argument("--tdhi", type=float, default=.8)   # bulk improvement that hides the trap
ap.add_argument("--which", type=str, default="0,1,2,3,4,7,8"); ap.add_argument("--tag", type=str, default="")
a_ = ap.parse_args(); seed, runs, STEPS = a_.seed, a_.runs, a_.steps
K = 3; W = np.array([.35, .45, .20]); NB, ND, NH = 14000, 700, 308; N = NB + ND + NH
big, dev, hold, H = slice(0, NB), slice(NB, NB + ND), slice(NB + ND, N), slice(NB, N)
LAM = np.linspace(.004, .0485, 12)
def world(rng):
    m = rng.random(N) < .29; nf = rng.choice([1, 2, 3], N, p=[.6, .3, .1])
    key = rng.random((N, K)) ** (1 / W[None]); rank = np.argsort(np.argsort(-key, 1), 1)
    z = np.ones((N, K), int); z[(rank < nf[:, None]) & ~m[:, None]] = 0
    isn = (rng.random(N) < np.where(z[:, 1] == 0, .8, .3)) & ~m
    return m, z, isn, np.sqrt(.9) * rng.standard_normal((N, K)) + np.sqrt(.1) * rng.standard_normal((N, 1))
def col(z, e, d, trap): return d * (z * d + e) - d * d / 2 + 6. * (trap & (z == 0))
def cumpay(s, m, isn):
    o = np.argsort(-s); return o, np.cumsum(np.where(m[o], 1., np.where(isn[o], -20., -2.)))
def best_line(s, m, isn):
    o, c = cumpay(s, m, isn); i = int(np.argmax(c)); return s[o][i] if c[i] > 0 else np.inf
def potential(s, m, isn):
    o, c = cumpay(s, m, isn); i = int(np.argmax(c)); return (max(c[i], 0) / len(s) * 1000, m[o][:i + 1].sum() / m.sum() if c[i] > 0 else 0.)
def released(s, line, m, isn):
    """## what step 4 would really release: line fixed, first 10,000 fresh tickets reviewed, one pooled anytime-valid payoff test"""
    h = s >= line; f = np.where(h[:10000])[0]
    if not len(f): return 0., 0.
    g = np.where(m[f], 1., np.where(isn[f], -20., -2.)); w = np.cumsum(np.log1p(LAM[None] * g[:, None]), 0); mx = w.max(1)
    e = mx + np.log(np.exp(w - mx[:, None]).mean(1)); ok = (e >= np.log(20)).any()
    return ((h & m).sum() / m.sum(), (np.where(m, 1., np.where(isn, -20., -2.)) * h).sum() / len(m) * 1000) if ok else (0., 0.)
NAMES = ["0 today: zero N on 308 at the 700-ticket line, more hits", "1 recall at zero false N, all 1008", "2 area up to 10%, 308 unseen", "3 area up to 5%, 308 unseen",
         "4 whole ordering, 308 unseen", "5 area up to 10%, all 1008", "6 area up to 10% on 308 AND hits at the line gain no N on 308"]
use = [NAMES[int(i)] for i in a_.which.split(",")]; out = {n: [] for n in use}; start = []
for r in range(runs):
    for name in use:
        rng = np.random.default_rng([seed, r]); rn = np.random.default_rng([seed, r, 7])
        m, z, isn, e = world(rng); d = rng.uniform(a_.dlo, a_.dhi, K); trap = np.zeros((N, K), bool)
        if a_.start_trap: trap = rng.random((N, K)) < a_.start_trap
        ml, il = m.copy(), isn.copy()                                  ## labels as seen by the loop
        if a_.noise:
            fl = rn.random(N) < np.where(m, a_.noise, a_.noise * .29 / .71); fl[big] = False
            half = rn.random(N) < .5; ml = np.where(fl, ~m, m); il = np.where(fl, m & half, isn)
        L = np.stack([col(z[:, k], e[:, k], d[k], trap[:, k]) for k in range(K)], 1); s = L.min(1); p = potential(s[big], m[big], isn[big])
        if name == use[0]: start.append((p[1], p[0]))
        nm = np.where(~m[dev])[0] + NB; ans = rng.choice(nm, 80, replace=False); Mk = np.where(m[NB:])[0] + NB; acc = harm = 0
        mh, ih = ml[H], il[H]
        def auc(x):
            q = np.argsort(np.argsort(x[H])) + 1; n1 = mh.sum(); return (q[mh].sum() - n1 * (n1 + 1) / 2) / (n1 * (~mh).sum())
        rq = lambda x, q: (x[H][mh] > np.quantile(x[H][~mh], 1 - q)).mean(); z0 = lambda x: (x[H][mh] > x[H][ih].max()).mean()
        def area(x, q, S):
            y0 = np.sort(x[S][~ml[S]])[::-1][:max(1, int(round(q * (~ml[S]).sum())))]; return (x[S][ml[S]][:, None] > y0[None]).mean()
        for _ in range(STEPS):
            k = rng.integers(K); u = rng.random(); own = rng.standard_normal(N); t = rng.random(N); G, T, X = a_.good, a_.trap, a_.topfix
            rest = (1 - G - T - X) / 2; kind = "good" if u < G else "top" if u < G + X else "null" if u < G + X + rest else "worse" if u < 1 - T else "trap"
            dd = {"good": rng.uniform(.15, .5), "top": -rng.uniform(.0, .15), "null": 0., "worse": -rng.uniform(.1, .4), "trap": rng.uniform(a_.tdlo, a_.tdhi)}[kind]
            share = rng.uniform(.4, 1.) * a_.big if kind == "trap" else 0.
            d2 = min(max(d[k] + dd, .5), 3.2); e2 = .8 * e[:, k] + .6 * own
            if kind == "top": t2 = trap[:, k] & (t < .5)
            elif a_.keep: t2 = trap[:, k] | (t < share)
            else: t2 = t < share if share else trap[:, k] & (t < .5)
            new = col(z[:, k], e2, d2, t2); L2 = L.copy(); L2[:, k] = new; s2 = L2.min(1); c = name[0]
            if c == "0":
                zl = lambda x: x[dev][il[dev]].max() + 1e-9; h1, h2 = s[hold] >= zl(s), s2[hold] >= zl(s2)
                ok = il[hold][h2].sum() == 0 and (h2 & ml[hold]).sum() > (h1 & ml[hold]).sum()
            elif c == "1": ok = z0(s2) > z0(s)
            elif c == "2": ok = area(s2, .10, hold) > area(s, .10, hold)
            elif c == "3": ok = area(s2, .05, hold) > area(s, .05, hold)
            elif c == "4": ok = area(s2, 1., hold) > area(s, 1., hold)
            elif c == "5": ok = area(s2, .10, H) > area(s, .10, H)
            else:
                b1, b2 = best_line(s[dev], ml[dev], il[dev]), best_line(s2[dev], ml[dev], il[dev])
                ok = area(s2, .10, hold) > area(s, .10, hold) and (il[hold] & (s2[hold] >= b2)).sum() <= (il[hold] & (s[hold] >= b1)).sum()
            if ok:
                p2 = potential(s2[big], m[big], isn[big]); acc += 1; harm += p2[0] < p[0] - .5; p = p2; L, s, d[k], trap[:, k] = L2, s2, d2, t2; e[:, k] = e2
        rel = released(s[big], best_line(s[H], mh, ih), m[big], isn[big]); out[name].append((p[1], p[0], acc, harm, rel[0], rel[1], trap[big].mean()))
st = np.array(start); print(f"## {a_.tag} | helpful {a_.good}, top-fix {a_.topfix}, misleading {a_.trap} (<= {a_.big}), keep={a_.keep}, start trap {a_.start_trap}, label noise {a_.noise} | start: recall {st[:,0].mean():.3f} payoff {st[:,1].mean():.1f} runs {runs}")
ref = np.array(out[use[0]], float)
for n, v in out.items():
    v = np.array(v, float); D = v - ref; sd = D.std(0, ddof=1) / sqrt(len(v))
    print(f"  {n:62s} ideal-line recall {v[:,0].mean():.3f} ({D[:,0].mean():+.3f}+-{sd[0]:.3f}) | RELEASED after 10,000 fresh: recall {v[:,4].mean():.3f} ({D[:,4].mean():+.3f}+-{sd[4]:.3f}) payoff {v[:,5].mean():5.1f} ({D[:,5].mean():+5.1f}+-{sd[5]:.1f}) | accepted {v[:,2].mean():4.1f} harmful {v[:,3].mean():3.1f} | perfect-looking false {v[:,6].mean():.3f}")
