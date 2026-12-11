"""E5: carrier-presence routing, invisible gate false negatives, and the v1 'stop at zero' rule."""
import math

# v1: first random expansion batch of 48 after the pilot; base rate pi of mechanism-positive cases.
print('P(zero hits in one random batch of 48) and kill probability of the v1 doubling rule')
N_scope = 450 - 24          # remaining fit population after a 24-case pilot (visible = 450)
batches, left, b = [], N_scope, 48
while left > 0:
    batches.append(min(b, left)); left -= batches[-1]; b *= 2
print('  doubling batches:', batches)
for pi in (0.01, 0.015, 0.03, 0.05):
    p48 = (1 - pi) ** 48
    survive = 1.0
    for n in batches:
        survive *= 1 - (1 - pi) ** n          # binomial approx (sampling w/o replacement ignored)
    print('  pi=%.3f  P(0 in 48)=%.3f  P(killed somewhere in doubling sequence)=%.3f  expected hits in 426=%.1f' % (
        pi, p48, 1 - survive, pi * N_scope))
# with a mechanism recall rho_m < 1 the effective rate is pi*rho_m
for pi, rho in ((0.015, 0.8), (0.03, 0.8)):
    print('  pi=%.3f rho_m=%.1f  P(0 in 48)=%.3f' % (pi, rho, (1 - pi * rho) ** 48))

# hypergeometric exact for the V8 setting: suppose 450 visible, K mechanism positives among the eligible pool
from scipy.stats import hypergeom
for pool, K in ((300, 4), (300, 5), (450, 7)):
    print('  hypergeometric: pool %d with %d positives, batch 48 -> P(0)=%.3f' % (pool, K, hypergeom(pool, K, 48).pmf(0)))

# routing closed loop
print('\nrouting: recall and calls (N=450)')
N = 450
for pi_c, rho_g, f_g, rho_m, r in [(0.15, 0.9, 0.05, 0.9, 0.9), (0.15, 0.7, 0.05, 0.9, 0.9), (0.30, 0.8, 0.10, 0.9, 0.85)]:
    calls = N * (pi_c * rho_g + (1 - pi_c) * f_g)
    print('  carrier prevalence %.2f gate recall %.2f false-trigger %.2f specialist recall %.2f readability %.2f -> '
          'mechanism recall %.3f, calls %.0f, invisible loss share %.3f' % (
              pi_c, rho_g, f_g, rho_m, r, rho_g * r * rho_m, calls, (1 - rho_g) * r * rho_m))

# Diagnostic: audit n gate-negative cases; zero hits -> exact one-sided 95% upper bound vs rule of three.
print('\nzero-hit audit: exact 95% upper bound 1-0.05^(1/n) vs 3/n')
for n in (10, 20, 30, 50, 100):
    print('  n=%3d exact %.4f  rule-of-three %.4f' % (n, 1 - 0.05 ** (1 / n), 3 / n))
# Enrichment: audit residual FN with gate=false instead of random gate-negative cases.
print('  enrichment: if gate-missed positives are m of the R residual FN, sampling n of R finds >=1 with prob 1-(1-m/R)^n')
for m, R, n in ((3, 55, 15), (5, 55, 15), (3, 55, 30)):
    print('    m=%d R=%d n=%d -> %.3f' % (m, R, n, 1 - (1 - m / R) ** n))
