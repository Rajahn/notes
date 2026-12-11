"""S1: probability that a truly useful single-mechanism OR-candidate passes the hold gate (exact enumeration)."""
from model import mech, gate_terms

QS = [0.6, 0.67, 0.75, 0.8, 0.9, 1.0]
DRS = [0.015, 0.02, 0.05, 0.09, 0.15]
print('Conversion: rho = dr/0.6 ; phi = 140*dr*(1-q)/(523*q). E[a_c]=26*rho, E[b_c]=176*phi.')
print('%-5s %-6s %-7s %-8s %-6s %-6s | %-7s %-7s %-7s %-7s %-7s | %-7s %-7s %-7s %-7s' % (
    'q', 'dr', 'rho', 'phi', 'E[a_c]', 'E[b_c]', 'P_tie', 'rejCost', 'rejGap', 'rejCTR', 'JUDGE', 'CHOOSE1', 'PIPE1', 'J|ch1', 'PIPE2'))
for q in QS:
    for dr in DRS:
        rho, phi = mech(q, dr)
        t1 = gate_terms(rho, phi, eps=1)
        t2 = gate_terms(rho, phi, eps=2)
        print('%-5.2f %-6.3f %-7.4f %-8.5f %-6.2f %-6.2f | %-7.3f %-7.3f %-7.3f %-7.3f %-7.3f | %-7.3f %-7.3f %-7.3f %-7.3f' % (
            q, dr, rho, phi, t1['E_ac'], t1['E_bc'], t1['tie'], t1['cost_reject'], t1['gap_reject'], t1['contracts'],
            t1['judge_pass'], t1['choose'], t1['pipeline'], t1['judge_pass_given_chosen'], t2['pipeline']))
    print()
print('Columns: rejCost/rejGap/rejCTR are marginal rejection probabilities of each judge condition;')
print('JUDGE = P(all three judge conditions pass) ; CHOOSE1 = P(choose picks candidate over parent on visible, eps=1, min-support 3);')
print('PIPE1 = P(choose & judge), eps=1 ; J|ch1 = P(judge pass | chosen, eps=1) ; PIPE2 = P(choose & judge), eps=2.')
# S1(a) and S1(b) spotlights
for label, q, dr in [('S1(a) q=0.80 dr=5pp', 0.8, 0.05), ('S1(b) q=1.0 dr=1.5pp', 1.0, 0.015)]:
    rho, phi = mech(q, dr)
    t = gate_terms(rho, phi, eps=1)
    print('\n' + label, {k: round(v, 4) for k, v in t.items()})
# min-support alone and choose alone for the sparse mechanism
from scipy.stats import binom
rho, _ = mech(1.0, 0.015)
print('\nS1(b) visible: E[a_v]=%.3f  P(a_v>=3)=%.4f  P(a_v>=2)=%.4f  P(a_c=0)=%.4f  P(a_c>=1)=%.4f' % (
    58 * rho, binom.sf(2, 58, rho), binom.sf(1, 58, rho), binom.pmf(0, 26, rho), binom.sf(0, 26, rho)))
# S1(b) using all 44 positives (E[a_c] = 44 x 1.5% = 0.66): P(0 rescues) when E=0.66
import math
print('S1(b) with E[a_c]=0.66 Poisson approx: P(tie)=%.4f' % math.exp(-0.66))
