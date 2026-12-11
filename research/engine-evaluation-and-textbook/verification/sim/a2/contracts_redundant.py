"""Brute force: for a parent (TP,FP,FN) on check and every candidate (TP',FP') with the same positives,
if the point conditions necessary for CONTRACTS hold (one metric strictly lower, the other not higher;
objective.tolerance=0), is the 2:1 cost delta always > 0? (No unresolved/technical changes.)"""
from fractions import Fraction as F
def check(tp, fp, pos, neg):
    bad = []
    p0, r0 = F(tp, tp + fp), F(tp, pos)
    for t in range(pos + 1):
        for f in range(neg + 1):
            if t + f == 0:
                continue
            p, r = F(t, t + f), F(t, pos)
            contracts_possible = (p < p0 and r <= r0) or (r < r0 and p <= p0)
            dcost = 2 * (f - fp) + (tp - t)
            if contracts_possible and dcost <= 0:
                bad.append((t, f, dcost))
    return bad
for tp, fp in ((18, 4), (22, 5), (10, 5), (10, 6), (6, 4)):
    b = check(tp, fp, 44, 180)
    print('parent TP=%d FP=%d precision=%.3f : counterexamples=%d %s' % (tp, fp, tp / (tp + fp), len(b), b[:3]))
