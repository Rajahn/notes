"""Study 2: reusing the same labelled tickets (blind re-implementation)."""
import numpy as np, sys, time, json
P0, PPOS, ALPHA, M = 40, .29, 1/21, 1000

def draw(rng, n, shift):
    y = (rng.random(n) < PPOS)
    X = rng.standard_normal((n, P0 + 1))
    X[:, :8] += y[:, None] * shift
    X[:, -1] = 1.
    return X, y.astype(float)

def fit(X, y, lam, w=None, steps=30, tol=1e-5):
    p = X.shape[1]
    D = np.full(p, lam); D[-1] = 1e-6
    if w is None: w = np.zeros(p)
    for _ in range(steps):
        mu = 1 / (1 + np.exp(-(X @ w)))
        g = X.T @ (mu - y) + D * w
        H = (X * (mu * (1 - mu))[:, None]).T @ X
        H[np.diag_indices(p)] += D
        dw = np.linalg.solve(H, g)
        w = w - dw
        if np.abs(dw).max() < tol: break
    return w

def n_sel(score, y, alpha=ALPHA):
    """largest k such that the top-k have empirical false share <= alpha; returns k, cut"""
    o = np.argsort(-score, kind='stable')
    fs = np.cumsum(1 - y[o]) / np.arange(1, len(y) + 1)
    ok = np.flatnonzero(fs <= alpha)
    if len(ok) == 0: return 0, np.inf
    return ok[-1] + 1, score[o[ok[-1]]]

def result(sel, ynew):
    k = sel.sum(); tp = ynew[sel].sum()
    return float((k - tp) / max(k, 1)), float(tp / max(ynew.sum(), 1)), int(k)

def method_a(rng, X, y, Xn, yn, lam, steps=300, rel=.2):
    w = fit(X, y, lam)
    s0 = X @ w; k, cut = n_sel(s0, y)
    base = result(Xn @ w >= cut, yn) + (k,)
    # the intercept does not change the ranking: perturb the 40 weights only
    v = w[:-1].copy(); best = k; bcut = cut + 0.; Z = X[:, :-1]
    bcut = n_sel(Z @ v, y)[1]
    acc = 0
    for _ in range(steps):
        sd = rel * np.linalg.norm(v) / np.sqrt(P0)
        c = v + rng.normal(0, sd, P0)
        kk, cc = n_sel(Z @ c, y)
        if kk > best: v, best, bcut, acc = c, kk, cc, acc + 1
    return base, result(Xn[:, :-1] @ v >= bcut, yn) + (int(best), acc)

def screen(X, y, k, Xn, yn, lam, L, alpha=ALPHA, carried=None, allpos=False, warm=2):
    """conformal selection as bottom-up screening. L=None: never refit (plain split conformal);
    otherwise refit every L screened tickets on all labelled tickets revealed so far.
    carried: labelled tickets revealed in earlier batches, allowed for fitting although counted as hidden."""
    n, m = len(y), len(yn)
    rev = np.zeros(n, bool); rev[:k] = True
    if carried is not None: rev |= carried
    if allpos: rev |= y == 1
    XP = np.vstack([X[k:], Xn]); lab = np.zeros(len(XP), bool); lab[:n - k] = True
    neg = np.zeros(len(XP), bool); neg[:n - k] = y[k:] == 0
    uns = np.arange(len(XP)); N = int(neg.sum()); P = m
    w = fit(X[rev], y[rev], lam)
    c0 = m / (n - k + 1)
    nref = 0
    while True:
        if P == 0 or (1 + N) * c0 / P <= alpha: break
        o = uns[np.argsort(XP[uns] @ w, kind='stable')]
        take = o if L is None else o[:L]
        cN = N - np.cumsum(neg[take]); cP = P - np.cumsum(~lab[take])
        stop = np.flatnonzero((cP == 0) | ((1 + cN) * c0 <= alpha * np.maximum(cP, 1)))
        j = stop[0] + 1 if len(stop) else len(take)
        t = take[:j]; r = t[lab[t]] + k; rev_new = rev.copy(); rev_new[r] = True
        N, P = int(cN[j - 1]), int(cP[j - 1]); uns = o[j:]
        changed = rev_new.sum() > rev.sum(); rev = rev_new
        if len(stop): break
        if L is not None and changed:
            w = fit(X[rev], y[rev], lam, w, steps=warm); nref += 1
    sel = np.zeros(m, bool); u = uns[~lab[uns]] - (n - k); sel[u] = True
    return result(sel, yn), rev, N

def one(seed, n, lam=10., L=20, rel=.2, kfrac=.5, perfeature=False, batches=0, do=('a', 'b', 'c'), allpos=False):
    rng = np.random.default_rng(seed)
    shift = rng.uniform(.5, .95, 8) if perfeature else rng.uniform(.5, .95)
    X, y = draw(rng, n, shift); Xn, yn = draw(rng, M, shift)
    out = dict(d=float(np.mean(shift)))
    if 'a' in do: out['a0'], out['a'] = method_a(np.random.default_rng([9, *seed]), X, y, Xn, yn, lam, rel=rel)
    if 'b' in do: out['b'] = screen(X, y, n // 2, Xn, yn, lam, None)[0]
    k = int(n * kfrac)
    if 'c' in do: out['c'] = screen(X, y, k, Xn, yn, lam, L, allpos=allpos)[0]
    if batches:
        carried = np.zeros(n, bool); res = []
        for b in range(batches):
            if b: Xn, yn = draw(rng, M, shift)
            r, rev, _ = screen(X, y, k, Xn, yn, lam, L, carried=carried, allpos=allpos)
            carried |= rev; carried[:k] = False
            res.append(r + (int(carried.sum()), int((carried & (y == 0)).sum())))
        out['stream'] = res
    return out

if __name__ == '__main__':
    n, a, b, fn = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    kw = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
    t0 = time.time()
    with open(fn, 'a') as fh:
        for s in range(a, b):
            r = one([202, n, s], n, **kw); r['seed'] = s
            fh.write(json.dumps(r, default=float) + '\n'); fh.flush()
    print('done', n, b - a, 'runs', round(time.time() - t0, 1), 's')
