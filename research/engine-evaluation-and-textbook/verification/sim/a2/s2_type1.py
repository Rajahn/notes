"""S2: probability that an overfitted / null candidate passes (exact enumeration).
(a) winner's curse: the agent proposes m independent null branches and submits the one with the best visible
    cost improvement D = a_v - 2 b_v among those that choose would accept (a_v >= 3, D > eps). Check is independent.
(b) narrow text patch: visible a_v = k, b_v = 0 by construction; on check a_c = 0, b_c ~ Bin(176, phi)."""
import numpy as np
from scipy.stats import binom
from model import VIS, CHK, pmf, gap_ok, mech_fire

EPS, MS = 1, 3


def check_pass_given_visible(rho, phi, av, bv):
    ac, pac = pmf(CHK['fn'], rho)
    bc, pbc = pmf(CHK['tn'], phi)
    AC, BC = np.meshgrid(ac, bc, indexing='ij')
    P = pac[:, None] * pbc[None, :]
    ok = ((2 * BC - AC) <= 0) & ~((AC == 0) & (BC >= 4))
    return float((P * (ok & gap_ok(av, bv, AC, BC))).sum()), float((P * ok).sum())


def best_of_m(rho, phi, m):
    av, pav = pmf(VIS['fn'], rho)
    bv, pbv = pmf(VIS['tn'], phi)
    AV, BV = np.meshgrid(av, bv, indexing='ij')
    P = pav[:, None] * pbv[None, :]
    D = AV - 2 * BV
    passer = (AV >= MS) & (D > EPS)
    p_pass1 = float(P[passer].sum())
    p_any = 1 - (1 - p_pass1) ** m
    # selected among passers: max of D; G(d)=P(S<=d) with S=-inf for non-passers
    ds = np.unique(D[passer])
    sel = np.zeros_like(P)
    for d in ds:
        G = (1 - p_pass1) + float(P[passer & (D <= d)].sum())
        Gm = (1 - p_pass1) + float(P[passer & (D < d)].sum())
        pmax = G ** m - Gm ** m
        cell = passer & (D == d)
        sel[cell] = P[cell] / P[cell].sum() * pmax
    # judge on check (independent of visible except through the gap)
    jp, jc = 0.0, 0.0
    idx = np.argwhere(sel > 1e-15)
    for i, j in idx:
        full, cost_only = check_pass_given_visible(rho, phi, AV[i, j], BV[i, j])
        jp += sel[i, j] * full
        jc += sel[i, j] * cost_only
    exp_vis_D = float((sel * D).sum()) / p_any if p_any else float('nan')
    return p_pass1, p_any, jp, jc, exp_vis_D


print('S2(a) winner\'s curse, eps=1, min-support 3. n_fire = expected firings on visible P0-negatives (405 cases).')
print('%-5s %-6s %-4s | %-8s %-8s %-9s | %-8s %-8s %-8s | %-9s %-9s' % (
    'q', 'nfire', 'm', 'P(1 ok)', 'P(any)', 'E[Dvis]', 'Jpass|s', 'Jcost|s', 'ADOPT', 'trueDL224', 'trueDLvis'))
for q in (0.2, 0.5):
    for nf in (4, 10, 25):
        rho, phi = mech_fire(q, nf)
        for m in (5, 20, 100):
            p1, pany, jp, jc, ed = best_of_m(rho, phi, m)
            jps = jp / pany if pany else float('nan')
            jcs = jc / pany if pany else float('nan')
            print('%-5.2f %-6d %-4d | %-8.4f %-8.4f %-9.2f | %-8.3f %-8.3f %-8.4f | %-9.2f %-9.2f' % (
                q, nf, m, p1, pany, ed, jps, jcs, jp, 2 * CHK['tn'] * phi - CHK['fn'] * rho,
                2 * VIS['tn'] * phi - VIS['fn'] * rho))
        print()
print('P(1 ok)=one null candidate accepted by choose; P(any)=best of m accepted; E[Dvis]=visible cost gain of the')
print('submitted one; Jpass|s=judge pass given submitted; Jcost|s=same without the gap condition; ADOPT=P(any)*Jpass|s;')
print('trueDL224 = expected true cost change on a 224-case check-sized population (positive = worse).')

print('\nS2(b) narrow text patch: visible +k TP, 0 FP; zero true recall gain; check FP rate phi on P0-TN.')
print('%-3s %-7s | %-9s %-9s %-9s %-9s | %-10s' % ('k', 'phi', 'P(bc=0)', 'gap_ok', 'JUDGE', 'CHOOSE', 'trueDL224'))
for k in (3, 5, 8, 11):
    for phi in (0.0, 0.005, 0.01, 0.02):
        full, cost_only = check_pass_given_visible(0.0, phi, k, 0)
        choose_ok = k >= MS and k > EPS
        print('%-3d %-7.3f | %-9.4f %-9s %-9.4f %-9s | %-10.2f' % (
            k, phi, binom.pmf(0, CHK['tn'], phi), bool(gap_ok(k, 0, 0, 0)), full, choose_ok, 2 * CHK['tn'] * phi))
