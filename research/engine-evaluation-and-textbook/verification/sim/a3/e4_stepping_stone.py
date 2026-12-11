"""E4: economics of PURIFY on a STEPPING_STONE: required rejection rate eta vs prior TP share q0 and retention sigma."""
from fractions import Fraction as F
import math
from scipy import stats

def eta_min(q0, sigma, p=0.8):
    # sigma*q0 / (sigma*q0 + (1-eta)(1-q0)) >= p  <=>  1-eta <= sigma*q0*(1-p)/(p*(1-q0))
    return max(0.0, 1 - sigma * q0 * (1 - p) / (p * (1 - q0)))

print('min FP-rejection eta needed to reach 80% marginal precision after AND-purification')
print('q0 \\ sigma ' + ' '.join('%6.2f' % s for s in (1.0, 0.9, 0.8, 0.7)))
for q0 in (0.40, 0.50, 0.625, 0.70, 0.75):
    print('%9.3f  ' % q0 + ' '.join('%6.3f' % eta_min(q0, s) for s in (1.0, 0.9, 0.8, 0.7)))

# surfaceResidue: +5 TP / +3 FP. Enumerate integer outcomes of a purifier on 8 hits.
print('\nsurfaceResidue (5 TP / 3 FP) integer outcomes after purification (kept TP, kept FP): precision, dL2 = 2FP - TP vs no module')
for kt in range(5, 2, -1):
    for kf in range(3, -1, -1):
        prec = kt / (kt + kf) if kt + kf else float('nan')
        print('  keep %d TP, %d FP -> precision %.3f %s  dL2=%+d' % (kt, kf, prec, 'PASS' if kt * 1 >= 4 * kf and kt else '    ', 2 * kf - kt))
print('  before purification: dL2 = 2*3-5 = %+d (P0 L2 72 -> 73, as reported)' % (2 * 3 - 5))

# Per-call economics. A purification run costs h calls (one per firing case).
print('\nexpected L2 reduction per purification call: sigma*q0 - 2*(1-eta)*(1-q0)  (vs. not adopting the stone)')
for q0, s, e in [(0.4, 0.9, 0.85), (0.4, 1.0, 0.833), (0.625, 0.9, 0.8), (0.625, 1.0, 0.667), (0.5, 0.9, 0.8)]:
    print('  q0=%.3f sigma=%.2f eta=%.3f -> %.3f L2 per call; module precision after = %.3f' % (
        q0, s, e, s * q0 - 2 * (1 - e) * (1 - q0), s * q0 / (s * q0 + (1 - e) * (1 - q0))))

# How uncertain is q0 itself on a small firing set? Clopper-Pearson 95% for 3/8, 5/8, 6/15.
print('\nClopper-Pearson 95% intervals for the observed stepping-stone precision')
for k, n in [(3, 8), (5, 8), (6, 15), (8, 20), (16, 40)]:
    lo = stats.beta.ppf(0.025, k, n - k + 1) if k else 0.0
    hi = stats.beta.ppf(0.975, k + 1, n - k) if k < n else 1.0
    print('  %2d/%2d = %.3f  CI [%.3f, %.3f]' % (k, n, k / n, lo, hi))

# eta itself is estimated from the stone's FPs: with 3 FP, eta in {0,1/3,2/3,1}; P(all 3 rejected | eta=0.85)
for eta in (0.7, 0.85, 0.95):
    print('  eta=%.2f: P(reject all 3 FP)=%.3f  P(reject >=2 of 3)=%.3f' % (eta, eta ** 3, eta ** 3 + 3 * eta ** 2 * (1 - eta)))
