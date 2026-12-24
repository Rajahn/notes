"""Study 3: certifying sparse rules (blind re-implementation)."""
import numpy as np, sys, time, json
from math import erf, sqrt, log
NM, HITS, T = 14, 90., 20000
CHECK = np.array([1000, 2000, 5000, 10000, 20000])
LAM = np.arange(1, 20) * .0025                 # bet sizes .0025 ... .0475 (< 1/20 keeps wealth positive)
XV = np.array([1., -20., -2.])                 # payoff of M, N, U
LOGT = np.log1p(LAM[None, :] * XV[:, None])    # 3 x K
BANDS = [(0, .01), (.01, .02), (.02, .04), (.04, .08)]
CUT_A = .05
_phi = np.vectorize(lambda z: .5 * (1 + erf(z / sqrt(2))))
MU, SD = -1.6, .55

# quadrature over the latent log10 risk
_z = np.linspace(-6, 6, 2401); _w = np.exp(-_z ** 2 / 2); _w /= _w.sum()
E0 = np.clip(10 ** (MU + SD * _z), 1e-4, .5)

def region_weight(lo, hi, err):
    """P(estimated e in (lo,hi] | latent risk) on the grid"""
    if err == 0: return ((E0 > lo) & (E0 <= hi)).astype(float)
    # estimated e = clip(E0 * 10^N(0,err)); clipping never moves a value across the edges used here
    l0 = np.log10(E0)
    up = _phi((np.log10(hi) - l0) / err); dn = _phi((np.log10(lo) - l0) / err) if lo > 0 else 0.
    return up - dn
_RW = {}
def rw(err):
    if err not in _RW:
        _RW[err] = (region_weight(0, CUT_A, err), [region_weight(a, b, err) for a, b in BANDS])
    return _RW[err]

def region_value(b, err):
    """per hit of each mechanism: P(right & in region), E[payoff; in region], P(in region). returns dict A:(14,), B:(4,14)"""
    od = E0[None, :] / (1 - E0[None, :]) * np.exp(b)[:, None]; p = od / (1 + od)
    A, B = rw(err)
    f = lambda r: ((_w * r * (1 - p)).sum(1), (_w * r * (1 - 12 * p)).sum(1), np.full(len(b), (_w * r).sum()))
    return f(A), [f(r) for r in B]

def first_cross(x, times, alpha=.05):
    """x: outcome codes 0/1/2 in time order. returns ticket index when the mixture wealth first reaches 1/alpha"""
    if len(x) == 0: return np.inf
    L = np.cumsum(LOGT[x], 0); mx = L.max(1)
    lw = mx + np.log(np.exp(L - mx[:, None]).mean(1))
    h = np.flatnonzero(lw >= log(1 / alpha))
    return times[h[0]] if len(h) else np.inf

def world(rng, sd_b=.5, bad=None):
    r = np.exp(rng.normal(0, .7, NM)); r = HITS * r / r.sum()
    b = rng.normal(0, sd_b, NM)
    if bad is not None: b[rng.integers(NM)] = bad
    return r, b

def one(seed, sd_b=.5, bad=None, err=0., alpha=.05):
    rng = np.random.default_rng(seed)
    r, b = world(rng, sd_b, bad)
    t = np.flatnonzero(rng.random(T) < HITS / 1000) + 1          # ticket index of each hit
    mech = rng.choice(NM, size=len(t), p=r / r.sum())
    e0 = np.clip(10 ** rng.normal(MU, SD, len(t)), 1e-4, .5)
    od = e0 / (1 - e0) * np.exp(b[mech]); p = od / (1 + od)
    wrong = rng.random(len(t)) < p
    x = np.where(wrong, np.where(rng.random(len(t)) < .5, 1, 2), 0)
    e = e0 if err == 0 else np.clip(e0 * 10 ** rng.normal(0, err, len(t)), 1e-4, .5)
    A, B = region_value(b, err)
    # plan A
    inA = e <= CUT_A
    tA = np.array([first_cross(x[inA & (mech == i)], t[inA & (mech == i)], alpha) for i in range(NM)])
    # plan B
    band = np.full(len(t), -1)
    for k, (lo, hi) in enumerate(BANDS): band[(e > lo) & (e <= hi)] = k
    tB = np.array([first_cross(x[band == k], t[band == k], alpha) for k in range(4)])
    tBrel = np.maximum.accumulate(tB)
    out = dict(A=[], B=[], nullA=int((A[1] <= 0).sum()), b=b.tolist(), r=r.tolist())
    for c in CHECK:
        rel = tA <= c
        rev = int((inA & (t <= np.minimum(c, tA[mech]))).sum())
        M, net = (r * A[0])[rel].sum(), (r * A[1])[rel].sum()
        worst = (r * A[1])[rel].min() if rel.any() else np.nan
        wph = (A[1] / A[2])[rel].min() if rel.any() else np.nan
        out['A'].append([M, net, float(net < 0), worst, wph, rev, int(rel.sum()), int((rel & (A[1] <= 0)).sum())])
        relb = tBrel <= c
        ok = band >= 0
        rev = int((ok & (t <= np.minimum(c, tB[band]))).sum())
        if relb.any():
            K = int(relb.sum())
            m_i = r * sum(B[k][0] for k in range(K)); n_i = r * sum(B[k][1] for k in range(K)); q = sum(B[k][2] for k in range(K))
            worst, wph = n_i.min(), (n_i / (r * q)).min()
            bandneg = int(sum((r * B[k][1]).sum() <= 0 for k in range(K)))
            out['B'].append([m_i.sum(), n_i.sum(), float(n_i.sum() < 0), worst, wph, rev, K, bandneg])
        else: out['B'].append([0., 0., 0., np.nan, np.nan, rev, 0, 0])
    # value of releasing everything in scope, for reference
    out['fullA'] = [(r * A[0]).sum(), (r * A[1]).sum()]
    out['fullB'] = [[(r * B[k][0]).sum(), (r * B[k][1]).sum()] for k in range(4)]
    return out

def summary(R, title):
    ms = lambda a: (np.nanmean(a), np.nanstd(a, ddof=1) / max(np.sqrt((~np.isnan(a)).sum()), 1)) if (~np.isnan(a)).any() else (np.nan, np.nan)
    print('==', title, len(R), 'runs')
    fa = np.array([r['fullA'] for r in R]).mean(0); fb = np.array([r['fullB'] for r in R]).mean(0)
    print('   everything in scope: A M %.1f net %.1f ; B by band M %s net %s ; null mechanisms (e<=.05) per world %.2f' % (*fa, np.round(fb[:, 0], 1), np.round(fb[:, 1], 1), np.mean([r['nullA'] for r in R])))
    for pl in 'AB':
        V = np.array([r[pl] for r in R], float)
        for i, c in enumerate(CHECK):
            v = V[:, i]; M = ms(v[:, 0]); N = ms(v[:, 1]); any_ = v[:, 6] > 0
            w = ms(v[:, 3]); wp = ms(v[:, 4])
            print('  %s %6d  M/1k %5.2f±%.2f  net/1k %5.2f±%.2f  P(loss) %.4f  released %.2f (any %.2f)  worst net/1k %5.2f±%.2f  worst per hit %5.2f  P(worst<0) %.3f  min over runs worst %.1f  reviewed %5.0f  wrongly proven units/run %.3f' % (
                pl, c, *M, *N, v[:, 2].mean(), v[:, 6].mean(), any_.mean(), *w, wp[0], (v[:, 3] < 0).mean(), np.nanmin(v[:, 3]) if any_.any() else np.nan, v[:, 5].mean(), v[:, 7].mean()))

SET = dict(base={}, bad10=dict(bad=log(10)), sd1=dict(sd_b=1.0), sd15=dict(sd_b=1.5), noisy=dict(err=.5))
if __name__ == '__main__':
    name, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    t0 = time.time(); R = [one([303, s], **SET[name]) for s in range(a, b)]
    summary(R, name); print('time', round(time.time() - t0, 1))
