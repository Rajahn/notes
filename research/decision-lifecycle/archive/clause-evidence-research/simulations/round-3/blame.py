"""What can verdict labels teach about the observers of single facts, and how many direct fact answers are needed?"""
import sys
import numpy as np
from world import *

seed, runs, shortcut, noise = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
rng = np.random.default_rng(seed)
LO, HI = float(sys.argv[5]), float(sys.argv[6])
J = 4
C = J + 1


def true_tables(d, thr):
    pat, y, _ = draw(np.random.default_rng(12345), 400000, d, thr, shortcut=bool(shortcut))
    z = PATTERNS[pat]
    c = y.sum(2)
    f1 = np.stack([np.bincount(c[z[:, k] == 1, k], minlength=C) for k in range(K)]).astype(float)
    f0 = np.stack([np.bincount(c[z[:, k] == 0, k], minlength=C) for k in range(K)]).astype(float)
    return f1 / f1.sum(1, keepdims=True), f0 / f0.sum(1, keepdims=True)


def em(c, verdict_m, known, z_known, iters=300):
    """c: yes-counts; verdict_m: bool; known: bool mask with facts answered directly."""
    n = len(c)
    q = np.zeros((n, 2 ** K))
    q[verdict_m, ALL_TRUE] = 1
    q[known] = 0
    q[known, z_known[known]] = 1
    free = (~verdict_m) & (~known)
    prior = np.ones(2 ** K)
    prior[ALL_TRUE] = 0
    prior /= prior.sum()
    f1 = np.stack([np.bincount(c[verdict_m, k], minlength=C) + 0.5 for k in range(K)]).astype(float)
    f1 /= f1.sum(1, keepdims=True)
    # start: a no-fact ticket reads like the average non-M ticket, tilted away from the true-fact table
    f0 = np.stack([np.bincount(c[~verdict_m, k], minlength=C) + 0.5 for k in range(K)]).astype(float)
    f0 /= f0.sum(1, keepdims=True)
    onehot = np.stack([(c == v) for v in range(C)], 2).astype(float)  # n,K,C
    for _ in range(iters):
        ll = np.zeros((free.sum(), 2 ** K))
        for k in range(K):
            a = np.log(f1[k][c[free, k]])[:, None]
            b = np.log(f0[k][c[free, k]])[:, None]
            ll += np.where(PATTERNS[:, k][None] == 1, a, b)
        with np.errstate(divide="ignore"):
            ll += np.log(prior)[None]
        ll -= ll.max(1, keepdims=True)
        w = np.exp(ll)
        q[free] = w / w.sum(1, keepdims=True)
        pz = q @ PATTERNS  # P(z_k = 1)
        f1 = np.einsum("nk,nkc->kc", pz, onehot) + 0.5
        f0n = np.einsum("nk,nkc->kc", 1 - pz, onehot) + 0.5
        f1 /= f1.sum(1, keepdims=True)
        f0_new = f0n / f0n.sum(1, keepdims=True)
        prior_new = q[~verdict_m].sum(0) + 0.5
        prior_new[ALL_TRUE] = 0
        prior_new /= prior_new.sum()
        done = np.abs(f0_new - f0).max() < 1e-5
        f0, prior = f0_new, prior_new
        if done:
            break
    return f1, f0, q


def anchors_only(c, verdict_m, known, z_known):
    z = PATTERNS[z_known]
    f1 = np.stack([np.bincount(c[verdict_m, k], minlength=C) + 0.5 for k in range(K)]).astype(float)
    f0 = np.stack([np.bincount(c[known & (z[:, k] == 0), k], minlength=C) + 0.5 for k in range(K)]).astype(float)
    return f1 / f1.sum(1, keepdims=True), f0 / f0.sum(1, keepdims=True)


def weakest(c, f1, f0):
    lr = np.log(f1) - np.log(f0)
    return np.stack([lr[k][c[:, k]] for k in range(K)], 1).min(1) + 1e-6 * np.stack([lr[k][c[:, k]] for k in range(K)], 1).sum(1)


def additive(c, f1, f0):
    lr = np.log(f1) - np.log(f0)
    return np.stack([lr[k][c[:, k]] for k in range(K)], 1).sum(1)


out = {}
def add(name, **kw):
    out.setdefault(name, []).append(kw)

for r in range(runs):
    d = rng.uniform(LO, HI, size=(K, J))
    thr = d * rng.uniform(0.55, 0.85, size=(K, J))
    t1, t0 = true_tables(d, thr)
    pat, y, is_n = draw(rng, 1000, d, thr, shortcut=bool(shortcut))
    c = y.sum(2)
    vm = pat == ALL_TRUE
    if noise:  # some verdicts are arguable: labelled the other way
        flip = rng.random(len(vm)) < np.where(vm, noise, noise * vm.mean() / (1 - vm.mean()))
        vm = vm ^ flip
    pt, yt, nt = draw(rng, 60000, d, thr, shortcut=bool(shortcut))
    ct = yt.sum(2)

    def report(name, f1, f0):
        rec, pay, fpn = payoff_curve(weakest(ct, f1, f0), pt, nt)
        top = np.abs(np.log(f0[:, -1]) - np.log(t0[:, -1])).mean()  # error of the all-yes false rate, log scale
        add(name, rec=rec, pay=pay, top=top)

    report("true tables", t1, t0)
    rec, pay, fpn = payoff_curve(additive(ct, t1, t0), pt, nt)
    add("true tables, additive", rec=rec, pay=pay, top=0.0)
    none = np.zeros(len(vm), bool)
    f1, f0, q = em(c, vm, none, pat)
    report("verdicts only", f1, f0)
    # which fact is broken? accuracy of the posterior's best guess on non-M tickets with exactly one broken fact
    one = (~vm) & ((PATTERNS[pat] == 0).sum(1) == 1)
    guess = np.argmin(q @ PATTERNS, 1)
    add("blame, verdicts only", rec=(guess[one] == np.argmin(PATTERNS[pat[one]], 1)).mean(), pay=0, top=0)
    s = weakest(c, f1, f0)
    nonm = np.where(~vm)[0]
    for na in (40, 120):
        k1 = none.copy(); k1[rng.choice(nonm, na, replace=False)] = True
        k2 = none.copy(); k2[nonm[np.argsort(-s[nonm] + 1e-9 * rng.random(len(nonm)))][:na]] = True
        zk = pat.copy()
        if noise:  # a flipped M is answered "all facts hold": keep it out of the anchors' non-M patterns
            pass
        for nm, kk in (("random", k1), ("near line", k2)):
            f1a, f0a, qa = em(c, vm, kk, zk)
            report(f"verdicts + {na} fact answers, {nm}", f1a, f0a)
            guess = np.argmin(qa @ PATTERNS, 1)
            rest = one & ~kk
            add(f"blame, + {na} {nm}", rec=(guess[rest] == np.argmin(PATTERNS[pat[rest]], 1)).mean(), pay=0, top=0)
        report(f"{na} fact answers only, random", *anchors_only(c, vm, k1, zk))

for name, rows in out.items():
    a = {k: np.array([x[k] for x in rows]) for k in rows[0]}
    print(f"{name:44s} recall {a['rec'].mean():.3f} (10%: {np.quantile(a['rec'], .1):.3f})  payoff/1000 {a['pay'].mean():6.1f}  log-error of all-yes false rate {a['top'].mean():.2f}")
