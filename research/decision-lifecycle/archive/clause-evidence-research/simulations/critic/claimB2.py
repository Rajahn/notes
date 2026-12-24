"""Red team, claim B part 2: the wrong question is NOT one of the formula's facts (e.g. 'is there a visible anomaly' instead of 'is it torn through'),
or all observers of a fact are fooled together on a small subgroup (lace read as holes)."""
import sys
import numpy as np
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'round-3'))
from world import *
from remap_fn import em, counts, best_owner, score
J = 4
seed, runs = int(sys.argv[1]), int(sys.argv[2])
rng = np.random.default_rng(seed)

def draw2(rng, n, d, thr, kind):
    pat = rng.choice(2 ** K, size=n, p=pattern_prior()); z = PATTERNS[pat]
    sig = np.repeat(z[:, :, None], J, axis=2).astype(float)
    if kind == "inside":  sig[:, 1, 1:] = z[:, [0]]                         # the world of the claim
    if kind == "outside":                                                 # a question outside the formula, correlated with fact 2
        q = np.where(z[:, 1] == 1, rng.random(n) < .95, rng.random(n) < .5).astype(float); sig[:, 1, 1:] = q[:, None]
    if kind == "subgroup":                                                # 8% of tickets with fact 2 false look like fact 2 true to every observer
        fool = (z[:, 1] == 0) & (rng.random(n) < .08); sig[fool, 1, :] = 1.0
    x = d[None] * sig + np.sqrt(.08) * rng.standard_normal((n, 1, 1)) + np.sqrt(.4) * rng.standard_normal((n, K, 1)) + np.sqrt(.52) * rng.standard_normal((n, K, J))
    y = (x > thr[None]).astype(int)
    isn = (rng.random(n) < np.where(z[:, 1] == 0, .8, .3)) & (pat != ALL_TRUE)
    return pat, y, isn

out = {}
def add(n, *v): out.setdefault(n, []).append(v)
for _ in range(runs):
    d = rng.uniform(1.8, 2.8, (K, J)); thr = d * rng.uniform(.55, .85, (K, J))
    for kind in ("none", "inside", "outside", "subgroup"):
        pat, y, isn = draw2(rng, 1000, d, thr, kind); pt, yt, nt = draw2(rng, 30000, d, thr, kind)
        vm = pat == ALL_TRUE; nonm = np.where(~vm)[0]; own0 = np.arange(K)[:, None].repeat(J, 1); none = np.zeros(1000, bool)
        one = (~vm) & ((PATTERNS[pat] == 0).sum(1) == 1)
        def run(tag, owner, known):
            c, ct = counts(y, owner), counts(yt, owner); C = max(c.max(), ct.max()) + 1
            f1, f0, q = em(c, C, vm, known, pat); rec, pay, _ = payoff_curve(score(ct, f1, f0), pt, nt)
            rest = one & ~known
            add((kind, tag), rec, pay, (np.argmin(q @ PATTERNS, 1)[rest] == np.argmin(PATTERNS[pat[rest]], 1)).mean())
        run("0 verdicts only", own0, none)
        for na in (20, 40):
            kn = none.copy(); kn[rng.choice(nonm, na, replace=False)] = True; ow = best_owner(y, pat, vm, kn)
            bad = np.zeros((K, J), bool)
            if kind in ("inside", "outside"): bad[1, 1:] = True
            add((kind, f"{na} fully answered tickets: swapped observers flagged"), (ow[bad] != own0[bad]).mean() if bad.any() else np.nan, 0, (ow != own0)[~bad].mean())
            run(f"{na} fully answered tickets, reassign", ow, kn)
for k in sorted(out):
    a = np.array(out[k], float); print(f"{k[0]:9s} {k[1]:58s} {np.nanmean(a[:,0]):.3f}  payoff/1000 {a[:,1].mean():6.1f}  blame {a[:,2].mean():.3f}")
