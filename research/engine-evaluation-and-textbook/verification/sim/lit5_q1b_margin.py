#!/usr/bin/env python3
"""Q1b: NP-style margin. How far above 80% must the visible point be for the TRUE precision/recall to be
>= 80% with confidence 1-delta (exact one-sided Clopper-Pearson via binomial tails), and the chance that a
program sitting exactly at 80% on visible stays >= 80% on check (binomial approximation, no selection bias)."""
import math


def binom_sf(k, n, p):  # P(X >= k)
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))


def binom_cdf(k, n, p):
    return 1 - binom_sf(k + 1, n, p)


def cp_lower(x, n, delta):
    # largest p with P_p(X >= x) <= delta  -> lower confidence bound
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if binom_sf(x, n, mid) <= delta:
            lo = mid
        else:
            hi = mid
    return lo


if __name__ == "__main__":
    for delta in (0.1, 0.05):
        print("delta=%.2f" % delta)
        for n in (45, 97, 120):
            x = next(x for x in range(n + 1) if cp_lower(x, n, delta) >= 0.8)
            print("  precision: with %d predicted positives need TP >= %d (empirical %.3f) for lower bound >= 0.8" % (n, x, x / n))
        for npos in (96, 44):
            x = next(x for x in range(npos + 1) if cp_lower(x, npos, delta) >= 0.8)
            print("  recall: with N_pos=%d need TP >= %d (empirical %.3f)" % (npos, x, x / npos))
    # chance a true-80% program stays >= 80% on check
    print("If true precision = 0.80 and recall = 0.80 exactly, on check (N_pos=44):")
    tp_needed = math.ceil(0.8 * 44)
    pr = binom_sf(tp_needed, 44, 0.8)
    print("  P(recall_check >= 0.8) = P(Bin(44,0.8) >= %d) = %.3f" % (tp_needed, pr))
    # precision: given TP=t predicted positives n ~ t/0.8 ; approximate with n=44 predictions
    n = 44
    pp = binom_sf(math.ceil(0.8 * n), n, 0.8)
    print("  P(precision_check >= 0.8) with %d predicted positives = %.3f" % (n, pp))
    print("  joint (independent approx) = %.3f" % (pr * pp))
    print("Umbrella (Tong-Feng-Li) minimal held-out size for alpha=0.2 (1-precision analogue), delta=0.05: n >= log(delta)/log(1-alpha) = %.1f" % (
        math.log(0.05) / math.log(1 - 0.2)))
