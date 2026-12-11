"""S4b: information limit. Neyman-Pearson (likelihood-ratio) ROC between a good and a bad OR-branch of the same
size, using only the check increment (a_c, b_c), or check + honest visible increment (a_v+a_c, b_v+b_c are not
sufficient in general, so the full 4-tuple likelihood is used). Randomised tests interpolate the ROC."""
import numpy as np
from model import VIS, CHK, pmf, mech


def lik(rho, phi, use_visible):
    ns = [(CHK['fn'], rho), (CHK['tn'], phi)] + ([(VIS['fn'], rho), (VIS['tn'], phi)] if use_visible else [])
    return ns


def roc(good, bad, use_visible):
    (rg, pg), (rb, pb) = mech(*good), mech(*bad)
    # common support
    dims = [CHK['fn'], CHK['tn']] + ([VIS['fn'], VIS['tn']] if use_visible else [])
    from scipy.stats import binom
    caps = [27, 40] + ([59, 60] if use_visible else [])
    grids = np.meshgrid(*[np.arange(c) for c in caps], indexing='ij')
    def P(r, f):
        p = np.ones_like(grids[0], float)
        for g, n, pr in zip(grids, dims, [r, f, r, f][:len(dims)]):
            p = p * binom.pmf(g, n, pr)
        return p
    Pg, Pb = P(rg, pg).ravel(), P(rb, pb).ravel()
    lr = np.where(Pb > 0, Pg / np.maximum(Pb, 1e-300), np.inf)
    o = np.argsort(-lr)
    tpr, fpr = np.cumsum(Pg[o]), np.cumsum(Pb[o])
    out = {}
    for alpha in (0.05, 0.1, 0.2, 0.26):
        i = np.searchsorted(fpr, alpha)
        out[alpha] = float(np.interp(alpha, fpr, tpr))
    return out


pairs = [((0.8, 0.05), (0.5, 0.05)), ((0.8, 0.05), (0.6, 0.05)), ((0.9, 0.02), (0.5, 0.02)),
         ((0.75, 0.09), (0.6, 0.09)), ((1.0, 0.05), (0.5, 0.05))]
print('max power at type-I alpha (likelihood-ratio test, randomised), good vs bad of the same dr')
for good, bad in pairs:
    for vis in (False, True):
        r = roc(good, bad, vis)
        print('good q=%.2f dr=%.2f vs bad q=%.2f | %-13s | ' % (good[0], good[1], bad[0], 'check+visible' if vis else 'check only') +
              '  '.join('a=%.2f: %.3f' % (a, p) for a, p in r.items()))
