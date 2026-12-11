#!/usr/bin/env python3
"""Extras for the node cards: Wilson vs Clopper-Pearson, Hoeffding / empirical-Bernstein / kl-Chernoff one-sided
upper bounds, on the V8 check counts (TP22 FP5 FN22 of 224)."""
import math
from scipy.stats import beta, norm

DELTA = 0.05


def wilson(k, n, alpha=DELTA):
    z = norm.isf(alpha / 2)
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def cp(k, n, alpha=DELTA):
    return (0.0 if k == 0 else beta.ppf(alpha / 2, k, n - k + 1),
            1.0 if k == n else beta.isf(alpha / 2, k + 1, n - k))


def kl(q, p):
    p = min(max(p, 1e-15), 1 - 1e-15)
    a = q * math.log(q / p) if q > 0 else 0.0
    b = (1 - q) * math.log((1 - q) / (1 - p)) if q < 1 else 0.0
    return a + b


def kl_up(q, c):
    lo, hi = q, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if kl(q, mid) <= c else (lo, mid)
    return lo


def main():
    print('== two-sided 95% intervals')
    for name, k, n in (('recall 22/44', 22, 44), ('precision 22/27', 22, 27), ('error 27/224', 27, 224),
                       ('recall P0 check 18/44', 18, 44), ('recall V6 check 26/44', 26, 44)):
        w, c = wilson(k, n), cp(k, n)
        print('  %-24s Wilson [%.3f, %.3f]  Clopper-Pearson [%.3f, %.3f]' % (name, w[0], w[1], c[0], c[1]))
    print('\n== one-sided 95% upper bound on the true error, emp = 27/224, n = 224')
    n, k = 224, 27
    q = k / n
    hoeff = q + math.sqrt(math.log(1 / DELTA) / (2 * n))
    # Maurer-Pontil empirical Bernstein: mean + sqrt(2 V ln(2/d)/n) + 7 ln(2/d)/(3(n-1)), V = sample variance
    v = q * (1 - q) * n / (n - 1)
    ebern = q + math.sqrt(2 * v * math.log(2 / DELTA) / n) + 7 * math.log(2 / DELTA) / (3 * (n - 1))
    klb = kl_up(q, math.log(1 / DELTA) / n)
    print('  Hoeffding %.4f | empirical Bernstein (Maurer-Pontil 2009) %.4f | kl-Chernoff %.4f | exact CP one-sided %.4f'
          % (hoeff, ebern, klb, beta.isf(DELTA, k + 1, n - k)))
    print('\n== precision as ratio: conditional on m predicted positives, TP ~ Bin(m, precision)')
    for m in (27, 31):
        print('  m=%d: one case moves precision by %.4f' % (m, 1 / m))
    print('  threshold 0.80: with m=27 predicted positives, need TP >= %d (TP/m >= .8)' % math.ceil(0.8 * 27))
    lo = beta.ppf(DELTA, 22, 27 - 22 + 1)
    print('  one-sided 95%% lower bound for 22/27: %.3f (so "precision >= 0.80" is not certified)' % lo)
    print('  smallest TP out of 27 whose one-sided 95%% lower CP bound >= 0.80: %s'
          % next((t for t in range(1, 28) if beta.ppf(DELTA, t, 27 - t + 1) >= 0.80), 'none'))
    print('  smallest TP out of 44 positives with one-sided 95%% lower CP bound on recall >= 0.80: %s'
          % next((t for t in range(1, 45) if beta.ppf(DELTA, t, 44 - t + 1) >= 0.80), 'none'))


if __name__ == '__main__':
    main()
