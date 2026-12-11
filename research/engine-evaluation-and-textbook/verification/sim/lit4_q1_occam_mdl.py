#!/usr/bin/env python3
"""Q1: K (compressed bytes of reachable-description/1) as a prefix code length in Occam / MDL / PAC-Bayes bounds.

All numbers are computed, nothing is assumed beyond the inputs printed at the top.
"""
import math

DELTA = 0.05
N = 450                       # visible
K_BYTES = (4928, 4840)        # measured magnitudes of K
DK_BYTES = (88,)              # an edit description length relative to a fixed parent
LN2 = math.log(2)


def hoeffding_gap(bits, n, delta=DELTA, loss_range=1.0):
    """Occam (Blumer et al. 1987 / Langford 2005, Hoeffding form): err <= emp + range*sqrt((bits ln2 + ln(1/delta))/(2n))."""
    return loss_range * math.sqrt((bits * LN2 + math.log(1 / delta)) / (2 * n))


def kl(q, p):
    eps = 1e-15
    p = min(max(p, eps), 1 - eps)
    out = 0.0
    if q > 0:
        out += q * math.log(q / p)
    if q < 1:
        out += (1 - q) * math.log((1 - q) / (1 - p))
    return out


def kl_upper(q, c):
    """sup{p >= q : kl(q||p) <= c} by bisection (the Occam bound in relative-entropy / Chernoff form)."""
    lo, hi = q, 1.0
    if kl(q, 1 - 1e-12) <= c:
        return 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if kl(q, mid) <= c:
            lo = mid
        else:
            hi = mid
    return lo


def occam_kl(bits, n, emp, delta=DELTA):
    """Langford (2005) Occam in kl form: kl(emp||err) <= (bits ln2 + ln(1/delta))/n."""
    return kl_upper(emp, (bits * LN2 + math.log(1 / delta)) / n)


def maurer_pac_bayes(kl_nats, n, emp, delta=DELTA):
    """Maurer (2004): kl(emp||err) <= (KL(Q||P) + ln(2 sqrt(n)/delta))/n, for n >= 8."""
    return kl_upper(emp, (kl_nats + math.log(2 * math.sqrt(n) / delta)) / n)


def main():
    print('== Q1(i)  K as a prefix code, n=%d, delta=%.2f' % (N, DELTA))
    emp_p0 = (7 + 58) / N      # P0 visible FP7 FN58
    emp_v6 = (7 + 47) / N      # V6 visible FP7 FN47
    print('empirical 0-1 error on visible: P0 %.4f, V6 %.4f' % (emp_p0, emp_v6))
    for kb in K_BYTES + DK_BYTES:
        bits = 8 * kb
        nats = bits * LN2
        g = hoeffding_gap(bits, N)
        print('K=%5d B = %6d bits = %8.1f nats | Hoeffding-Occam gap = %.3f | kl-Occam upper(err) at emp=P0: %.4f, '
              'at emp=V6: %.4f | Maurer PAC-Bayes (point posterior) at P0: %.4f'
              % (kb, bits, nats, g, occam_kl(bits, N, emp_p0), occam_kl(bits, N, emp_v6),
                 maurer_pac_bayes(nats, N, emp_p0)))
    print('  cost L2=2FP+FN per case lies in [0,2]: the Hoeffding gap for L2/n doubles (range 2).')
    print('  e.g. K=4928B, L2 per case gap = %.2f' % hoeffding_gap(8 * 4928, N, loss_range=2))

    print('\n== Largest description (bits) for which the Hoeffding-Occam gap <= g at n=%d' % N)
    for g in (0.0577, 0.08, 0.10, 0.15, 0.20, 0.30):
        bits = (2 * N * g * g - math.log(1 / DELTA)) / LN2
        print('  g=%.4f -> max bits %.1f (= %.2f bytes)' % (g, bits, bits / 8))
    print('  zero-bit floor: sqrt(ln(1/delta)/(2n)) = %.4f' % hoeffding_gap(0, N))

    print('\n== Sample size needed for the Hoeffding-Occam gap <= 0.10')
    for kb in (4928, 88, 8, 1):
        bits = 8 * kb
        n_req = (bits * LN2 + math.log(1 / DELTA)) / (2 * 0.10 ** 2)
        print('  K=%4d B -> n >= %.0f' % (kb, n_req))

    print('\n== Q1(ii) relative description DeltaK vs whole K: bits per example (nats/n)')
    for kb in (4928, 88):
        print('  %4d B: %.3f nats per visible example' % (kb, 8 * kb * LN2 / N))

    print('\n== Q1(iii) Gibbs posterior over an epsilon-window: KL(Q||P) = -ln sum_{h in W} P(h) <= min_h K_h ln2')
    # illustration: window with w programs whose K equal the chosen K; uniform posterior over them.
    for w in (1, 2, 5, 20):
        print('  w=%2d equal-K programs: KL reduction ln(w) = %.2f nats = %.2f bits (vs 8*4840=%d bits)'
              % (w, math.log(w), math.log2(w), 8 * 4840))

    print('\n== Two-part MDL exchange rate: bits of an error code log2 C(n,k) per extra error at n=450')
    for k in (54, 65):
        per_error = math.log2(math.comb(N, k + 1)) - math.log2(math.comb(N, k))
        print('  k=%d errors: one more error costs %.2f bits; 1 byte of K = %.1f errors; 88 B = %.0f errors'
              % (k, per_error, 8 / per_error, 704 / per_error))


if __name__ == '__main__':
    main()
