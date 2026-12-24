"""Can a few direct fact answers expose an observer that really answers another question? (synthetic)"""
import sys
import numpy as np
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'round-3'))
from world import *

seed, runs = 0, 0
rng = np.random.default_rng(seed)
J = 4


def em(c, C, vm, known, pat, iters=150):
    n = len(c)
    q = np.zeros((n, 2 ** K)); q[vm, ALL_TRUE] = 1; q[known, pat[known]] = 1
    free = (~vm) & (~known)
    prior = np.ones(2 ** K); prior[ALL_TRUE] = 0; prior /= prior.sum()
    oh = np.stack([(c == v) for v in range(C)], 2).astype(float)
    f1 = oh[vm].sum(0) + .5; f1 /= f1.sum(1, keepdims=True)
    f0 = oh[~vm].sum(0) + .5; f0 /= f0.sum(1, keepdims=True)
    for _ in range(iters):
        ll = np.log(prior + 1e-300)[None].repeat(free.sum(), 0)
        for k in range(K):
            ll += np.where(PATTERNS[:, k][None] == 1, np.log(f1[k][c[free, k]])[:, None], np.log(f0[k][c[free, k]])[:, None])
        w = np.exp(ll - ll.max(1, keepdims=True)); q[free] = w / w.sum(1, keepdims=True)
        pz = q @ PATTERNS
        f1 = np.einsum("nk,nkc->kc", pz, oh) + .5; f1 /= f1.sum(1, keepdims=True)
        g = np.einsum("nk,nkc->kc", 1 - pz, oh) + .5; g /= g.sum(1, keepdims=True)
        prior = q[~vm].sum(0) + .5; prior[ALL_TRUE] = 0; prior /= prior.sum()
        stop = np.abs(g - f0).max() < 1e-4; f0 = g
        if stop:
            break
    return f1, f0, q


def score(c, f1, f0):
    lr = np.log(f1) - np.log(f0)
    v = np.stack([lr[k][c[:, k]] for k in range(K)], 1)
    return v.min(1) + 1e-6 * v.sum(1)


def counts(y, owner):
    """owner[k,j] = fact that observer (k,j) is taken to answer"""
    out = np.zeros((len(y), K), int)
    for k in range(K):
        for j in range(J):
            out[:, owner[k, j]] += y[:, k, j]
    return out


def best_owner(y, pat, vm, known):
    """for every observer: which fact explains its answers best on tickets whose facts are known"""
    use = vm | known
    z = PATTERNS[np.where(vm, ALL_TRUE, pat)][use]
    owner = np.zeros((K, J), int); margin = np.zeros((K, J))
    for k in range(K):
        for j in range(J):
            r = y[use, k, j]; ll = []
            for f in range(K):
                t = 0.0
                for v in (0, 1):
                    s = r[z[:, f] == v]; a = s.sum() + .5; b = len(s) - s.sum() + .5
                    t += s.sum() * np.log(a / (a + b)) + (len(s) - s.sum()) * np.log(b / (a + b))
                ll.append(t)
            alt = max(ll[f] for f in range(K) if f != k)
            margin[k, j] = alt - ll[k]
            owner[k, j] = int(np.argmax(ll)) if margin[k, j] > 3.0 else k
    return owner


res = {}
def add(n, *v): res.setdefault(n, []).append(v)
