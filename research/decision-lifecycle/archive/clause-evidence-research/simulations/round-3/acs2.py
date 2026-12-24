"""Let an optimiser reuse the same labelled tickets: naive reuse, a clean split, or masking of high-scoring non-M tickets. (synthetic)"""
import sys
import numpy as np

seed, runs, n = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(seed)
P, GOOD, m, ALPHA = 40, 8, 1000, 1 / 21


def fit(X, t, w, lam=5.0, it=8):
    A = np.c_[np.ones(len(X)), X]; b = np.zeros(A.shape[1]); R = np.eye(A.shape[1]) * lam; R[0, 0] = 1e-3
    for _ in range(it):
        p = 1 / (1 + np.exp(-np.clip(A @ b, -30, 30)))
        H = (A * (w * p * (1 - p) + 1e-9)[:, None]).T @ A + R
        b = b + np.linalg.solve(H, A.T @ (w * (t - p)) - R @ b)
    return b[1:]


def picks(s_null, s_all, n_lab, m_test):
    """largest set of new tickets whose estimated false share is at most ALPHA"""
    order = np.sort(s_all)[::-1]
    null = np.sort(s_null)[::-1]
    above = np.searchsorted(-null, -order, side="right")
    est = (1 + above) / (n_lab + 1) * m_test / np.arange(1, len(order) + 1)
    ok = np.where(est <= ALPHA)[0]
    return (order[ok[-1]], ok[-1] + 1) if len(ok) else (np.inf, 0)


def climb(X, t, b, steps, n_lab):
    """an optimiser that keeps every change that looks better on the data it can see"""
    s = X @ b; best = picks(s[t == 0], s, n_lab, len(s))[1]
    scale = np.abs(b).mean()
    for _ in range(steps):
        nb = b + rng.normal(size=len(b)) * scale * 0.25
        s = X @ nb; v = picks(s[t == 0], s, n_lab, len(s))[1]
        if v >= best:
            b, best = nb, v
    return b


res = {}
def add(tag, sel, y):
    k = sel.sum(); res.setdefault(tag, []).append(((sel & (y == 0)).sum() / max(1, k), (sel & (y == 1)).sum() / max(1, (y == 1).sum())))


def mask_run(X, y, Xt, start_open, hint=None):
    """screen from the bottom; high-scoring non-M tickets stay hidden, only their number is used.
    hint = tickets already seen as non-M in earlier batches: used for fitting, still counted as hidden"""
    n, m = len(X), len(Xt)
    keep_null = (y == 0) & ~start_open; alive_t = np.ones(m, bool); nn = n - start_open.sum(); last_fit = 10 ** 9
    seen = start_open.copy() if hint is None else (start_open | hint)
    while alive_t.any():
        if (1 + keep_null.sum()) / (nn + 1) * m / max(1, alive_t.sum()) <= ALPHA:
            return alive_t, seen | ((y == 0) & ~keep_null)
        pool = np.r_[X[keep_null], Xt[alive_t]]
        if len(pool) < .9 * last_fit:
            last_fit = len(pool)
            opened = (y == 1) | ((y == 0) & (~keep_null | seen))
            rest = np.r_[X[keep_null & ~seen], Xt[alive_t]]
            frac = min(.95, keep_null.sum() * (1 + m / n) / max(1, len(pool)))
            b = fit(np.r_[X[opened], rest], np.r_[y[opened], np.zeros(len(rest))], np.r_[np.ones(opened.sum()), np.full(len(rest), frac)], it=4)
        sp = pool @ b
        step = max(1, int(len(pool) * .06)) if len(pool) > 200 else max(1, len(pool) // 40)
        cut = np.partition(sp, step - 1)[step - 1]
        i_n, i_t = np.where(keep_null)[0], np.where(alive_t)[0]; q = len(i_n)
        keep_null[i_n[sp[:q] <= cut]] = False; alive_t[i_t[sp[q:] <= cut]] = False
    return np.zeros(m, bool), seen | ((y == 0) & ~keep_null)


def new_batch(d, m):
    y = (rng.random(m) < .29).astype(int)
    return rng.normal(size=(m, P)) + y[:, None] * d, y

BATCHES = 8
for _ in range(runs):
    d = np.zeros(P); d[:GOOD] = rng.uniform(.5, .95, GOOD)
    X, y = new_batch(d, n); Xt, yt = new_batch(d, m); one = np.ones(n)
    for share in (.5, .7):
        h = int(n * share)
        b = fit(X[:h], y[:h], one[:h])
        thr, _k = picks((X[h:] @ b)[y[h:] == 0], Xt @ b, n - h, m); add(f"split {share:.0%} to fit, plain fit", Xt @ b >= thr, yt)
    k0 = min(100, n // 5); op = np.zeros(n, bool); op[:k0] = True
    sel, seen = mask_run(X, y, Xt, op); add("mask, batch 1", sel, yt)
    for t in range(2, BATCHES + 1):
        Xb, yb = new_batch(d, m)
        sel, seen = mask_run(X, y, Xb, op, hint=seen); add(f"mask, batch {t} with the same labels", sel, yb)

for k in sorted(res):
    a = np.array(res[k]); print(f"n={n} {k:40s} false share {a[:,0].mean():.3f} (se {a[:,0].std()/len(a)**.5:.3f}, over twice the target {np.mean(a[:,0] > 2*ALPHA):.2f})  recall {a[:,1].mean():.3f} (10%: {np.quantile(a[:,1],.1):.3f})")
