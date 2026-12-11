"""E6(e): chance that a 12-target pilot drawn from residual FN contains no case of a sparse mechanism."""
from scipy.stats import hypergeom
R = 55   # V8 visible FN
for K in (3, 5, 7, 10):
    print('residual FN %d, mechanism cases among them %d, 12 targets drawn at random -> P(no mechanism case)=%.3f' % (
        R, K, hypergeom(R, K, 12).pmf(0)))
