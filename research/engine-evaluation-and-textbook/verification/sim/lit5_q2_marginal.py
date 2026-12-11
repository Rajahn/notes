#!/usr/bin/env python3
"""Q2: cost weights vs precision floor; how many 67%-80% OR branches P0 can absorb; FP budget to reach double 80%."""
from fractions import Fraction as F
import math

P = F(4, 5)


def slack(tp, fp, p=P):
    """(1-p)*TP - p*FP : >= 0 iff precision >= p.  For p=0.8 it is 0.2*TP - 0.8*FP."""
    return (1 - p) * tp - p * fp


def absorb(tp, fp, q, p=P):
    """Max total new TP a (real) with new FP b = a(1-q)/q keeping precision >= p, for q < p."""
    s = slack(tp, fp, p)
    return s * q / (p - q)


def run(label, tp, fp, npos):
    fn = npos - tp
    print("== %s: TP=%d FP=%d FN=%d N_pos=%d  precision=%.4f recall=%.4f L2=%d" % (
        label, tp, fp, fn, npos, tp / (tp + fp), tp / npos, 2 * fp + fn))
    s = slack(tp, fp)
    print("  precision slack 0.2*TP-0.8*FP = %s ; false_positives_allowed = floor(TP/4)-FP = %d" % (s, tp // 4 - fp))
    for q in [F(2, 3), F(7, 10), F(3, 4), F(39, 50)]:
        a = absorb(tp, fp, q)
        cap = " (capped: precision floor never binds before all N_pos are found)" if tp + a > npos else ""
        a = min(a, npos - tp)
        print("  branches with marginal precision q=%s (%.3f): absorbable new TP <= %.2f, new FP <= %.2f -> TP_final %.2f, recall %.4f; dL2 per TP = %+.3f%s" % (
            q, float(q), float(a), float(a * (1 - q) / q), float(tp + a), float((tp + a) / npos), float(2 * (1 - q) / q - 1), cap))
    # concrete integer example: k branches of 3 TP / 1 FP (75%)
    k = 0
    while tp + 3 * (k + 1) <= npos and (tp + 3 * (k + 1)) / (tp + fp + 4 * (k + 1)) >= 0.8 - 1e-12:
        k += 1
    print("  integer example: k branches of 3TP/1FP (q=0.75, each dL2=-1): k_max=%d -> TP=%d FP=%d precision=%.4f recall=%.4f L2=%d" % (
        k, tp + 3 * k, fp + k, (tp + 3 * k) / (tp + fp + 4 * k), (tp + 3 * k) / npos, 2 * (fp + k) + npos - tp - 3 * k))
    k2 = k + 5
    if tp + 3 * k2 <= npos:
      print("    ... adding 5 more such branches still lowers L2 to %d but precision falls to %.4f" % (
        2 * (fp + k2) + npos - tp - 3 * k2, (tp + 3 * k2) / (tp + fp + 4 * k2)))
    # reverse: reach recall >= 0.8 and precision >= 0.8 by adding only (no FP removal)
    need = math.ceil(F(4, 5) * npos)
    print("  target TP >= ceil(0.8*%d) = %d ; FP_total <= floor(TP/4)" % (npos, need))
    best = None
    rows = []
    for t in range(need, npos + 1):
        fpmax = t // 4
        newfp = fpmax - fp
        newtp = t - tp
        if newfp < 0:
            rows.append((t, newtp, newfp, None))
            continue
        q = F(newtp, newtp + newfp)
        rows.append((t, newtp, newfp, q))
        if best is None or q < best[3]:
            best = (t, newtp, newfp, q)
    for t, a, b, q in rows[:6] + rows[-2:]:
        print("    TP_final=%d: new TP=%d, new FP<=%d, min average marginal precision=%s" % (
            t, a, b, "n/a" if q is None else "%s=%.4f" % (q, float(q))))
    print("  lowest required average marginal precision over TP_final: TP_final=%d, %d new TP / <=%d new FP -> %.4f" % (
        best[0], best[1], best[2], float(best[3])))
    # with r FPs removed from the parent by purification
    for r in [2, 4]:
        if r <= fp:
            t = need
            newfp = t // 4 - (fp - r)
            print("    if PURIFY first removes %d parent FP: at TP_final=%d new FP <= %d -> min marginal precision %.4f" % (
                r, t, newfp, (t - tp) / (t - tp + newfp)))
    print()


if __name__ == "__main__":
    print("Branch with net a TP, b FP lowers L = w_FP*FP + w_FN*FN  iff  w_FN*a > w_FP*b  iff  a/(a+b) > w_FP/(w_FP+w_FN)")
    for w in [(1, 1), (2, 1), (3, 1), (4, 1), (9, 1)]:
        print("  w_FP:w_FN = %d:%d -> marginal precision threshold %s = %.4f" % (w[0], w[1], F(w[0], sum(w)), w[0] / sum(w)))
    print("  precision floor p <-> cost ratio p/(1-p): p=0.8 -> 4:1\n")
    run("P0 visible", 38, 7, 96)
    run("P0 check", 18, 4, 44)
    run("V6 visible (reference)", 49, 7, 96)
    run("V8 visible", 41, 8, 96)
