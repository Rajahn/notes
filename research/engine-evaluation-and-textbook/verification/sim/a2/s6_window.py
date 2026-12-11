"""S6: the risk window eps on visible. (1) sampling SD of L itself and of a paired difference;
(2) P(choose keeps the simpler program A) when B = A OR branch is truly better by Delta on visible.
choose (choose.py:235-238): window = {L <= Lmin + eps}; smallest K wins. With K_A < K_B, A is chosen iff
L_A - L_B <= eps, i.e. D = a_v - 2 b_v <= eps (D = observed visible gain of B). Exact binomial convolution."""
import numpy as np
from model import VIS, pmf, mech

# (1) SD of L for P0 on visible under iid resampling of the visible population
R, f = 38 / 96, 7 / 354
var_L = 96 * R * (1 - R) + 4 * 354 * f * (1 - f)
print('SD of L2=2FP+FN for P0 on a fresh 450-case visible draw: %.2f (FN part %.2f, 2FP part %.2f)' % (
    var_L ** .5, (96 * R * (1 - R)) ** .5, (4 * 354 * f * (1 - f)) ** .5))


def d_dist(rho, phi):
    av, pav = pmf(VIS['fn'], rho); bv, pbv = pmf(VIS['tn'], phi)
    D = (av[:, None] - 2 * bv[None, :]).ravel(); W = (pav[:, None] * pbv[None, :]).ravel()
    return D, W


print('\n(2) B = A OR branch; Delta = E[D] = true visible-cost advantage of B; SD(D) = paired noise.')
print('%-5s %-6s | %-7s %-6s | %-9s %-9s %-9s | %-6s %-6s' % ('q', 'dr', 'Delta', 'SD(D)', 'P(A|e=0)', 'P(A|e=1)', 'P(A|e=2)',
                                                            'e1/SD', 'e2/SD'))
for q in (0.6, 0.67, 0.75, 0.8, 0.9, 1.0):
    for dr in (0.02, 0.05, 0.09, 0.15):
        rho, phi = mech(q, dr)
        D, W = d_dist(rho, phi)
        mu = float((D * W).sum()); sd = float(((D - mu) ** 2 * W).sum()) ** .5
        pA = [float(W[D <= e].sum()) for e in (0, 1, 2)]
        print('%-5.2f %-6.2f | %-7.2f %-6.2f | %-9.3f %-9.3f %-9.3f | %-6.2f %-6.2f' % (q, dr, mu, sd, *pA, 1 / sd, 2 / sd))
print('When Delta>0 the entries are the probability of keeping the worse (simpler) program;')
print('when Delta<0 (q<2/3) 1-entry is the probability of switching to the worse (more complex) program.')
