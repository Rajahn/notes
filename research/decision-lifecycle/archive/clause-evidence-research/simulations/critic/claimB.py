"""Red team, claim B: how much of '94% of broken facts named' is learned from verdicts? What happens near the line?"""
import sys
import numpy as np
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'round-3'))
from world import *
from remap_fn import em, counts, best_owner, score
J = 4
seed, runs = int(sys.argv[1]), int(sys.argv[2])
rng = np.random.default_rng(seed)
out = {}
def add(n, v): out.setdefault(n, []).append(v)
for _ in range(runs):
    d = rng.uniform(1.8, 2.8, (K, J)); thr = d * rng.uniform(.55, .85, (K, J))
    pat, y, isn = draw(rng, 1000, d, thr); c = y.sum(2); vm = pat == ALL_TRUE; none = np.zeros(1000, bool)
    f1, f0, q = em(c, 5, vm, none, pat)
    # a large new population so that the slices are measured precisely; posterior of a non-M ticket under the learned tables
    pt, yt, nt = draw(rng, 60000, d, thr); ct = yt.sum(2); vt = pt == ALL_TRUE
    one = (~vt) & ((PATTERNS[pt] == 0).sum(1) == 1); truth = np.argmin(PATTERNS[pt], 1)
    lr = np.log(f1) - np.log(f0); L = np.stack([lr[k][ct[:, k]] for k in range(K)], 1)
    prior = q[~vm].sum(0) + .5; prior[ALL_TRUE] = 0; prior /= prior.sum()
    ll = np.log(prior + 1e-300)[None].repeat(len(ct), 0)
    for k in range(K): ll += np.where(PATTERNS[:, k][None] == 1, np.log(f1[k][ct[:, k]])[:, None], np.log(f0[k][ct[:, k]])[:, None])
    w = np.exp(ll - ll.max(1, keepdims=True)); w /= w.sum(1, keepdims=True); pz = w @ PATTERNS
    g_em = np.argmin(pz, 1); g_raw = np.argmin(ct + 1e-6 * rng.random(ct.shape), 1)
    s = score(ct, f1, f0)
    for nm, g in (("learned from 1000 verdicts (EM)", g_em), ("NO learning: fact with the fewest yes answers", g_raw)):
        add(f"all non-M with one broken fact | {nm}", (g == truth)[one].mean())
        # tickets that matter: non-M tickets that score like M tickets
        for tag, lo in (("top 5% of non-M by strength", .95), ("top 1% of non-M by strength", .99)):
            cut = np.quantile(s[~vt], lo); hi = one & (s >= cut)
            if hi.sum() > 30: add(f"{tag} | {nm}", (g == truth)[hi].mean())
    hi = one & (s >= np.quantile(s[~vt], .99)); 
    add("top 1% | always guess the most common broken fact there", np.bincount(truth[hi], minlength=K).max() / max(1, hi.sum()))
    add("top 5% | always guess the most common broken fact there", (lambda h: np.bincount(truth[h], minlength=K).max() / max(1, h.sum()))(one & (s >= np.quantile(s[~vt], .95))))
for n in sorted(out): print(f"{n:88s} {np.mean(out[n]):.3f}")
