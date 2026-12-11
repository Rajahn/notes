#!/usr/bin/env python3
"""Freedman (1983) screening paradox, re-simulated: n=100, p=50 pure-noise predictors, y pure noise.
Pass 1: regress y on all 50, keep predictors with p < 0.25. Pass 2: refit on kept ones; count p < 0.05, overall F p.
"""
import numpy as np
from scipy import stats

RNG = np.random.default_rng(1983)


def ols(X, y):
    n, k = X.shape
    X1 = np.column_stack([np.ones(n), X])
    beta, *_ = np.linalg.lstsq(X1, y, rcond=None)
    resid = y - X1 @ beta
    df = n - k - 1
    s2 = resid @ resid / df
    cov = s2 * np.linalg.inv(X1.T @ X1)
    t = beta[1:] / np.sqrt(np.diag(cov)[1:])
    p = 2 * stats.t.sf(np.abs(t), df)
    ss_tot = ((y - y.mean()) ** 2).sum()
    r2 = 1 - (resid @ resid) / ss_tot
    f = (r2 / k) / ((1 - r2) / df)
    return p, r2, stats.f.sf(f, k, df)


def main(reps=2000, n=100, p=50):
    kept, sig, r2s, fp_lt05 = [], [], [], []
    for _ in range(reps):
        X = RNG.standard_normal((n, p))
        y = RNG.standard_normal(n)
        p1, _, _ = ols(X, y)
        keep = p1 < 0.25
        if keep.sum() == 0:
            continue
        p2, r2, fp = ols(X[:, keep], y)
        kept.append(keep.sum())
        sig.append((p2 < 0.05).sum())
        r2s.append(r2)
        fp_lt05.append(fp < 0.05)
    print('reps=%d, n=%d, p=%d noise predictors' % (len(kept), n, p))
    print('mean kept after screening (p<0.25): %.1f' % np.mean(kept))
    print('mean # coefficients with p<0.05 in refit: %.1f' % np.mean(sig))
    print('mean R^2 in refit: %.3f' % np.mean(r2s))
    print('share of runs with overall F-test p<0.05: %.3f' % np.mean(fp_lt05))


if __name__ == '__main__':
    main()
