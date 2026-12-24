"""Certify every sparse mechanism on its own, or certify bands of equal justification strength shared by all mechanisms. (synthetic)"""
import sys
import numpy as np

seed, runs, bad = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(seed)
R = 14
LAM = np.linspace(.004, .0485, 12)
GAIN = np.array([1.0, -20.0, -2.0])           # M, N, U
STEP = np.log1p(LAM[None] * GAIN[:, None])      # outcome x lambda
CUTS = np.array([0, .01, .02, .04, .08])       # estimated risk bands
MARKS = [1000, 2000, 5000, 10000, 20000]


def logmean(w):
    a = w.max(); return a + np.log(np.exp(w - a).mean())


class Test:
    """anytime-valid test that the mean payoff per hit is above zero"""
    def __init__(self): self.w = np.zeros(len(LAM)); self.n = 0; self.state = 0
    def see(self, o):
        if self.state: return
        self.w += STEP[o]; self.n += 1
        e = logmean(self.w)
        if e >= np.log(20): self.state = 1
        elif e < np.log(.02) or self.n >= 400: self.state = -1


res = {}
for _ in range(runs):
    rate = rng.lognormal(0, .7, R); rate = rate / rate.sum() * 90 / 1000          # hits per ticket
    bias = rng.normal(0, .5, R)
    if bad: bias[rng.integers(R)] = np.log(10)
    # a large reference population to score what has been released
    N = 60000
    def hits(n):
        g = rng.choice(R, n, p=rate / rate.sum())
        e = np.clip(10 ** rng.normal(-1.6, .55, n), 1e-4, .5)
        o = e / (1 - e) * np.exp(bias[g]); risk = o / (1 + o)
        u = rng.random(n)
        return g, e, np.where(u < risk / 2, 1, np.where(u < risk, 2, 0))
    G, E, O = hits(N); per = rate.sum() * 1000 / N
    own = [Test() for _ in range(R)]; band = [Test() for _ in range(len(CUTS) - 1)]
    seen = [[] for _ in range(len(CUTS) - 1)]
    t = 0; labels = {"own": 0, "band": 0}
    for mark in MARKS:
        g, e, o = hits(rng.poisson(rate.sum() * (mark - t))); t = mark
        b = np.searchsorted(CUTS, e, side="left") - 1
        for gi, ei, oi, bi in zip(g, e, o, b):
            if ei <= .05 and own[gi].state == 0: own[gi].see(oi); labels["own"] += 1
            if bi < len(band) and band[bi].state == 0:
                band[bi].see(oi); labels["band"] += 1; seen[bi].append((gi, oi))
        rel_own = np.array([x.state == 1 for x in own])[G] & (E <= .05)
        depth = 0
        while depth < len(band) and band[depth].state == 1: depth += 1
        rel_band = E <= CUTS[depth] if depth else np.zeros(N, bool)
        # guard: take a mechanism out when its share of bad hits is out of line with the band it sits in
        out = np.zeros(R, bool)
        if depth:
            allh = [np.array(seen[i]) for i in range(depth)]
            for r in range(R):
                exp = cnt = 0.0
                for h in allh:
                    share = (h[:, 1] != 0).mean(); exp += share * (h[:, 0] == r).sum(); cnt += ((h[:, 1] != 0) & (h[:, 0] == r)).sum()
                if cnt >= 2:
                    tail = 1 - sum(np.exp(-exp) * exp ** i / np.prod(np.arange(1, i + 1)) for i in range(int(cnt)))
                    out[r] = tail < .05
        rel_guard = rel_band & ~out[G]
        for tag, rel in (("each mechanism alone", rel_own), ("shared bands", rel_band), ("shared bands + guard", rel_guard)):
            x = O[rel]
            tp = (x == 0).sum() * per; pay = GAIN[x].sum() * per
            wm = min([GAIN[O[rel & (G == r)]].sum() * per for r in range(R)])
            res.setdefault((mark, tag), []).append((tp, pay, pay < 0, wm, labels["own" if tag.startswith("each") else "band"]))
for k in sorted(res):
    a = np.array(res[k], float).mean(0)
    print(f"bad={bad} tickets {k[0]:6d} {k[1]:22s} extra M per 1000 {a[0]:5.1f} (recall +{a[0]/2.9:4.1f} pts)  net {a[1]:5.1f}  P(net<0) {a[2]:.3f}  worst mechanism {a[3]:6.1f}  hits reviewed {a[4]:5.0f}")
