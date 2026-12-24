"""Red team, claim D: band.py with its assumptions made adjustable, plus the missing baseline (one pooled test, no bands)."""
import sys, argparse
import numpy as np
ap = argparse.ArgumentParser()
ap.add_argument("--seed", type=int, default=1); ap.add_argument("--runs", type=int, default=100)
ap.add_argument("--bias", type=float, default=.5)       # mechanism-level log-odds error of the believed risk
ap.add_argument("--common", type=float, default=0.)     # log-odds error shared by all mechanisms (a shared fact is misjudged)
ap.add_argument("--ticket", type=float, default=0.)     # ticket-level log-odds noise between strength and true risk
ap.add_argument("--bad", type=int, default=0); ap.add_argument("--badlog", type=float, default=np.log(10))
ap.add_argument("--biggest", type=int, default=0)       # 1: the bad mechanism is the most frequent one
ap.add_argument("--med", type=float, default=-1.6); ap.add_argument("--sd", type=float, default=.55)  # log10 risk of the reservoir
ap.add_argument("--noise", type=float, default=0.)      # share of true-M hits that the reviewer calls non-M (half N, half U)
ap.add_argument("--hits", type=float, default=90.)
ap.add_argument("--marks", type=str, default="2000,5000,10000,20000")
ap.add_argument("--tag", type=str, default="")
a = ap.parse_args(); rng = np.random.default_rng(a.seed)
R = 14; LAM = np.linspace(.004, .0485, 12); GAIN = np.array([1., -20., -2.]); STEP = np.log1p(LAM[None] * GAIN[:, None])
CUTS = np.array([0, .01, .02, .04, .08]); MARKS = [int(x) for x in a.marks.split(",")]
def logmean(w): m = w.max(); return m + np.log(np.exp(w - m).mean())
class Test:
    def __init__(s): s.w = np.zeros(len(LAM)); s.n = 0; s.state = 0
    def see(s, o):
        if s.state: return
        s.w += STEP[o]; s.n += 1; e = logmean(s.w)
        if e >= np.log(20): s.state = 1
        elif e < np.log(.02) or s.n >= 400: s.state = -1
res = {}; pool_stat = []
for _ in range(a.runs):
    rate = rng.lognormal(0, .7, R); rate = rate / rate.sum() * a.hits / 1000
    bias = rng.normal(0, a.bias, R) + (rng.normal(0, a.common) if a.common else 0)
    if a.bad:
        i = int(np.argmax(rate)) if a.biggest else rng.integers(R); bias[i] = a.badlog
    def hits(n):
        g = rng.choice(R, n, p=rate / rate.sum()); e = np.clip(10 ** rng.normal(a.med, a.sd, n), 1e-4, .5)
        o = e / (1 - e) * np.exp(bias[g] + (a.ticket * rng.normal(size=n) if a.ticket else 0)); risk = o / (1 + o); u = rng.random(n)
        return g, e, np.where(u < risk / 2, 1, np.where(u < risk, 2, 0))
    N = 40000; G, E, O = hits(N); per = rate.sum() * 1000 / N; pool_stat.append(((O == 0).mean(), (O == 0).sum() * per / 2.9))
    def seen_label(o):
        flip = (o == 0) & (rng.random(len(o)) < a.noise); return np.where(flip, np.where(rng.random(len(o)) < .5, 1, 2), o)
    own = [Test() for _ in range(R)]; band = [Test() for _ in range(4)]; pooled = {c: Test() for c in (.02, .04, .08)}
    t = 0; lab = {"own": 0, "band": 0, .02: 0, .04: 0, .08: 0}; seen = [[] for _ in range(4)]
    for mark in MARKS:
        g, e, o = hits(rng.poisson(rate.sum() * (mark - t))); t = mark; b = np.searchsorted(CUTS, e, side="left") - 1; ol = seen_label(o)
        for gi, ei, oi, bi in zip(g, e, ol, b):
            if ei <= .05 and own[gi].state == 0: own[gi].see(oi); lab["own"] += 1
            if bi < 4 and band[bi].state == 0: band[bi].see(oi); lab["band"] += 1; seen[bi].append((gi, oi))
            for c in pooled:
                if ei <= c and pooled[c].state == 0: pooled[c].see(oi); lab[c] += 1
        depth = 0
        while depth < 4 and band[depth].state == 1: depth += 1
        rel = {"1 each mechanism alone": (np.array([x.state == 1 for x in own])[G] & (E <= .05), lab["own"]),
               "2 shared bands": (E <= CUTS[depth] if depth else np.zeros(N, bool), lab["band"])}
        for j, c in enumerate(pooled): rel[f"{3+j} one pooled test, strength<= {c}"] = (E <= c if pooled[c].state == 1 else np.zeros(N, bool), lab[c])
        out = np.zeros(R, bool)
        if depth:
            allh = [np.array(seen[i]) for i in range(depth)]
            for r in range(R):
                ex = cnt = 0.
                for h in allh: ex += (h[:, 1] != 0).mean() * (h[:, 0] == r).sum(); cnt += ((h[:, 1] != 0) & (h[:, 0] == r)).sum()
                if cnt >= 2: out[r] = 1 - sum(np.exp(-ex) * ex ** i / np.prod(np.arange(1, i + 1)) for i in range(int(cnt))) < .05
        rel["6 shared bands + guard"] = (rel["2 shared bands"][0] & ~out[G], lab["band"])
        for k, (r_, l) in rel.items():
            x = O[r_]; wm = min([GAIN[O[r_ & (G == q)]].sum() * per for q in range(R)])
            caught = np.nan
            if a.bad and depth and k.startswith("6"): caught = float(out[i])
            res.setdefault((mark, k), []).append(((x == 0).sum() * per / 2.9, GAIN[x].sum() * per, l, wm, r_.any(), caught, out.sum() if k.startswith("6") else np.nan))
ps = np.array(pool_stat); print(f"## {a.tag}  [assumed reservoir: {ps[:,0].mean():.1%} of hits are true M = {ps[:,1].mean():.1f} recall points]")
for k in sorted(res):
    v = np.array(res[k], float)
    print(f"  {k[0]:6d} {k[1]:34s} +{v[:,0].mean():4.1f} pts  net {v[:,1].mean():6.1f}  released in {v[:,4].mean():.2f}  reviewed {v[:,2].mean():4.0f}  worst mech {v[:,3].mean():6.2f}" + (f"  bad one caught {np.nanmean(v[:,5]):.2f}" if a.bad and k[1].startswith("6") else ""))
