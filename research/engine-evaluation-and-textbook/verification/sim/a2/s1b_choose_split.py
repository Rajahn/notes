"""Split of the visible-stage (choose) rejection into min-support (a_v<3) and risk window (a_v>=3 but a_v-2b_v<=eps)."""
import numpy as np
from model import VIS, pmf, mech
print('%-5s %-6s | %-10s %-12s %-12s | %-12s' % ('q', 'dr', 'P(a_v<3)', 'P(win,e=1)', 'P(win,e=2)', 'P(win,e=0)'))
for q in (0.75, 0.8, 0.9, 1.0):
    for dr in (0.015, 0.02, 0.05, 0.09):
        rho, phi = mech(q, dr)
        av, pav = pmf(VIS['fn'], rho); bv, pbv = pmf(VIS['tn'], phi)
        A, B = np.meshgrid(av, bv, indexing='ij'); P = pav[:, None] * pbv[None, :]
        s = lambda m: float(P[m].sum())
        print('%-5.2f %-6.3f | %-10.3f %-12.3f %-12.3f | %-12.3f' % (q, dr, s(A < 3), s((A >= 3) & (A - 2 * B <= 1)),
                                                                  s((A >= 3) & (A - 2 * B <= 2)), s((A >= 3) & (A - 2 * B <= 0))))
