"""How much recall can one physical fact reach when the threshold itself must be proven on few labels?
World: each reading alone TPR 60%, FPR 15% on look-alikes; errors correlate rin inside a source, rout between sources.
Labels: L facts, one third true. Half of them fit an integer score per source, half set the threshold:
the lowest cut whose 95% upper bound on the false rate is <= budget. Then judged on 150k fresh cases per class."""
import numpy as np, sys
from math import comb
from statistics import NormalDist
nd = NormalDist(); rng = np.random.default_rng(int(sys.argv[1])); BIG = 150_000
def ub(k, n):
    lo, hi = 0., 1.
    for _ in range(40):
        m = (lo+hi)/2
        lo, hi = (m, hi) if sum(comb(n, i)*m**i*(1-m)**(n-i) for i in range(k+1)) > .05 else (lo, m)
    return hi
def counts(n, fams, ri, ro, rate):
    z = nd.inv_cdf(rate); g = rng.standard_normal(n); out = []
    for size in fams:
        f = rng.standard_normal(n); c = np.zeros(n, np.int16)
        for _ in range(size): c += (np.sqrt(ro)*g + np.sqrt(max(ri-ro, 0))*f + np.sqrt(1-ri)*rng.standard_normal(n) < z)
        out.append(c)
    return out
def fit(p, q, size):
    a = np.array([((p == c).sum()+.5) for c in range(size+1)], float); b = np.array([((q == c).sum()+.5) for c in range(size+1)], float)
    s = np.maximum.accumulate(np.round(np.log2((a/a.sum())/(b/b.sum()))).astype(int)); return s - s[0]
def total(cs, tabs): return sum(t[c] for c, t in zip(cs, tabs))
def sample(n, fams, ri, ro, pos, ref):
    """Supporting counts plus an optional refuter: vetoes 60% of look-alikes and 3% of true facts, correlated ro with the rest."""
    z = nd.inv_cdf(.60 if pos else .15); g = rng.standard_normal(n); out = []
    for size in fams:
        f = rng.standard_normal(n); c = np.zeros(n, np.int16)
        for _ in range(size): c += (np.sqrt(ro)*g + np.sqrt(max(ri-ro, 0))*f + np.sqrt(1-ri)*rng.standard_normal(n) < z)
        out.append(c)
    # g low = looks more like a defect to every source, so it also makes a veto less likely
    v = (-np.sqrt(ro)*g + np.sqrt(1-ro)*rng.standard_normal(n) < nd.inv_cdf(.03 if pos else .60)) if ref else np.zeros(n, bool)
    return out, v
def trial(fams, ri, ro, L, ref, big, reps=50):
    (bn, vn), (bp, vp) = big; T, F, none = [], [], 0
    for _ in range(reps):
        P, N = L//3, L - L//3
        (p, _), (q, vq) = sample(P, fams, ri, ro, True, ref), sample(N, fams, ri, ro, False, ref); h, g = P//2, N//2
        tabs = [fit(a[:h], b[:g], s) for a, b, s in zip(p, q, fams)]
        cal = np.where(vq[g:], -1, total([b[g:] for b in q], tabs)); allowed = max([k for k in range(0, 40) if ub(k, len(cal)) <= .018], default=-1)
        if allowed < 0: none += 1; T.append(0); F.append(0); continue
        cut = next(k for k in range(0, int(sum(t[-1] for t in tabs))+2) if (cal >= k).sum() <= allowed)
        T.append(((total(bp, tabs) >= cut) & ~vp).mean()); F.append(((total(bn, tabs) >= cut) & ~vn).mean())
    return np.mean(T), np.quantile(T, .1), np.mean(np.array(F) > .018), none/reps
worlds = {'13 prompts, same base    ': ([13], .6, 0), '5 sources x3, between .1 ': ([3]*5, .6, .1), '5 sources x3, between .3 ': ([3]*5, .6, .3), '3 sources x3, between .1 ': ([3]*3, .6, .1)}
for name, (fams, ri, ro) in worlds.items():
    for ref in (False, True):
        big = sample(BIG, fams, ri, ro, False, ref), sample(BIG, fams, ri, ro, True, ref); row = []
        for L in (600, 1200, 2400):
            t, lo, over, none = trial(fams, ri, ro, L, ref, big); row.append(f'L={L}: TPR {t:.0%} (worst tenth {lo:.0%}), over budget {over:.0%}')
        print(name, 'with refuter' if ref else 'no refuter  ', ' | '.join(row), flush=True)
