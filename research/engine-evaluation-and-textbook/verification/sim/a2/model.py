"""A2 shared generative model for the selection/judging audit (pure numpy/scipy; no repository calls).

Populations (clean benchmark, from 03-postmortem): visible 96 pos / 354 neg, check 44 pos / 180 neg.
Parent P0 cells: visible TP38 FP7 FN58 TN347 ; check TP18 FP4 FN26 TN176.
Candidate = P0 OR B (one new branch). B rescues each P0-FN positive independently w.p. rho and
false-alarms on each P0-TN negative independently w.p. phi. Visible and check are independent.
Population calibration (pooled 674 = 140 pos / 534 neg; P0 pooled TP56 FP11 -> FN84 TN523):
  delta_r = 0.6 * rho  (new recall over all positives; P0 pooled recall 0.4)
  q = 140*delta_r / (140*delta_r + 523*phi)  ->  phi = 140*delta_r*(1-q) / (523*q)
Costs: objective.costs FP=2, FN=1 (2:1 as declared in the experiments). OR-candidate cost delta = 2b - a.
Gate (from judge.py, --fixed): cost_check.not_worse  <=> 2*b_c - a_c <= 0   (judge.py:280-281, Decimal <= 0)
  max_gap.candidate_within <=> P_vis-P_chk <= g and R_vis-R_chk <= g (signed; judge.py:244-277)
  verdict CONTRACTS (objective.py:338-364 via paired bootstrap, resamples 1000 seed 0) for an OR-candidate
  requires a_c = 0 and b_c >= 4 (contracts_threshold.out), hence implies cost failure.
choose on visible (choose.py:199-240) with parent K < candidate K: candidate chosen iff
  a_v >= min_support (each case its own group; choose.py:214) and (a_v - 2 b_v) > eps (window, choose.py:235-238).
"""
import numpy as np
from scipy.stats import binom

VIS = dict(tp=38, fp=7, fn=58, tn=347, pos=96, neg=354)
CHK = dict(tp=18, fp=4, fn=26, tn=176, pos=44, neg=180)
POP_POS, POP_TN, R0 = 140, 523, 0.4
TOL = 1e-12


def mech(q, dr):
    """(rho, phi) of a branch with true marginal precision q and true new recall dr."""
    rho = dr / (1 - R0)
    phi = 0.0 if q >= 1 else POP_POS * dr * (1 - q) / (POP_TN * q)
    return rho, phi


def mech_fire(q, n_fire, cells=VIS):
    """(rho, phi) of a branch with marginal precision q firing n_fire times in expectation on visible P0-negatives."""
    return q * n_fire / cells['fn'], (1 - q) * n_fire / cells['tn']


def pmf(n, p, tail=1e-14):
    k = np.arange(n + 1)
    v = binom.pmf(k, n, p) if p > 0 else (k == 0).astype(float)
    keep = np.nonzero(v > tail)[0]
    hi = keep.max() + 1 if len(keep) else 1
    return k[:hi], v[:hi]


def gap_ok(av, bv, ac, bc, g=0.10, vis=VIS, chk=CHK):
    """Broadcast arrays; True where both candidate gaps are defined and <= g (judge.gap_check)."""
    tpv, fpv = vis['tp'] + av, vis['fp'] + bv
    tpc, fpc = chk['tp'] + ac, chk['fp'] + bc
    pv, pc = tpv / (tpv + fpv), tpc / (tpc + fpc)
    rv, rc = tpv / vis['pos'], tpc / chk['pos']
    return ((pv - pc) <= g + TOL) & ((rv - rc) <= g + TOL)


def joint(rho, phi, vis=VIS, chk=CHK):
    """Index grids and joint probability over (a_v, b_v, a_c, b_c)."""
    av, pav = pmf(vis['fn'], rho)
    bv, pbv = pmf(vis['tn'], phi)
    ac, pac = pmf(chk['fn'], rho)
    bc, pbc = pmf(chk['tn'], phi)
    AV, BV, AC, BC = np.meshgrid(av, bv, ac, bc, indexing='ij')
    P = (pav[:, None, None, None] * pbv[None, :, None, None] * pac[None, None, :, None] * pbc[None, None, None, :])
    return AV, BV, AC, BC, P


def gate_terms(rho, phi, eps=1, min_support=3, g=0.10):
    AV, BV, AC, BC, P = joint(rho, phi)
    cost_ok = (2 * BC - AC) <= 0
    contracts = (AC == 0) & (BC >= 4)
    gok = gap_ok(AV, BV, AC, BC, g)
    judge_pass = cost_ok & gok & ~contracts
    chosen = (AV >= min_support) & ((AV - 2 * BV) > eps)
    tie = (AC == 0) & (BC == 0)
    s = lambda m: float((P * m).sum())
    out = dict(cost_reject=s(~cost_ok), gap_reject=s(~gok), contracts=s(contracts), tie=s(tie),
               judge_pass=s(judge_pass), choose=s(chosen), pipeline=s(chosen & judge_pass),
               only_gap_reject=s(cost_ok & ~gok))
    out['judge_pass_given_chosen'] = out['pipeline'] / out['choose'] if out['choose'] > 0 else float('nan')
    out['E_ac'], out['E_bc'] = CHK['fn'] * rho, CHK['tn'] * phi
    out['E_dL_check'] = 2 * CHK['tn'] * phi - CHK['fn'] * rho
    return out
