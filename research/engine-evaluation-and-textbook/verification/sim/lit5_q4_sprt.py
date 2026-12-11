#!/usr/bin/env python3
"""Q4: Wald SPRT on a branch's marginal precision, and the sampling bottleneck for rare hits."""
import math, random

q0, q1, alpha, beta = 2 / 3, 0.85, 0.1, 0.1
A, B = (1 - beta) / alpha, beta / (1 - alpha)
lA, lB = math.log(A), math.log(B)
zt, zf = math.log(q1 / q0), math.log((1 - q1) / (1 - q0))


def ez(q):
    return q * zt + (1 - q) * zf


def asn(q, L):
    return (L * lB + (1 - L) * lA) / ez(q)


def simulate(q, reps=200000, seed=1):
    rnd = random.Random(seed)
    n_tot = acc1 = 0
    for _ in range(reps):
        s = 0.0; n = 0
        while lB < s < lA:
            s += zt if rnd.random() < q else zf
            n += 1
        n_tot += n
        acc1 += s >= lA
    return n_tot / reps, acc1 / reps


def binom_cdf(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


def fixed_n(p0, p1, a, b):
    # one-sided exact binomial test: smallest n and critical c with P0(X>=c)<=a and P1(X<c)<=b
    for n in range(1, 400):
        for c in range(n + 1):
            if 1 - binom_cdf(c - 1, n, p0) <= a and binom_cdf(c - 1, n, p1) <= b:
                return n, c
    return None


if __name__ == "__main__":
    print("H0: q<=%.4f  H1: q>=%.2f  alpha=beta=%.1f" % (q0, q1, alpha))
    print("Wald thresholds: A=(1-b)/a=%.3f (ln %.4f), B=b/(1-a)=%.4f (ln %.4f)" % (A, lA, B, lB))
    print("LLR increment per hit: TP +%.4f, FP %.4f ; one FP cancels %.2f TPs" % (zt, zf, -zf / zt))
    print("TPs in a row needed to accept H1 from 0: %d ; FPs in a row to accept H0: %d" % (math.ceil(lA / zt), math.ceil(lB / zf)))
    print("E0[z]=%.4f  E1[z]=%.4f" % (ez(q0), ez(q1)))
    print("Wald ASN approx: E[N|H0] = %.2f hits ; E[N|H1] = %.2f hits" % (asn(q0, 1 - alpha), asn(q1, beta)))
    for q in (q0, q1):
        n, p = simulate(q)
        print("  simulated q=%.4f: E[N]=%.2f hits, P(accept H1)=%.4f" % (q, n, p))
    print("Fixed-sample exact binomial test with same alpha,beta:", "n=%d, reject H0 if TP>=%d" % fixed_n(q0, q1, alpha, beta))
    print("Pilot +2TP/0FP: LLR = %.3f vs ln A = %.3f (%.0f%% of the way)" % (2 * zt, lA, 100 * 2 * zt / lA))

    pi = 0.015
    print("\nBase rate pi=%.3f" % pi)
    print("P(zero hits in 48 random cases) = (1-pi)^48 = %.4f" % ((1 - pi) ** 48))
    print("E[hits in 48] = %.2f" % (48 * pi))
    n = 1
    while 1 - binom_cdf(2, n, pi) < 0.95:
        n += 1
    print("smallest n with P(>=3 hits) >= 0.95: n=%d (P=%.4f)" % (n, 1 - binom_cdf(2, n, pi)))
    n1 = 1
    while 1 - binom_cdf(0, n1, pi) < 0.95:
        n1 += 1
    print("smallest n with P(>=1 hit) >= 0.95: n=%d" % n1)
    for N, lab in [(450, "visible"), (224, "check"), (674, "visible+check")]:
        print("  expected hits in whole %s (N=%d): %.2f" % (lab, N, N * pi))
    for h in (asn(q0, 1 - alpha), asn(q1, beta)):
        print("  random cases needed for %.1f expected hits: %.0f" % (h, h / pi))
    print("\nCarrier-presence routing: route column flags a fraction s of cases, catching a fraction rho of hit-cases")
    N = 450
    for s, rho in [(0.05, 0.9), (0.10, 0.9), (0.15, 0.95), (0.10, 0.6)]:
        calls = s * N; hits = rho * pi * N
        print("  s=%.2f rho=%.2f: calls=%.0f, expected hits=%.2f, hit density in routed set=%.3f (x%.1f), calls per hit=%.1f vs random %.1f" % (
            s, rho, calls, hits, rho * pi / s, rho / s, calls / hits, 1 / pi))
    print("  (routing-column measurement is piggybacked on the wide panel: zero extra calls; otherwise add N calls once)")
    # probability a random 48 batch would stop the mechanism vs routed closure
    # each of N cases is a hit-case w.p. pi and, if so, routed w.p. rho (independent): P(no routed hit) = (1 - pi*rho)^N
    print("  P(routed closure sees 0 hits), N=450, rho=0.9: (1-pi*rho)^N = %.4f ; of which P(no hit-case exists at all) = (1-pi)^N = %.4f" % (
        (1 - pi * 0.9) ** N, (1 - pi) ** N))
    print("  compare: P(48 random cases see 0 hits) = %.4f" % ((1 - pi) ** 48))
    # Change-of-measure lower bound for one mechanism, using the relaxation d(x, 1-x) >= log(1/(2.4x)) (Kaufmann et al. 2016, eq. (3))
    def kl(a, b):
        return a * math.log(a / b) + (1 - a) * math.log((1 - a) / (1 - b))
    for a in (0.1, 0.05):
        k10, k01 = kl(0.85, 2 / 3), kl(2 / 3, 0.85)
        lb = math.log(1 / (2.4 * a))
        print("%s KL(.85||2/3)=%.4f lower bound hits=%.2f KL(2/3||.85)=%.4f LB under H0=%.2f" % (a, k10, lb / k10, k01, lb / k01))
