"""E6(d): blind-query budget. k adoptions needed, each submission accepted with probability a; 1 query kept for delivery."""
from scipy.stats import nbinom
for cap in (12, 20):
    for k in (5, 8, 10):
        for a in (0.9, 0.8, 0.65):
            # failures before the k-th success must be <= cap-1-k
            p = nbinom.cdf(cap - 1 - k, k, a) if cap - 1 - k >= 0 else 0.0
            print('cap %2d  adoptions needed %2d  acceptance %.2f -> P(enough queries) = %.3f' % (cap, k, a, p))
