"""Aggregate marginal precision needed to reach precision>=0.8 and recall>=0.8 from P0 by adding OR-branches only,
vs the break-even marginal precision w/(1+w) implied by FP:FN cost weight w (2:1 -> 2/3)."""
from fractions import Fraction as F
import math
for name, tp, fp, pos in (('visible', 38, 7, 96), ('check', 18, 4, 44)):
    need_tp = math.ceil(F(4, 5) * pos) - tp
    fp_allowed_total = math.floor(F(tp + need_tp) * F(1, 4))   # precision>=0.8 <=> fp <= tp/4
    extra_fp = fp_allowed_total - fp
    q = F(need_tp, need_tp + extra_fp)
    print('%s: need +%d TP, may add at most %d FP -> aggregate marginal precision >= %.4f ; cost weight that makes this '
          'the break-even: w >= %.2f' % (name, need_tp, extra_fp, float(q), float(q / (1 - q))))
print('2:1 break-even = %.4f, so branches with marginal precision in (0.667, ~0.77) lower L yet move away from 80/80' % (2 / 3))
