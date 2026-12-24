"""In iterate5.py, how many of the proposals labelled 'misleading' (and 'helpful') really lower / raise the payoff at the best line?"""
import sys
import numpy as np
sys.argv = ["x", "--runs", "0", "--which", "4"]
exec(__import__("pathlib").Path(__file__).with_name("iterF.py").read_text().split("NAMES = [")[0])
rng = np.random.default_rng(5)
for lo, hi, lab in ((1.9, 2.5, "start as in iterate5"), (2.5, 3.0, "mature start")):
    for bigtrap in (.08, .12, .2):
        dl = []; dg = []
        for _ in range(120):
            m, z, isn, e = world(rng); d = rng.uniform(lo, hi, K); tr = np.zeros(N, bool)
            L = np.stack([col(z[:, k], e[:, k], d[k], tr) for k in range(K)], 1); p = potential(L.min(1)[big], m[big], isn[big])
            k = rng.integers(K); e2 = .8 * e[:, k] + .6 * rng.standard_normal(N)
            for kind, store in (("trap", dl), ("good", dg)):
                dd = rng.uniform(.3, .8) if kind == "trap" else rng.uniform(.15, .5); share = rng.uniform(.4, 1.) * bigtrap if kind == "trap" else 0.
                L2 = L.copy(); L2[:, k] = col(z[:, k], e2, min(d[k] + dd, 3.2), rng.random(N) < share); q = potential(L2.min(1)[big], m[big], isn[big])
                store.append((q[0] - p[0], q[1] - p[1]))
        a, b = np.array(dl), np.array(dg)
        print(f"{lab:22s} bigtrap {bigtrap:.2f}: 'misleading' really harmful {np.mean(a[:,0]<0):.2f}, mean change payoff {a[:,0].mean():+6.1f} recall {a[:,1].mean():+.3f} | 'helpful' change payoff {b[:,0].mean():+6.1f} recall {b[:,1].mean():+.3f}, harmful {np.mean(b[:,0]<0):.2f}")
