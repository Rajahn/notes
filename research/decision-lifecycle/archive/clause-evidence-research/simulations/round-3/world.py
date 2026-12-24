"""Synthetic tickets for the literature check. Nothing here is real data.

A verdict M needs three facts to hold together. A non-M ticket breaks at least one of them.
Each fact is read by several observers whose errors are correlated.
"""
import numpy as np

K = 3
PATTERNS = np.array([[(i >> k) & 1 for k in range(K)] for i in range(2 ** K)])
ALL_TRUE = 2 ** K - 1


def pattern_prior(p_m=0.29, n_false=(0.60, 0.30, 0.10), weight=(0.35, 0.45, 0.20)):
    w = np.array(weight)
    p = np.zeros(2 ** K)
    p[ALL_TRUE] = p_m
    for idx, z in enumerate(PATTERNS):
        miss = np.where(z == 0)[0]
        if len(miss) == 0:
            continue
        # probability of a given set of broken facts, proportional to product of weights
        sets = [i for i, q in enumerate(PATTERNS) if (q == 0).sum() == len(miss)]
        tot = sum(np.prod(w[PATTERNS[i] == 0]) for i in sets)
        p[idx] = (1 - p_m) * n_false[len(miss) - 1] * np.prod(w[miss]) / tot
    return p / p.sum()


def draw(rng, n, d, thr, rho=0.4, rho_case=0.08, shortcut=False, p=None):
    """returns pattern index, yes-counts per fact (n,K), is_N flag"""
    p = pattern_prior() if p is None else p
    pat = rng.choice(len(p), size=n, p=p)
    z = PATTERNS[pat]
    J = d.shape[1]
    case = rng.standard_normal((n, 1, 1))
    fam = rng.standard_normal((n, K, 1))
    own = rng.standard_normal((n, K, J))
    signal = np.repeat(z[:, :, None], J, axis=2).astype(float)
    if shortcut:  # two of fact 2's observers really answer the question of fact 1
        signal[:, 1, 1:] = z[:, [0]]
    x = d[None] * signal + np.sqrt(rho_case) * case + np.sqrt(rho) * fam + np.sqrt(1 - rho - rho_case) * own
    y = (x > thr[None]).astype(int)
    pn = np.where(z[:, 1] == 0, 0.8, 0.3)
    is_n = (rng.random(n) < pn) & (pat != ALL_TRUE)
    return pat, y, is_n


def payoff_curve(score, pat, is_n):
    """best total payoff over cuts, and the recall there (ties are taken together)"""
    order = np.argsort(-score, kind="stable")
    s = score[order]
    m = (pat[order] == ALL_TRUE)
    gain = np.where(m, 1.0, np.where(is_n[order], -20.0, -2.0))
    cum = np.cumsum(gain)
    tp = np.cumsum(m)
    last = np.r_[s[1:] != s[:-1], True]
    c = np.where(last, cum, -np.inf)
    i = int(np.argmax(c))
    if c[i] <= 0:
        return 0.0, 0.0, 0.0
    hits = i + 1
    fpn = is_n[order][:hits].sum() / hits
    return tp[i] / max(1, m.sum()), c[i] / len(score) * 1000, fpn
