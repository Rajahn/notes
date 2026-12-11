"""Q3 hand model: two-end discrete extraction + symbolic comparison vs end-to-end mismatch judge.
Y = 1[exists i in 1..k : a_i != b_i]. Order end a: structured spec, error e_a. Item end b: extractor
error e per attribute; a wrong reading is uniform over the other m-1 values; ends independent.
Closed forms are checked by Monte Carlo."""
import random, math

def per_attr(e_a, e_b, m):
    # q  = P(declare mismatch | truly equal)      (false-mismatch per attribute)
    # r  = P(declare match    | truly different)  (missed mismatch per attribute)
    both_wrong_collide = e_a * e_b / (m - 1)
    q = 1 - ((1 - e_a) * (1 - e_b) + both_wrong_collide)
    # truly different a != b: read equal iff a_hat == b_hat
    r = (1 - e_a) * e_b / (m - 1) + e_a * (1 - e_b) / (m - 1) + e_a * e_b * (m - 2) / (m - 1) ** 2
    return q, r

def decomposed(k, e, m, e_a=0.0):
    q, r = per_attr(e_a, e, m)
    fpr = 1 - (1 - q) ** k                 # negative case: all k equal
    fnr = r * (1 - q) ** (k - 1)           # positive case: exactly one attribute differs
    return fpr, fnr

def mc(k, e, m, e_a=0.0, n=200000, seed=7):
    rnd = random.Random(seed)
    def read(v, err):
        if rnd.random() < err:
            return rnd.choice([u for u in range(m) if u != v])
        return v
    fp = fn = 0
    for _ in range(n):
        a = [rnd.randrange(m) for _ in range(k)]
        # negative
        b = list(a)
        fp += any(read(a[i], e_a) != read(b[i], e) for i in range(k))
        # positive: one attribute differs
        b2 = list(a); j = rnd.randrange(k); b2[j] = rnd.choice([u for u in range(m) if u != a[j]])
        fn += not any(read(a[i], e_a) != read(b2[i], e) for i in range(k))
    return fp / n, fn / n

def cost(fpr, fnr, pi, wfp=2, wfn=1):  # expected L2 per case
    return wfp * (1 - pi) * fpr + wfn * pi * fnr

def precision(fpr, tpr, pi):
    return pi * tpr / (pi * tpr + (1 - pi) * fpr)

print("== closed form vs Monte Carlo (e_a=0) ==")
for k, e, m in [(1, .05, 8), (3, .05, 8), (5, .03, 8), (3, .10, 4)]:
    cf = decomposed(k, e, m); sim = mc(k, e, m)
    print(f"k={k} e={e} m={m}: closed FPR={cf[0]:.4f} FNR={cf[1]:.4f} | MC FPR={sim[0]:.4f} FNR={sim[1]:.4f}")

print("\n== FPR/FNR of decomposition vs k, e (m=8, e_a=0) ==")
print("k \\ e   " + "  ".join(f"{e:>14}" for e in (.01, .03, .05, .10)))
for k in (1, 2, 3, 5, 8):
    row = []
    for e in (.01, .03, .05, .10):
        f, g = decomposed(k, e, 8); row.append(f"{f:.3f}/{g:.4f}")
    print(f"k={k}    " + "  ".join(f"{x:>14}" for x in row))

print("\n== when is decomposition better? (L2 = 2FP+FN, prevalence pi of mismatch among in-scope cases) ==")
# break-even per-attribute error e* such that cost_dec(e*) = cost_e2e(f', g')
def e_star(k, m, pi, f2, g2):
    target = cost(f2, g2, pi)
    lo, hi = 0.0, 0.5
    if cost(*decomposed(k, lo, m), pi) > target: return 0.0
    if cost(*decomposed(k, hi, m), pi) < target: return hi
    for _ in range(60):
        mid = (lo + hi) / 2
        if cost(*decomposed(k, mid, m), pi) < target: lo = mid
        else: hi = mid
    return lo
for pi in (0.213, 0.05, 0.015):
    for (f2, g2) in [(0.05, 0.30), (0.10, 0.30), (0.02, 0.50)]:
        es = [e_star(k, 8, pi, f2, g2) for k in (1, 3, 5)]
        print(f"pi={pi:<5} e2e FPR={f2:.2f} FNR={g2:.2f}:  e* (k=1,3,5) = " + ", ".join(f"{x:.4f}" for x in es))

print("\n== precision floor for a sparse module: need precision >= 0.80 ==")
for pi in (0.213, 0.05, 0.015):
    # with TPR ~ 1, precision>=0.8  <=>  FPR <= pi/(4(1-pi))
    fmax = pi / (4 * (1 - pi))
    for k in (1, 3, 5):
        emax = 1 - (1 - fmax) ** (1 / k)     # e_a = 0
        print(f"pi={pi:<5} k={k}: module FPR must be <= {fmax:.4f}; per-attribute e <= {emax:.5f}")

print("\n== abstention (unknown) when carrier not visible: coverage c caps recall ==")
for c in (1.0, 0.6, 0.3):
    f, g = decomposed(3, 0.01, 8)
    print(f"coverage c={c}: module recall <= c*(1-FNR) = {c*(1-g):.3f}; FPR on negatives = c*FPR = {c*f:.4f}")

print("\n== symmetric end-to-end error e' (FPR=FNR=e'): exact e* vs approx e'*(1+pi/(2(1-pi)))/k ==")
for pi in (0.213, 0.015):
    for ep in (0.05, 0.10, 0.20):
        for k in (1, 3, 5):
            ex = e_star(k, 8, pi, ep, ep); ap = ep * (1 + pi / (2 * (1 - pi))) / k
            print(f"pi={pi:<5} e'={ep:<4} k={k}: exact e*={ex:.4f}  approx={ap:.4f}")
