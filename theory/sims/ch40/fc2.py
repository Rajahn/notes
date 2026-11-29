"""Uniform sampling with adaptive stopping (same radius) -- vectorised over runs."""
import numpy as np, math
rng = np.random.default_rng(41)
mu = np.array([0.90, 0.80, 0.75, 0.70, 0.60]); K = 5; delta = 0.05
R = 2000; T = 40000
def c(u): return np.sqrt(np.log(4 * K * u ** 2 / delta) / (2 * u))
t = np.arange(1, T + 1); r = c(t)[None, :]
taus=[]; errs=[]; oks=[]
for ch in range(R//100):
    X = rng.random((100, T, K)) < mu
    S = np.cumsum(X, axis=1, dtype=np.int32)
    m = (S / t[None, :, None]).astype(np.float32)
    srt = np.sort(m, axis=2)
    stop = srt[:, :, -1] - r > srt[:, :, -2] + r
    first = np.argmax(stop, axis=1); oks.append(stop.any(axis=1))
    taus.append(first+1); errs.append(np.argmax(m[np.arange(100), first], axis=1)!=0)
tau=np.concatenate(taus); ok=np.concatenate(oks)
print("all stopped", ok.all(), "mean rounds", tau.mean(), "mean total", K * tau.mean(), "median", K * np.median(tau), "p10 p90", K*np.percentile(tau,[10,90]))
print("err", np.concatenate(errs).mean())
