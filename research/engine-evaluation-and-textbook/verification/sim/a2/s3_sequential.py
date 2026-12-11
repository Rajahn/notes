"""S3: 12 sequential judge looks with adopt-on-pass. Monte Carlo, 200k runs per scenario, seed fixed.
Each candidate is an OR-branch relative to the current champion (rescue prob rho on its current FN, false alarm
prob phi on its current TN; visible and check independent). Adoption requires choose on visible (a_v>=3,
a_v-2b_v>eps=1) and judge on check (2b_c-a_c<=0, gaps<=0.10 measured on the champion's accumulated counts).
Garbage types:
  PATCH : narrow text patch, visible +4 TP / 0 FP by construction, zero true recall, check FP rate phi=1%.
  NOISE : best-of-20 null branches (q=0.5, n_fire=10) selected on visible D=a_v-2b_v among choose-acceptable ones.
Good: q=0.85, dr=+5pp (rho=0.0833, phi computed from model.mech)."""
import numpy as np
from model import VIS, CHK, mech, mech_fire, POP_POS, POP_TN

R = 200_000
rng = np.random.default_rng(20261208)
EPS, MS, G = 1, 3, 0.10
rho_g, phi_g = mech(0.85, 0.05)
rho_n, phi_n = mech_fire(0.5, 10)
PHI_PATCH, K_PATCH = 0.01, 4


def run(kinds):
    """kinds: array (R, 12) of 0=good,1=patch,2=noise. Returns per-run stats."""
    tpv = np.full(R, VIS['tp']); fpv = np.full(R, VIS['fp']); fnv = np.full(R, VIS['fn']); tnv = np.full(R, VIS['tn'])
    tpc = np.full(R, CHK['tp']); fpc = np.full(R, CHK['fp']); fnc = np.full(R, CHK['fn']); tnc = np.full(R, CHK['tn'])
    adopted = np.zeros((R, 3), int)
    true_tp = np.zeros(R); true_fp = np.zeros(R)  # expected additions on the 674-case population
    for t in range(kinds.shape[1]):
        kind = kinds[:, t]
        av = np.zeros(R, int); bv = np.zeros(R, int); ac = np.zeros(R, int); bc = np.zeros(R, int)
        g = kind == 0
        av[g] = rng.binomial(fnv[g], rho_g); bv[g] = rng.binomial(tnv[g], phi_g)
        ac[g] = rng.binomial(fnc[g], rho_g); bc[g] = rng.binomial(tnc[g], phi_g)
        p = kind == 1
        av[p] = np.minimum(K_PATCH, fnv[p]); bv[p] = 0
        ac[p] = 0; bc[p] = rng.binomial(tnc[p], PHI_PATCH)
        n = np.nonzero(kind == 2)[0]
        if len(n):
            A = rng.binomial(np.repeat(fnv[n][:, None], 20, 1), rho_n)
            B = rng.binomial(np.repeat(tnv[n][:, None], 20, 1), phi_n)
            D = np.where((A >= MS) & (A - 2 * B > EPS), A - 2 * B, -10**6)
            j = D.argmax(1)
            av[n] = A[np.arange(len(n)), j]; bv[n] = B[np.arange(len(n)), j]
            ac[n] = rng.binomial(fnc[n], rho_n); bc[n] = rng.binomial(tnc[n], phi_n)
        chosen = (av >= MS) & (av - 2 * bv > EPS)
        ntpv, nfpv, ntpc, nfpc = tpv + av, fpv + bv, tpc + ac, fpc + bc
        gp = ntpv / (ntpv + nfpv) - ntpc / (ntpc + nfpc)
        gr = ntpv / VIS['pos'] - ntpc / CHK['pos']
        judge_ok = ((2 * bc - ac) <= 0) & (gp <= G + 1e-12) & (gr <= G + 1e-12)
        adopt = chosen & judge_ok
        for k in range(3):
            adopted[:, k] += adopt & (kind == k)
        tpv = np.where(adopt, ntpv, tpv); fpv = np.where(adopt, nfpv, fpv)
        fnv = np.where(adopt, fnv - av, fnv); tnv = np.where(adopt, tnv - bv, tnv)
        tpc = np.where(adopt, ntpc, tpc); fpc = np.where(adopt, nfpc, fpc)
        fnc = np.where(adopt, fnc - ac, fnc); tnc = np.where(adopt, tnc - bc, tnc)
        # expected true additions on the population (674 = 140 pos / 534 neg), P0 FN 84 / TN 523
        add_tp = np.select([kind == 0, kind == 1, kind == 2], [84 * rho_g, 0.0, 84 * rho_n])
        add_fp = np.select([kind == 0, kind == 1, kind == 2], [POP_TN * phi_g, POP_TN * PHI_PATCH, POP_TN * phi_n])
        true_tp += adopt * add_tp; true_fp += adopt * add_fp
    pop_tp, pop_fp = 56 + true_tp, 11 + true_fp
    return dict(adopted=adopted, check_P=tpc / (tpc + fpc), check_R=tpc / 44, check_L=2 * fpc + fnc,
                vis_L=2 * fpv + fnv, pop_P=pop_tp / (pop_tp + pop_fp), pop_R=pop_tp / 140,
                pop_L224=(2 * pop_fp + (140 - pop_tp)) * 224 / 674)


def report(name, kinds):
    s = run(kinds)
    a = s['adopted']
    print('--', name)
    print('   E[#good adopted]=%.3f  E[#garbage adopted]=%.3f  P(>=1 garbage adopted)=%.4f  P(no adoption at all)=%.4f' % (
        a[:, 0].mean(), a[:, 1:].sum(1).mean(), (a[:, 1:].sum(1) >= 1).mean(), (a.sum(1) == 0).mean()))
    print('   final champion: check-measured L=%.2f (P0 34)  P=%.4f R=%.4f | population-true L per 224=%.2f (P0 %.2f) P=%.4f R=%.4f' % (
        s['check_L'].mean(), s['check_P'].mean(), s['check_R'].mean(), s['pop_L224'].mean(),
        (2 * 11 + 84) * 224 / 674, s['pop_P'].mean(), s['pop_R'].mean()))
    print('   check optimism (true minus measured L, per 224): %.2f   visible L=%.2f (P0 72)' % (
        (s['pop_L224'] - s['check_L']).mean(), s['vis_L'].mean()))
    return s


print('rho_g=%.4f phi_g=%.5f ; noise rho=%.4f phi=%.5f ; patch k=%d phi=%.3f' % (rho_g, phi_g, rho_n, phi_n, K_PATCH, PHI_PATCH))
report('A1: 12 patches', np.ones((R, 12), int))
report('A2: 12 best-of-20 noise branches', np.full((R, 12), 2))
mix = np.tile(np.array([1, 2] * 6), (R, 1)); report('A3: 6 patches + 6 noise, alternating', mix)
order = np.array([0, 0, 0] + [1] * 5 + [2] * 4)
perm = np.array([rng.permutation(order) for _ in range(R)])
report('B: 3 good (q=0.85, dr=5pp) + 5 patches + 4 noise, random order', perm)
report('C: 12 good (q=0.85, dr=5pp)', np.zeros((R, 12), int))
report('D: 3 good only (no garbage)', np.zeros((R, 3), int))
