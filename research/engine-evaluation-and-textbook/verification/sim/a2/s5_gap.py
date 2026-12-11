"""S5: false-alarm probability of --max-gap 0.10 for a program with NO overfitting (exact enumeration).
iid model: each positive detected w.p. R, each negative flagged w.p. f; visible 96/354, check 44/180 independent.
Gap (judge.exact_gaps) = fit metric - judged metric; the gate rejects when either signed gap > g (one-sided).
Second model ('stratified'): P0 cells are fixed by the four-cell split; only a V8-like increment is random."""
import numpy as np
from scipy.stats import binom
from model import VIS, CHK, pmf, gap_ok, mech

G = 0.10


def metric_dist(npos, nneg, R, f):
    tp, ptp = pmf(npos, R, 1e-15); fp, pfp = pmf(nneg, f, 1e-15)
    T, F = np.meshgrid(tp, fp, indexing='ij'); P = ptp[:, None] * pfp[None, :]
    with np.errstate(invalid='ignore', divide='ignore'):
        prec = np.where(T + F > 0, T / np.maximum(T + F, 1), np.nan)
    return T.ravel(), F.ravel(), prec.ravel(), P.ravel(), tp, ptp


def gap_probs(R, P_true):
    # flag rate so that expected precision ~ P_true: f = R*pi/(1-pi) * (1-P)/P with pooled pi = 140/674
    pi = 140 / 674
    f = R * pi / (1 - pi) * (1 - P_true) / P_true
    Tv, Fv, pv, wv, tpv, ptpv = metric_dist(96, 354, R, f)
    Tc, Fc, pc, wc, tpc, ptpc = metric_dist(44, 180, R, f)
    # recall gap: exact over TP only
    rv, rc = tpv / 96, tpc / 44
    RG = rv[:, None] - rc[None, :]; W = ptpv[:, None] * ptpc[None, :]
    r_pos, r_abs = float(W[RG > G + 1e-12].sum()), float(W[np.abs(RG) > G + 1e-12].sum())
    # precision gap via sorted CDF (undefined precision -> gap undefined -> reject; mass is negligible)
    okc = ~np.isnan(pc); order = np.argsort(pc[okc]); pcs = pc[okc][order]; cw = np.cumsum(wc[okc][order])
    def p_less(x):
        i = np.searchsorted(pcs, x - 1e-12, side='left'); return np.where(i > 0, cw[np.maximum(i - 1, 0)], 0.0)
    def p_greater(x):
        i = np.searchsorted(pcs, x + 1e-12, side='right'); return cw[-1] - np.where(i > 0, cw[np.maximum(i - 1, 0)], 0.0)
    okv = ~np.isnan(pv)
    p_pos = float((wv[okv] * p_less(pv[okv] - G)).sum())
    p_neg = float((wv[okv] * p_greater(pv[okv] + G)).sum())
    # joint one-sided rejection (either gap > G): Monte Carlo for the union (precision and recall share TP)
    rng = np.random.default_rng(1)
    n = 400_000
    a = rng.binomial(96, R, n); b = rng.binomial(354, f, n); c = rng.binomial(44, R, n); d = rng.binomial(180, f, n)
    with np.errstate(invalid='ignore', divide='ignore'):
        gp = a / (a + b) - c / (c + d); gr = a / 96 - c / 44
    rej = ~((gp <= G + 1e-12) & (gr <= G + 1e-12))
    return dict(f=f, prec_pos=p_pos, prec_abs=p_pos + p_neg, rec_pos=r_pos, rec_abs=r_abs, reject_union_mc=float(rej.mean()),
                sd_prec_gap=float(np.nanstd(gp)), sd_rec_gap=float(np.std(gr)))


print('iid sampling, no overfitting:')
for name, R, P in (('P0-level', 0.40, 0.836), ('V8-level', 0.45, 0.829), ('V6-level', 0.536, 0.857), ('target 0.8/0.8', 0.80, 0.80)):
    r = gap_probs(R, P)
    print('%-15s R=%.3f P=%.3f f=%.4f | P(prec gap>0.1)=%.4f P(|prec gap|>0.1)=%.4f | P(rec gap>0.1)=%.4f P(|rec gap|>0.1)=%.4f | '
          'P(gate rejects)=%.4f | sd(gap_p)=%.4f sd(gap_r)=%.4f' % (
              name, R, P, r['f'], r['prec_pos'], r['prec_abs'], r['rec_pos'], r['rec_abs'], r['reject_union_mc'],
              r['sd_prec_gap'], r['sd_rec_gap']))

print('\nstratified split (P0 gap fixed at +0.0263 / -0.0133), OR-increment random, exact:')
for q, dr in ((0.83, 0.05), (0.83, 0.09), (0.75, 0.15), (0.9, 0.25)):
    rho, phi = mech(q, dr)
    av, pav = pmf(58, rho); bv, pbv = pmf(347, phi); ac, pac = pmf(26, rho); bc, pbc = pmf(176, phi)
    AV, BV, AC, BC = np.meshgrid(av, bv, ac, bc, indexing='ij')
    W = pav[:, None, None, None] * pbv[None, :, None, None] * pac[None, None, :, None] * pbc[None, None, None, :]
    print('increment q=%.2f dr=%.2f : P(gate rejects on gap) = %.4f' % (q, dr, float((W * ~gap_ok(AV, BV, AC, BC)).sum())))

print('\nWhat the threshold catches (P0 parent; pure visible-only overfitting, nothing reproduced on check):')
for k in range(0, 14):
    print('  +%2d visible-only TP: recall gap=%+.4f within=%s' % (k, (38 + k) / 96 - 18 / 44, bool(gap_ok(k, 0, 0, 0))))
for r in range(0, 8):
    print('  -%d visible-only FP: precision gap=%+.4f within=%s' % (r, 38 / (45 - r) - 18 / 22, bool(gap_ok(0, -r, 0, 0))))
