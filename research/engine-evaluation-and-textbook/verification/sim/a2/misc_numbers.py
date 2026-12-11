"""Small closed-form numbers used in the A2 report."""
# (1) judge charges a candidate's case without material as wrong; on a negative that costs w_FP=2 (objective.py:115-119)
print('P(at least one check negative left without material) = 1-(1-e)^n')
for e in (0.005, 0.01, 0.02):
    print('  e=%.3f ' % e + '  '.join('n=%d: %.3f' % (n, 1 - (1 - e) ** n) for n in (20, 50, 176)))
# (2) random batch with incidence 1.5%: probability of zero hits
for n in (24, 48, 96):
    print('incidence 1.5%%, random batch of %d: P(0 hits)=%.3f' % (n, (1 - 0.015) ** n))
# (3) bits in --verdict-only per paid question (verdict in {EXPANDS,CONTRACTS,TRADEOFF,INDISTINGUISHABLE,UNDEFINED})
import math
print('upper bound bits per paid question: log2(5)+1+1 = %.2f ; 12 questions: %.1f ; default 20: %.1f' % (
    math.log2(5) + 2, 12 * (math.log2(5) + 2), 20 * (math.log2(5) + 2)))
# (4) sign test minimum unopposed fixes at alpha 0.2 / 0.05 (objective.resolution uses ceil(log2(1/alpha)))
for a in (0.2, 0.05):
    print('alpha=%.2f: min unopposed fixes=%d' % (a, math.ceil(math.log2(1 / a))))
