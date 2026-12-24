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

for _ in range(runs):
    d = np.zeros(P); d[:GOOD] = rng.uniform(.5, .95, GOOD)
    y = (rng.random(n) < .29).astype(int); X = rng.normal(size=(n, P)) + y[:, None] * d
    yt = (rng.random(m) < .29).astype(int); Xt = rng.normal(size=(m, P)) + yt[:, None] * d
    one = np.ones(n)
    # known best weights
    thr, _k = picks((X @ d)[y == 0], Xt @ d, n, m); add("0 best possible weights", Xt @ d >= thr, yt)
    # naive: search and set the line on the same tickets
    b = climb(X, y, fit(X, y, one), 300, n)
    thr, _k = picks((X @ b)[y == 0], Xt @ b, n, m); add("1 reuse everything", Xt @ b >= thr, yt)
    # split
    h = n // 2
    b = climb(X[:h], y[:h], fit(X[:h], y[:h], one[:h]), 300, h)
    thr, _k = picks((X[h:] @ b)[y[h:] == 0], Xt @ b, n - h, m); add("2 half to search, half to certify", Xt @ b >= thr, yt)
    # masking: M tickets and already screened tickets are open, the rest only as an unlabelled pool
    k0 = min(100, n // 5)
    lab_open = np.zeros(n, bool); lab_open[:k0] = True
    keep_null = (y == 0) & ~lab_open; alive_t = np.ones(m, bool)
    nn = n - k0; sel = np.zeros(m, bool); last_fit = 10 ** 9
    while alive_t.any():
        est = (1 + keep_null.sum()) / (nn + 1) * m / max(1, alive_t.sum())
        if est <= ALPHA:
            sel = alive_t.copy(); break
        pool = np.r_[X[keep_null], Xt[alive_t]]
        frac = min(.95, keep_null.sum() * (1 + m / n) / max(1, len(pool)))
        if len(pool) < .9 * last_fit:
            last_fit = len(pool)
            opened = (y == 1) | ((y == 0) & ~keep_null)
            XX = np.r_[X[opened], pool]; tt = np.r_[y[opened], np.zeros(len(pool))]
            ww = np.r_[np.ones(opened.sum()), np.full(len(pool), frac)]
            b = fit(XX, tt, ww, it=4)
        sp = pool @ b
        step = max(1, int(len(pool) * .06)) if len(pool) > 200 else max(1, len(pool) // 40)
        cut = np.partition(sp, step - 1)[step - 1]
        idx_n, idx_t = np.where(keep_null)[0], np.where(alive_t)[0]
        q = len(idx_n)
        keep_null[idx_n[sp[:q] <= cut]] = False
        alive_t[idx_t[sp[q:] <= cut]] = False
    add("3 mask high-scoring non-M tickets", sel, yt)

for k in sorted(res):
    a = np.array(res[k]); print(f"n={n} {k:36s} false share {a[:,0].mean():.3f} (se {a[:,0].std()/len(a)**.5:.3f})  recall {a[:,1].mean():.3f} (10%: {np.quantile(a[:,1],.1):.3f})")
