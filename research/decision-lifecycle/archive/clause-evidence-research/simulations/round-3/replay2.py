"""Same frozen yes/no readings, two ways to use them (synthetic).
 rules : today's structure. One core reading plus up to 3 further readings must all agree; union of up to 6 such rules, >=5 M each, zero N, >=90% M on 700 tickets.
 ledger: readings of one fact are weighed together (tables learned from verdicts only, clause structure fixed), a ticket is as strong as its weakest fact;
         line = lowest strength with zero N (or best payoff) on the same 700 tickets, scored out of fold.
Both are then judged on 774 other tickets and on a big sample."""
import sys
from itertools import combinations
from math import comb, sqrt
import numpy as np
seed, runs, K, J, RHO, QUAL = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]); TRAP, MINTP, MAXU = float(sys.argv[7]), int(sys.argv[8]), int(sys.argv[9])
rng = np.random.default_rng(seed); ND, NH, NB = 700, 774, 40000; N = ND + NH + NB; C = J + 1
dev, hold, big = slice(0, ND), slice(ND, ND + NH), slice(ND + NH, N)
PAT = np.array([[(p >> k) & 1 for k in range(K)] for p in range(2 ** K)]); ALL = 2 ** K - 1
def world():
    m = rng.random(N) < .29; nf = np.minimum(rng.choice([1, 2, 3], N, p=[.6, .3, .1]), K); w = np.r_[.30, .40, np.full(K - 2, .30 / (K - 2))]
    key = rng.random((N, K)) ** (1 / w[None]); rank = np.argsort(np.argsort(-key, 1), 1); z = np.ones((N, K), int); z[(rank < nf[:, None]) & ~m[:, None]] = 0
    isn = (rng.random(N) < np.where(z[:, 1] == 0, .8, .3)) & ~m
    d = rng.uniform(QUAL - .5, QUAL + .5, (K, J)); thr = d * rng.uniform(.5, .85, (K, J))
    x = z[..., None] * d[None] + sqrt(RHO) * rng.standard_normal((N, K, 1)) + sqrt(1 - RHO) * rng.standard_normal((N, K, J))
    Y = x > thr[None]; tr = (rng.random((N, K)) < TRAP) & (z == 0); Y |= tr[..., None]; return m, isn, z, Y
def em(c, vm, iters=120):
    n = len(c); q = np.zeros((n, 2 ** K)); q[vm, ALL] = 1; free = ~vm; prior = np.ones(2 ** K); prior[ALL] = 0; prior /= prior.sum()
    tab = lambda s: np.stack([np.bincount(c[s, k], minlength=C) + .5 for k in range(K)]).astype(float)
    f1 = tab(vm); f1 /= f1.sum(1, keepdims=True); f0 = tab(free); f0 /= f0.sum(1, keepdims=True); oh = np.stack([(c == v) for v in range(C)], 2).astype(float)
    for _ in range(iters):
        ll = np.zeros((free.sum(), 2 ** K))
        for k in range(K): ll += np.where(PAT[:, k][None] == 1, np.log(f1[k][c[free, k]])[:, None], np.log(f0[k][c[free, k]])[:, None])
        ll += np.log(prior + 1e-300)[None]; ll -= ll.max(1, keepdims=True); w = np.exp(ll); q[free] = w / w.sum(1, keepdims=True); pz = q @ PAT
        f1 = np.einsum("nk,nkc->kc", pz, oh) + .5; f1 /= f1.sum(1, keepdims=True); g = np.einsum("nk,nkc->kc", 1 - pz, oh) + .5; g /= g.sum(1, keepdims=True)
        prior = q[free].sum(0) + .5; prior[ALL] = 0; prior /= prior.sum(); done = np.abs(g - f0).max() < 1e-4; f0 = g
        if done: break
    return np.log(f1) - np.log(f0)
def strength(c, lr): e = np.stack([lr[k][c[:, k]] for k in range(K)], 1); return e.min(1) + 1e-3 * e.sum(1)
def search(Y, m, isn):
    P = Y.reshape(len(Y), -1); u = ~m & ~isn; cand = []
    for core in range(J):
        oth = [j for j in range(K * J) if j != core]
        for r in range(4):
            for v in combinations(oth, r):
                h = P[:, core].copy()
                for j in v: h &= P[:, j]
                tp = (h & m).sum()
                if tp >= MINTP and not (h & isn).any() and (h & u).sum() <= MAXU and tp >= .9 * h.sum(): cand.append(((core,) + v, h))
    cov = np.zeros(len(Y), bool); out = []
    for _ in range(6):
        best = None
        for rule, h in cand:
            new = h & ~cov; g = (new & m).sum() - 2 * (new & u).sum()
            if (new & m).sum() >= MINTP and (new & m).sum() >= .9 * new.sum() and (best is None or g > best[0]): best = (g, rule, h)
        if best is None or best[0] <= 0: break
        out.append(best[1]); cov |= best[2]
    return out
def apply(Y, rules):
    P = Y.reshape(len(Y), -1); h = np.zeros(len(Y), bool)
    for r in rules: h |= P[:, list(r)].all(1)
    return h
def st(h, m, isn): return (h & m).sum() / m.sum(), (h & isn).sum(), (h & ~m & ~isn).sum(), ((h & m).sum() - 20. * (h & isn).sum() - 2. * (h & ~m & ~isn).sum()) / len(m) * 1000, (h & ~m).sum() / max(h.sum(), 1)
R = {k: [] for k in ("rules", "ledger, zero N on 700", "ledger, best payoff on 700", "ledger at the rules' own false share")}; net = []
for r in range(runs):
    m, isn, z, Y = world(); c = Y.sum(2); D = [a[dev] for a in (m, isn, c, Y)]
    hr = apply(Y, search(D[3], D[0], D[1])); fold = rng.integers(0, 5, ND); oof = np.zeros(ND)
    for f in range(5): oof[fold == f] = strength(D[2][fold == f], em(D[2][fold != f], D[0][fold != f]))
    s = strength(c, em(D[2], D[0]))
    t0 = oof[D[1]].max() + 1e-9; o = np.argsort(-oof); cs = np.cumsum(np.where(D[0][o], 1., np.where(D[1][o], -20., -2.))); i = int(np.argmax(cs)); t1 = oof[o][i] if cs[i] > 0 else np.inf
    q = (hr[big] & ~m[big]).sum(); t2 = np.sort(s[big][~m[big]])[::-1][max(int(q) - 1, 0)] if q else np.inf
    for name, h in (("rules", hr), ("ledger, zero N on 700", s >= t0), ("ledger, best payoff on 700", s >= t1), ("ledger at the rules' own false share", s > t2)):
        R[name].append(st(h[big], m[big], isn[big]) + st(h[hold], m[hold], isn[hold]))
    # on 774 tickets: ledger allowed the same number of wrong hits as the rules
    hh, mh = hr[hold], m[hold]; w = int((hh & ~mh).sum()); sh = s[hold]; tt = np.sort(sh[~mh])[::-1][w]; hl = sh > tt
    win, lose = int((hl & ~hh & mh).sum()), int((hh & ~hl & mh).sum()); net.append((win, lose, sum(comb(win + lose, i) for i in range(win, win + lose + 1)) / 2 ** (win + lose) if win + lose else 1.))
print(f"look-perfect false pairs {TRAP}, rules need >= {MINTP} M and <= {MAXU} U each; facts {K}, readings per fact {J}, shared noise {RHO}, quality {QUAL}, runs {runs}")
for k, v in R.items():
    v = np.array(v, float); print(f"  {k:38s} big: recall {v[:,0].mean():.3f}, false share {v[:,4].mean():.3f}, payoff/1000 {v[:,3].mean():6.1f} | 774: recall {v[:,5].mean():.3f}, N {v[:,6].mean():.2f}, U {v[:,7].mean():.2f}")
n = np.array(net, float); print(f"  774 tickets, same number of wrong hits: ledger finds {n[:,0].mean():.1f} more M and loses {n[:,1].mean():.1f}; net {(n[:,0]-n[:,1]).mean():.1f} (10th-90th pct {np.percentile(n[:,0]-n[:,1],10):.0f}..{np.percentile(n[:,0]-n[:,1],90):.0f}); p<.05 in {(n[:,2]<.05).mean():.2f}")
