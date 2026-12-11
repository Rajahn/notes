#!/usr/bin/env python3
"""Q2: worst-case adaptive bounds for the blind gate (judge --verdict-only), n=224 (44 pos / 180 neg).

(i)   transcript / description-length union bound (Dwork et al. 2015 NIPS Thm 9; Blum-Hardt 2015 proof idea)
(ii)  same with numeric answers
(iii) Thresholdout Theorem 25 of arXiv:1506.02629 plugged in
(iv)  SparseValidate (Thm 27) transcript counting, non-adaptive floor, free --max-gap channel
"""
import math
from fractions import Fraction
from scipy.stats import beta as beta_dist

DELTA = 0.05
Q = 12
LN2 = math.log(2)
# V8 on check: TP22 FP5 FN22 (from the postmortem); used as representative point estimates.
TP, FP, FN, N = 22, 5, 22, 224
METRICS = {
    'error (n=224)': (FP + FN, N),
    'precision (den=27)': (TP, TP + FP),
    'recall (den=44)': (TP, TP + FN),
}


def hoeffding(bits, m, delta=DELTA):
    """two-sided: P(|est-true|>eps) <= 2^bits * 2 exp(-2 m eps^2)  =>  eps = sqrt((bits ln2 + ln(2/delta))/(2m))."""
    return math.sqrt((bits * LN2 + math.log(2 / delta)) / (2 * m))


def clopper_pearson(k, m, alpha):
    lo = 0.0 if k == 0 else beta_dist.ppf(alpha / 2, k, m - k + 1)
    hi = 1.0 if k == m else beta_dist.isf(alpha / 2, k + 1, m - k)   # isf avoids 1-alpha/2 rounding to 1.0
    return lo, hi


def exact_halfwidth(bits, k, m, delta=DELTA):
    alpha = delta / (2 ** bits)
    lo, hi = clopper_pearson(k, m, alpha)
    p = k / m
    return max(p - lo, hi - p), (lo, hi)


def part_i_ii():
    rows = [('12 x 1 bit', Q * 1.0), ('12 x 3 bits', Q * 3.0),
            ('12 x log2(20)=4.32 bits (verdict 5-valued x cost bit x gap bit)', Q * math.log2(20)),
            ('12 x log2(225)=7.81 bits (one count per answer)', Q * math.log2(225)),
            ('12 x log2(45*181)=12.99 bits (candidate TP,FP)', Q * math.log2(45 * 181)),
            ('SparseValidate, at most 1 fail in 12: log2(13)=3.70 bits', math.log2(13)),
            ('SparseValidate, at most 2 fails in 12: log2(79)=6.30 bits', math.log2(79)),
            ('0 bits (single pre-registered question)', 0.0)]
    print('== (i)/(ii) worst-case deviation bound for the final selected candidate, delta=%.2f' % DELTA)
    print('representative point estimates: error %.4f, precision %.4f, recall %.4f'
          % ((FP + FN) / N, TP / (TP + FP), TP / (TP + FN)))
    for name, bits in rows:
        print('-- %s : total %.1f bits' % (name, bits))
        for metric, (k, m) in METRICS.items():
            h = hoeffding(bits, m)
            e, (lo, hi) = exact_halfwidth(bits, k, m)
            print('   %-20s Hoeffding +-%.3f | exact binomial (Clopper-Pearson at delta/2^bits) half-width %.3f '
                  '[%.3f, %.3f]' % (metric, h, e, lo, hi))


def sparse_validate():
    print('\n== SparseValidate counting (Thm 27): transcripts of 12 boolean answers with at most B ones (= fails)')
    for B in (0, 1, 2, 3, 4, 6, 12):
        count = sum(math.comb(Q, j) for j in range(min(Q, B) + 1))
        print('   B=%2d: %5d transcripts = %.2f bits' % (B, count, math.log2(count)))


def max_gap_channel():
    """--max-gap is not part of the question: re-asking with another G is free (judge.py docstring lines 13-17,
    ITERATION_DESIGN.md:647). Binary search over G reveals max(gap_p, gap_r) clipped at 0 exactly."""
    pv, rv = Fraction(41, 49), Fraction(41, 96)   # V8 visible precision / recall
    values = set()
    undefined = False
    for tp in range(0, 45):
        for fp in range(0, 181):
            r = Fraction(tp, 44)
            if tp + fp == 0:
                undefined = True
                continue
            p = Fraction(tp, tp + fp)
            values.add(max(pv - p, rv - r, Fraction(0)))
    count = len(values) + (1 if undefined else 0)
    print('\n== free --max-gap channel: distinct values of max(gap_p, gap_r, 0) over all (TP<=44, FP<=180): %d '
          '-> up to %.2f extra bits per paid question (recoverable with ~%d free re-asks)'
          % (count, math.log2(count), math.ceil(math.log2(count))))
    bits = Q * (math.log2(20) + math.log2(count))
    print('   12 paid questions x (4.32 + %.2f) bits = %.1f bits' % (math.log2(count), bits))
    for metric, (k, m) in METRICS.items():
        e, _ = exact_halfwidth(bits, k, m)
        print('   %-20s Hoeffding +-%.3f | exact half-width %.3f' % (metric, hoeffding(bits, m), e))


def thresholdout(n, tau, m, B, beta=DELTA):
    """Theorem 25 (arXiv:1506.02629): T=3tau/4, sigma=tau/(96 ln(4m/beta)); need n >= min(n0, n1) evaluated at
    (B, sigma, tau/8, beta/(2m)), with n0=max(2B/(sigma t), ln(6/b)/t^2), n1=80 sqrt(B ln(1/(t b)))/(t sigma)."""
    sigma = tau / (96 * math.log(4 * m / beta))
    t, b = tau / 8, beta / (2 * m)
    n0 = max(2 * B / (sigma * t), math.log(6 / b) / t ** 2)
    n1 = 80 * math.sqrt(B * math.log(1 / (t * b))) / (t * sigma)
    return {'sigma': sigma, 'T': 3 * tau / 4, 'n0': n0, 'n1': n1, 'n_req': min(n0, n1), 'ok': n >= min(n0, n1)}


def part_iii():
    print('\n== (iii) Thresholdout Theorem 25, beta=0.05')
    for m, B in ((12, 1), (12, 3), (12, 12)):
        for tau in (0.0227, 0.0909, 0.20, 0.50):
            r = thresholdout(224, tau, m, B)
            print('   m=%2d B=%2d tau=%.4f: sigma=%.6f (Lap scales: eta 4sigma=%.6f, xi sigma), T=%.4f, '
                  'n required=%.3g (n0=%.3g, n1=%.3g)' % (m, B, tau, r['sigma'], 4 * r['sigma'], r['T'],
                                                         r['n_req'], r['n0'], r['n1']))
        # smallest tau certified at n=224 and n=44 (bisection on tau in (0, 1])
        for n in (224, 44):
            lo, hi = 1e-4, 1.0
            if not thresholdout(n, hi, m, B)['ok']:
                print('   m=%2d B=%2d n=%3d: no tau <= 1 is certified (n required at tau=1: %.3g)'
                      % (m, B, n, thresholdout(n, 1.0, m, B)['n_req']))
                continue
            for _ in range(100):
                mid = (lo + hi) / 2
                if thresholdout(n, mid, m, B)['ok']:
                    hi = mid
                else:
                    lo = mid
            print('   m=%2d B=%2d n=%3d: smallest certified tau = %.3f' % (m, B, n, hi))


def part_iv():
    print('\n== (iv) floors without adaptivity')
    for metric, (k, m) in METRICS.items():
        lo, hi = clopper_pearson(k, m, DELTA)
        print('   one fixed question  %-20s 95%% Clopper-Pearson [%.3f, %.3f] (half-width ~%.3f); one case = %.4f'
              % (metric, lo, hi, (hi - lo) / 2, 1 / m))
        print('   12 fixed questions  %-20s Hoeffding +-%.3f (union over 12)'
              % (metric, math.sqrt(math.log(2 * Q / DELTA) / (2 * m))))


def russo_zou():
    """Expected bias bound |E[phi_T - mu_T]| <= sigma sqrt(2 I), I <= H(transcript) <= bits*ln2 nats;
    sigma = 1/(2 sqrt(m)) is a valid sub-Gaussian parameter for a mean of m [0,1] variables (Hoeffding's lemma)."""
    print('\n== Russo-Zou / Xu-Raginsky expected-bias bound sigma*sqrt(2*I), I <= bits*ln2')
    for bits in (12, 36, Q * math.log2(20), 0.5):
        out = []
        for metric, (k, m) in METRICS.items():
            out.append('%s %.3f' % (metric.split()[0], math.sqrt(2 * bits * LN2) / (2 * math.sqrt(m))))
        print('   %.1f bits: %s' % (bits, ' | '.join(out)))


if __name__ == '__main__':
    russo_zou()
    part_i_ii()
    sparse_validate()
    max_gap_channel()
    part_iii()
    part_iv()
