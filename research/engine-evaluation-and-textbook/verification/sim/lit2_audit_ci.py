"""Exact Clopper-Pearson intervals for concept-fidelity audits (localSoil: 4 of 11 hit positives were other causes),
and how many label-blind audit samples are needed to bound an impurity rate."""
from math import comb

def binom_cdf(k, n, p):
    return sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k + 1))

def cp(k, n, alpha=0.05):
    def solve(f, lo=0.0, hi=1.0):
        for _ in range(100):
            mid = (lo + hi) / 2
            if f(mid): hi = mid
            else: lo = mid
        return (lo + hi) / 2
    lower = 0.0 if k == 0 else solve(lambda p: 1 - binom_cdf(k - 1, n, p) >= alpha / 2)
    upper = 1.0 if k == n else solve(lambda p: binom_cdf(k, n, p) <= alpha / 2)
    return lower, upper

print("localSoil impurity 4/11: point %.3f, 95%% CP CI = [%.3f, %.3f]" % ((4/11,) + cp(4, 11)))
for n in (5, 8, 15, 30):
    lo, hi = cp(0, n)
    print(f"0 impure in {n} audited hits -> 95% upper bound on impurity {hi:.3f}")
