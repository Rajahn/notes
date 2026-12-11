#!/usr/bin/env python3
"""Q4: winner's curse when the best of m zero-effect candidates is picked on visible (96 positives).

Model A (independent candidates): each candidate's visible recall ~ Bin(96, r)/96 independently, true recall r for all.
         Optimism = E[max_j R_j] - r.  Approximation sigma*sqrt(2 ln m) (Russo-Zou bound with I = ln m) and the
         exact expected maximum of m standard normals.
Model B (similar candidates, paired): each candidate differs from the common parent on D positives whose direction
         is a fair coin (zero true effect). Optimism of the selected candidate's recall *gain* over the parent =
         E[max_j (F_j - H_j)]/96, sigma = sqrt(D)/96.
"""
import math
import numpy as np
from scipy import integrate, stats

RNG = np.random.default_rng(7)
NPOS = 96
R = 38 / 96            # P0 visible recall
REPS = 20000


def expected_max_normal(m):
    f = lambda x: x * m * stats.norm.pdf(x) * stats.norm.cdf(x) ** (m - 1)
    return integrate.quad(f, -12, 12)[0]


def main():
    sigma = math.sqrt(R * (1 - R) / NPOS)
    print('== Model A: independent candidates, true recall r=%.4f, sigma=sqrt(r(1-r)/96)=%.4f' % (R, sigma))
    print('   m | simulated E[max]-r | sigma*E[max of m N(0,1)] | sigma*sqrt(2 ln m) | in positives (sim)')
    for m in (10, 50, 200):
        draws = RNG.binomial(NPOS, R, size=(REPS, m)).max(axis=1) / NPOS
        sim = draws.mean() - R
        print('  %3d | %18.4f | %24.4f | %18.4f | %6.2f'
              % (m, sim, sigma * expected_max_normal(m), sigma * math.sqrt(2 * math.log(m)), sim * NPOS))
    print('\n== Model B: candidates = parent + D coin-flip changes on positives (zero true effect)')
    print('   D | m | simulated E[max gain] (pp) | sqrt(D)/96*E[maxN] (pp) | sqrt(D)/96*sqrt(2 ln m) (pp) | positives')
    for d in (4, 8, 16):
        for m in (10, 50, 200):
            f = RNG.binomial(d, 0.5, size=(REPS, m))
            gain = (2 * f - d).max(axis=1) / NPOS
            s = math.sqrt(d) / NPOS
            print('  %2d |%4d | %26.2f | %23.2f | %28.2f | %5.2f'
                  % (d, m, 100 * gain.mean(), 100 * s * expected_max_normal(m),
                     100 * s * math.sqrt(2 * math.log(m)), gain.mean() * NPOS))
    print('\n== Model A in cost units: L2 = 2FP + FN on visible (96 pos, 354 neg), FP rate 7/354 for all candidates')
    fpr = 7 / 354
    for m in (10, 50, 200):
        fn = RNG.binomial(NPOS, 1 - R, size=(REPS, m))
        fp = RNG.binomial(354, fpr, size=(REPS, m))
        L = 2 * fp + fn
        exp_L = 2 * 354 * fpr + NPOS * (1 - R)
        print('   m=%3d: E[L] = %.1f, E[min_j L_j] = %.1f, optimism %.1f cost units' % (m, exp_L, L.min(axis=1).mean(),
                                                                                     exp_L - L.min(axis=1).mean()))


if __name__ == '__main__':
    main()
