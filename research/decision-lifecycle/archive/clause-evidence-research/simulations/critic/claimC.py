"""Red team, claim C: (1) 'only the number of high-scoring non-M tickets' as feedback, (2) false share given that something was released,
(3) what the 4.8% target is worth in money, (4) a plain cross-fitted line as a baseline."""
import sys
import numpy as np
import acs_fn as A
from acs_fn import fit, picks, mask_run, P, GOOD, m, ALPHA
seed, runs, n, part = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
rng = np.random.default_rng(seed); A.rng = rng
res = {}
def add(tag, sel, y, pn=1.0):
    k = sel.sum(); fp = (sel & (y == 0)).sum(); tp = (sel & (y == 1)).sum()
    res.setdefault(tag, []).append((fp / max(1, k), tp / max(1, (y == 1).sum()), k > 0, tp - 20 * fp, tp - 20 * .6 * fp - 2 * .4 * fp))

def count_climb(X, y, b, steps, alive):
    """the agent never sees a hidden ticket: for every candidate it is told only HOW MANY non-M tickets are above each line"""
    s = X @ b; best = picks(s[y == 0], s, len(X), len(s))[1]; scale = np.abs(b).mean()
    for _ in range(steps):
        nb = b + rng.normal(size=len(b)) * scale * .25; s = X @ nb; v = picks(s[y == 0], s, len(X), len(s))[1]
        if v >= best: b, best = nb, v
    return b

for _ in range(runs):
    d = np.zeros(P); d[:GOOD] = rng.uniform(.5, .95, GOOD)
    X, y = A.new_batch(d, n); Xt, yt = A.new_batch(d, m); one = np.ones(n)
    k0 = min(100, n // 5); op = np.zeros(n, bool); op[:k0] = True
    if part == "count":
        sel, seen = mask_run(X, y, Xt, op); add("a masked, no count queries", sel, yt)
        # a start that uses permitted information only: M tickets + low-scoring half of the non-M tickets
        b0 = fit(X, y, one); s0 = X @ b0; low = (y == 0) & (s0 <= np.quantile(s0[y == 0], .8)); use = (y == 1) | low
        b0 = fit(X[use], y[use], one[use])
        for steps in (0, 10, 30, 100, 300):
            b = count_climb(X, y, b0, steps, None); thr, _k = picks((X @ b)[y == 0], Xt @ b, n, m)
            add(f"b {steps:3d} candidates judged by the NUMBER of hidden non-M tickets", Xt @ b >= thr, yt)
    if part == "money":
        sel, seen = mask_run(X, y, Xt, op); add("a masked at 4.8%", sel, yt)
        thr, _k = picks((X @ d)[y == 0], Xt @ d, n, m); add("b best weights at 4.8%", Xt @ d >= thr, yt)
        # cross-fitting: every label is used for fitting and for the line
        folds = np.arange(n) % 5; so = np.zeros(n)
        for f in range(5): bf = fit(X[folds != f], y[folds != f], one[folds != f]); so[folds == f] = (X[folds == f] @ bf) / np.linalg.norm(bf)
        ba = fit(X, y, one); st = Xt @ ba / np.linalg.norm(ba)
        thr, _k = picks(so[y == 0], st, n, m); add("c five-fold cross-fitted line, plain", st >= thr, yt)
        # payoff-optimal cut for the best weights, oracle
        s = Xt @ d; o = np.argsort(-s); g = np.where(yt[o] == 1, 1., -20.); c = np.cumsum(g); i = int(np.argmax(c)); z = np.zeros(m, bool)
        if c[i] > 0: z[o[:i + 1]] = True
        add("d best weights, payoff-optimal cut (oracle)", z, yt)
for k in sorted(res):
    a = np.array(res[k], float); r = a[:, 2] > 0
    print(f"n={n} {k:66s} false share {a[:,0].mean():.3f} | released in {r.mean():.2f} of runs, false share when released {a[r,0].mean():.3f} | recall {a[:,1].mean():.3f} | payoff per batch, all non-M=N {a[:,3].mean():6.1f} (P<0 {np.mean(a[:,3]<0):.2f}), 60% N {a[:,4].mean():6.1f}")
