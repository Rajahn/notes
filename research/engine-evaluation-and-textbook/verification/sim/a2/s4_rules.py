"""S4: compare acceptance rules on the same scenarios (exact enumeration; check-stage only, i.e. given submission).
Rules on the check increment (a = rescued, b = new FP) and, for (v), the visible increment as well:
 (i)   current: 2b - a <= 0 (cost_check.not_worse) and gaps <= 0.10 [verdict implied]
 (ii)  tolerance: 2b - a <= 1 (and gaps)
 (iiiA) exact one-sided sign test / McNemar p0=1/2 on discordant pairs: P(X>=a | n=a+b, 1/2) <= 0.2 (n=0 fails)
 (iiiB) cost-weighted binomial test p0=2/3: P(X>=a | n, 2/3) <= 0.2 (n=0 fails)
 (iv)  integer rule: a - b >= 1 and b <= 1
 (v)   pooled Beta(1+A,1+B) with A=a_v+a_c, B=b_v+b_c: P(q>2/3) >= 0.8
 (vi)  check-only Beta(1+a,1+b): P(q>2/3) >= 0.5 (n=0 -> prior 1/3, fails)
Scenarios: honest OR-branches (visible drawn from the same model), narrow patches (visible a=4,b=0 fixed),
and best-of-20 null branches (visible = winner's-curse selected, see s2_type1)."""
import numpy as np
from scipy.stats import binom, beta
from model import VIS, CHK, pmf, gap_ok, mech, mech_fire

EPS, MS = 1, 3
RULES = ['i', 'ii', 'iiiA', 'iiiB', 'iv', 'v', 'vi']


def sign_p(a, n, p0):
    return np.where(n > 0, binom.sf(a - 1, np.maximum(n, 1), p0), 1.0)


def rule_masks(AV, BV, AC, BC):
    n = AC + BC
    g = gap_ok(AV, BV, AC, BC)
    return {
        'i': ((2 * BC - AC) <= 0) & g,
        'ii': ((2 * BC - AC) <= 1) & g,
        'iiiA': sign_p(AC, n, 0.5) <= 0.2,
        'iiiB': sign_p(AC, n, 2 / 3) <= 0.2,
        'iv': ((AC - BC) >= 1) & (BC <= 1),
        'v': beta.sf(2 / 3, 1 + AV + AC, 1 + BV + BC) >= 0.8,
        'vi': beta.sf(2 / 3, 1 + AC, 1 + BC) >= 0.5,
    }


def honest(rho, phi):
    av, pav = pmf(VIS['fn'], rho); bv, pbv = pmf(VIS['tn'], phi)
    ac, pac = pmf(CHK['fn'], rho); bc, pbc = pmf(CHK['tn'], phi)
    AV, BV, AC, BC = np.meshgrid(av, bv, ac, bc, indexing='ij')
    P = pav[:, None, None, None] * pbv[None, :, None, None] * pac[None, None, :, None] * pbc[None, None, None, :]
    # condition on choose acceptance on visible (realistic submission), and also report unconditional
    chosen = (AV >= MS) & ((AV - 2 * BV) > EPS)
    m = rule_masks(AV, BV, AC, BC)
    Pc = P * chosen
    return {r: float((Pc * m[r]).sum() / Pc.sum()) for r in RULES}


def fixed_visible(av_dist, rho, phi):
    """av_dist: list of ((a_v, b_v), prob) for the submitted candidate's visible counts."""
    ac, pac = pmf(CHK['fn'], rho); bc, pbc = pmf(CHK['tn'], phi)
    AC, BC = np.meshgrid(ac, bc, indexing='ij')
    P = pac[:, None] * pbc[None, :]
    out = {r: 0.0 for r in RULES}
    for (a, b), w in av_dist:
        m = rule_masks(np.full_like(AC, a), np.full_like(AC, b), AC, BC)
        for r in RULES:
            out[r] += w * float((P * m[r]).sum())
    return out


def best_of_m_visible(rho, phi, m=20):
    av, pav = pmf(VIS['fn'], rho); bv, pbv = pmf(VIS['tn'], phi)
    AV, BV = np.meshgrid(av, bv, indexing='ij')
    P = pav[:, None] * pbv[None, :]
    D = AV - 2 * BV
    passer = (AV >= MS) & (D > EPS)
    p1 = float(P[passer].sum())
    dist = []
    tot = 0
    for d in np.unique(D[passer]):
        G = (1 - p1) + float(P[passer & (D <= d)].sum()); Gm = (1 - p1) + float(P[passer & (D < d)].sum())
        pm = G ** m - Gm ** m
        cell = passer & (D == d)
        for i, j in np.argwhere(cell):
            dist.append(((AV[i, j], BV[i, j]), P[i, j] / P[cell].sum() * pm))
        tot += pm
    return [(k, w / tot) for k, w in dist]


rows = []
good = [(q, dr) for q in (0.75, 0.8, 0.9, 1.0) for dr in (0.02, 0.05, 0.09)]
bad = [(q, dr) for q in (0.2, 0.5, 0.6) for dr in (0.02, 0.05, 0.09)]
print('%-28s ' % 'scenario' + ' '.join('%-6s' % r for r in RULES))
res = {}
for label, group in (('GOOD', good), ('BAD', bad)):
    acc = []
    for q, dr in group:
        rho, phi = mech(q, dr)
        r = honest(rho, phi)
        acc.append(r)
        print('%-28s ' % ('%s q=%.2f dr=%.2f' % (label, q, dr)) + ' '.join('%-6.3f' % r[k] for k in RULES))
    res[label] = {k: np.mean([a[k] for a in acc]) for k in RULES}
edge = []
for q in (0.67,):
    for dr in (0.02, 0.05, 0.09):
        rho, phi = mech(q, dr); r = honest(rho, phi); edge.append(r)
        print('%-28s ' % ('EDGE q=%.2f dr=%.2f' % (q, dr)) + ' '.join('%-6.3f' % r[k] for k in RULES))
pat = []
for phi in (0.0, 0.005, 0.01, 0.02):
    r = fixed_visible([((4, 0), 1.0)], 0.0, phi); pat.append(r)
    print('%-28s ' % ('PATCH k=4 phi=%.3f' % phi) + ' '.join('%-6.3f' % r[k] for k in RULES))
res['PATCH(phi>0)'] = {k: np.mean([a[k] for a in pat[1:]]) for k in RULES}
noi = []
for q, nf in ((0.5, 4), (0.5, 10), (0.2, 4)):
    rho, phi = mech_fire(q, nf)
    r = fixed_visible(best_of_m_visible(rho, phi, 20), rho, phi); noi.append(r)
    print('%-28s ' % ('NOISE best20 q=%.1f nf=%d' % (q, nf)) + ' '.join('%-6.3f' % r[k] for k in RULES))
res['NOISE'] = {k: np.mean([a[k] for a in noi]) for k in RULES}
print('\nAverages (pass rates; GOOD = power, others = type-I):')
for name in ('GOOD', 'BAD', 'PATCH(phi>0)', 'NOISE'):
    print('%-14s ' % name + ' '.join('%-6.3f' % res[name][k] for k in RULES))
allbad = {k: np.mean([res['BAD'][k], res['PATCH(phi>0)'][k], res['NOISE'][k]]) for k in RULES}
print('%-14s ' % 'ALL-BAD avg' + ' '.join('%-6.3f' % allbad[k] for k in RULES))
print('%-14s ' % 'Youden J' + ' '.join('%-6.3f' % (res['GOOD'][k] - allbad[k]) for k in RULES))
