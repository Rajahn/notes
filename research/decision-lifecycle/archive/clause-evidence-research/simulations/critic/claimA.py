"""Red team, claim A: is 'weakest fact beats adding' due to the weakest-fact idea, or to the baseline / tie-break / gate / oracle tables?"""
import sys
import numpy as np
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'round-3'))
import world
from world import *

def pattern_prior_g(K_, p_m, n_false, weight):
    w = np.array(weight, float); P = np.array([[(i >> k) & 1 for k in range(K_)] for i in range(2 ** K_)])
    p = np.zeros(2 ** K_); p[-1] = p_m
    for idx, z in enumerate(P):
        miss = np.where(z == 0)[0]
        if len(miss) == 0: continue
        sets = [i for i, q in enumerate(P) if (q == 0).sum() == len(miss)]
        tot = sum(np.prod(w[P[i] == 0]) for i in sets)
        p[idx] = (1 - p_m) * n_false[len(miss) - 1] * np.prod(w[miss]) / tot
    return P, p / p.sum()

def draw_g(rng, n, d, thr, P, p, rho=0.4, rho_case=0.08, pn_hi=.8, pn_lo=.3):
    K_, J_ = d.shape
    pat = rng.choice(len(p), size=n, p=p); z = P[pat]
    case = rng.standard_normal((n, 1, 1)); fam = rng.standard_normal((n, K_, 1)); own = rng.standard_normal((n, K_, J_))
    x = d[None] * z[:, :, None] + np.sqrt(rho_case) * case + np.sqrt(rho) * fam + np.sqrt(1 - rho - rho_case) * own
    y = (x > thr[None]).astype(int)
    isn = (rng.random(n) < np.where(z[:, 1] == 0, pn_hi, pn_lo)) & (pat != len(p) - 1)
    return pat, y, isn

def curve(score, m, isn):
    o = np.argsort(-score, kind="stable"); s = score[o]; mm = m[o]
    g = np.where(mm, 1., np.where(isn[o], -20., -2.)); c = np.cumsum(g); tp = np.cumsum(mm)
    last = np.r_[s[1:] != s[:-1], True]; c = np.where(last, c, -np.inf); i = int(np.argmax(c))
    if c[i] <= 0: return 0., 0.
    return tp[i] / m.sum(), c[i] / len(s) * 1000

def logit_fit(A, t, lam=1.0, it=25):
    A = np.c_[np.ones(len(A)), A]; b = np.zeros(A.shape[1]); R = np.eye(A.shape[1]) * lam; R[0, 0] = 1e-6
    for _ in range(it):
        p = 1 / (1 + np.exp(-np.clip(A @ b, -30, 30)))
        b = b + np.linalg.solve((A * (p * (1 - p) + 1e-9)[:, None]).T @ A + R, A.T @ (t - p) - R @ b)
    return b

def main(tag, seed, runs, K_=3, J_=4, p_m=.29, n_false=(.6, .3, .1), weight=(.35, .45, .2), rho_case=.08, rho=.4, lo=1.8, hi=2.8):
    rng = np.random.default_rng(seed); P, p = pattern_prior_g(K_, p_m, n_false, weight); AT = 2 ** K_ - 1; C = J_ + 1
    out = {}
    def add(n, v): out.setdefault(n, []).append(v)
    for _ in range(runs):
        d = rng.uniform(lo, hi, (K_, J_)); thr = d * rng.uniform(.55, .85, (K_, J_))
        pat, y, _ = draw_g(np.random.default_rng(12345), 300000, d, thr, P, p, rho, rho_case); z = P[pat]; c = y.sum(2)
        f1 = np.stack([np.bincount(c[z[:, k] == 1, k], minlength=C) for k in range(K_)]) + 1e-3
        f0 = np.stack([np.bincount(c[z[:, k] == 0, k], minlength=C) for k in range(K_)]) + 1e-3
        f1 = f1 / f1.sum(1, keepdims=True); f0 = f0 / f0.sum(1, keepdims=True)
        lr = np.log(f1) - np.log(f0)
        pt, yt, nt = draw_g(rng, 60000, d, thr, P, p, rho, rho_case); ct = yt.sum(2); m = pt == AT
        L = np.stack([lr[k][ct[:, k]] for k in range(K_)], 1)
        add("a weakest + 1e-6*sum tie-break (as in code)", curve(L.min(1) + 1e-6 * L.sum(1), m, nt))
        add("b weakest, no additive tie-break", curve(L.min(1), m, nt))
        add("c plain sum (their baseline)", curve(L.sum(1), m, nt))
        # posterior with the pattern prior
        rho1 = np.array([p[AT ^ (1 << k)] for k in range(K_)]) / p[AT]
        add("d weakest with prior of each fact + tie-break", curve((L - np.log(rho1)[None]).min(1) + 1e-6 * L.sum(1), m, nt))
        post = np.full(len(L), -np.inf)
        for i in range(2 ** K_ - 1):
            post = np.logaddexp(post, np.log(p[i] / p[AT] + 1e-300) - (L * (P[i] == 0)[None]).sum(1))
        add("e full posterior with pattern prior (best)", curve(-post, m, nt))
        for g in (2, 3):
            ok = (ct >= g).all(1)
            add(f"f gate every fact >= {g}/{J_}, then SUM", curve(np.where(ok, L.sum(1), -1e9), m, nt))
            add(f"g gate every fact >= {g}/{J_}, then WEAKEST", curve(np.where(ok, L.min(1) + 1e-6 * L.sum(1), -1e9), m, nt))
        # learned additive: logistic on per-fact tables, 1000 labels
        a, yy, _n = draw_g(rng, 1000, d, thr, P, p, rho, rho_case); cc = yy.sum(2); t = (a == AT).astype(float)
        oh = lambda q: np.concatenate([(q == v) for v in range(1, C)], 1).astype(float)
        b = logit_fit(oh(cc), t); add("h logistic on fact counts (additive), 1000 labels", curve(b[0] + oh(ct) @ b[1:], m, nt))
    print("==", tag)
    for n in sorted(out):
        a = np.array(out[n]); print(f"  {n:52s} recall {a[:,0].mean():.3f}  payoff/1000 {a[:,1].mean():6.1f}")

if __name__ == "__main__":
    which = sys.argv[1]; runs = int(sys.argv[2])
    if which == "base": main("base world of the claim (K=3, J=4)", 1, runs)
    if which == "joint": main("non-M tickets usually break several facts together (.2/.3/.5)", 1, runs, n_false=(.2, .3, .5))
    if which == "case": main("strong shared ticket effect (rho_case .3)", 1, runs, rho_case=.3, rho=.3)
    if which == "uneven": main("one fact causes most failures (weights .8/.15/.05)", 1, runs, weight=(.8, .15, .05))
    if which == "k5": main("five facts per clause", 1, runs, K_=5, n_false=(.6, .25, .1, .03, .02), weight=(.3, .25, .2, .15, .1))
    if which == "strong": main("two strong facts, one weak", 1, runs)
