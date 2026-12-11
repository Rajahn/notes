"""S7: same-source triage. Within the program's FN cases (reference POS, program NEG):
  tau = P(truly positive | FN)      (the rest are reference errors: truly negative)
  m   = P(both opinions say NEG | truly positive, program missed it)   -> 'reproduces the blind spot'
  s   = P(both opinions say NEG | truly negative, mislabelled POS)
REFERENCE_SUSPECT (triage.py:97-99) = every usable opinion sides with the program (NEG).
P(truly positive | RS) = tau*m / (tau*m + (1-tau)*s).
Error-correlation parametrisation for one composite opinion with recall R_r on true positives:
  m = (1-R_r) + kappa*R_r   (kappa = phi coefficient between program-miss and opinion-miss on true positives).
Part 2: support closure. A new mechanism rescues k visible FN cases; each rescued case is on the same-source
set-aside list w.p. eta (=P(RS | FN) for the cases that reader family cannot see). choose counts only
clean_fixed_groups (choose.py:154,214); with --min-support 3 it is excluded when k - #set_aside < 3."""
import numpy as np
from scipy.stats import binom

R_r = 0.40
print('Part 1: required m and kappa for P(TP | RS) = 0.85')
print('%-5s %-5s | %-8s %-8s %-8s | %-10s' % ('tau', 's', 'LR=m/s', 'm', 'kappa', 'indep.(k=0)'))
for tau in (0.6, 0.7, 0.8, 0.85, 0.9, 0.95):
    for s in (0.5, 0.7, 0.9):
        lr = (0.85 / 0.15) / (tau / (1 - tau))
        m = lr * s
        kappa = (m - (1 - R_r)) / R_r
        m0 = 1 - R_r
        indep = tau * m0 / (tau * m0 + (1 - tau) * s)
        print('%-5.2f %-5.2f | %-8.3f %-8s %-8s | %-10.3f' % (tau, s, lr, '%.3f' % m if m <= 1 else '>1 (imp.)',
                                                            '%.3f' % kappa if m <= 1 else '-', indep))
# tau implied by label noise: single-annotator precision 0.79 vs 5-vote; program recall 0.40, FPR 0.02
for prec_label in (0.79, 0.9):
    tau = prec_label * 0.6 / (prec_label * 0.6 + (1 - prec_label) * 0.98)
    print('implied tau when label precision=%.2f, program recall 0.40, FPR 0.02: tau=%.3f' % (prec_label, tau))

print('\nPart 2: P(SUPPORT_BELOW_MINIMUM) with --min-support 3 for a mechanism rescuing k visible FN cases')
print('%-4s ' % 'k' + ' '.join('eta=%.2f' % e for e in (0.0, 0.3, 0.5, 0.7, 0.85, 0.95)))
for k in range(3, 11):
    print('%-4d ' % k + ' '.join('%-8.3f' % binom.cdf(k - 3, k, e) if False else '%-8.3f' % (1 - binom.cdf(k - 3, k, e))
                                 for e in (0.0, 0.3, 0.5, 0.7, 0.85, 0.95)))
print('(entry = P(#set-aside among k >= k-2) = P(clean support < 3))')
print('\nP(RS | FN) = tau*m + (1-tau)*s  for tau=0.7, s=0.7 and m from kappa:')
for kappa in (0.0, 0.5, 0.8, 1.0):
    m = (1 - R_r) + kappa * R_r
    print('  kappa=%.1f m=%.2f -> eta=P(RS|FN)=%.3f, P(TP|RS)=%.3f' % (kappa, m, 0.7 * m + 0.3 * 0.7, 0.7 * m / (0.7 * m + 0.3 * 0.7)))
