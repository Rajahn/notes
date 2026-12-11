"""toys.py 的三处补充：§8.4 严格不等式口径、溯源多项式非可加例、模块合并蒙特卡洛的两种参数化。"""
import math, numpy as np
from scipy import stats
print('== ITERATION_DESIGN §8.4：P(盲测值比真值 0.7 低 g 以上) = P(X/n < 0.7−g), X~Bin(n,0.7) ==')
for n in (30, 60, 100, 200):
    row = []
    for g in (0.10, 0.05):
        thr = (0.7 - g) * n
        k = math.ceil(round(thr, 9)) - 1            # 最大的严格小于 thr 的整数
        row.append(stats.binom.cdf(k, n, 0.7))
    print('  n=%d: g=0.10 → %.4f ; g=0.05 → %.4f' % (n, row[0], row[1]))
print('== 溯源多项式：输出 = a·b·r1 + a·c·r2（布尔半环，+ 为 or） ==')
world = [(1, 1, 1, 1), (1, 1, 1, 1), (1, 1, 0, 1), (1, 0, 1, 0)]          # (a,b,c,标签)
def out(a, b, c, r1, r2): return bool((a and b and r1) or (a and c and r2))
def L(r1, r2):
    fp = sum(1 for a, b, c, y in world if out(a, b, c, r1, r2) and not y)
    fn = sum(1 for a, b, c, y in world if (not out(a, b, c, r1, r2)) and y)
    return 2 * fp + fn
print('  L(全)=%d L(遮R1)=%d L(遮R2)=%d L(都遮)=%d → 单独遮蔽差值 %+d 与 %+d, 之和 %+d; 同时遮蔽差值 %+d' % (
    L(1, 1), L(0, 1), L(1, 0), L(0, 0), L(0, 1) - L(1, 1), L(1, 0) - L(1, 1), (L(0, 1) - L(1, 1)) + (L(1, 0) - L(1, 1)), L(0, 0) - L(1, 1)))
print('== 5 个模块并入 check 上的 P0(18/4)：检查集达标概率 ==')
rng = np.random.default_rng(3)
for etp in (3.6, 4.5):
    for prec in (0.75, 0.80, 0.85, 0.90, 0.95):
        hits = rng.poisson(etp / prec, size=(400000, 5)); tp = rng.binomial(hits, prec); fp = hits - tp
        TP = np.minimum(18 + tp.sum(axis=1), 44); FP = 4 + fp.sum(axis=1)
        ok_p = TP / (TP + FP) >= 0.8
        print('  每模块期望 +%.1f TP, 真实精确率 %.2f: P(精确率≥0.8)=%.3f  P(召回≥0.8)=%.3f  P(双80%%)=%.3f' % (etp, prec, ok_p.mean(), (TP >= 36).mean(), (ok_p & (TP >= 36)).mean()))
print('== 一个真值恰为 80/80 的程序在 check(44 正) 上两项都 ≥80% 的概率 ==')
# TP~Bin(44,0.8)；FP 使总体精确率 0.8：FP~Bin(180, f), f = 0.8*44*0.25/180
f = 0.8 * 44 * 0.25 / 180
tp = rng.binomial(44, 0.8, 1000000); fp = rng.binomial(180, f, 1000000)
print('  f=%.5f  P(召回≥.8)=%.3f  P(精确率≥.8)=%.3f  P(两项)=%.3f' % (f, (tp >= 36).mean(), (tp / (tp + fp) >= 0.8).mean(), ((tp >= 36) & (tp / (tp + fp) >= 0.8)).mean()))
for lvl in (0.85, 0.90):
    f = lvl * 44 * (1 - lvl) / lvl / 180
    tp = rng.binomial(44, lvl, 1000000); fp = rng.binomial(180, f, 1000000)
    print('  真值 %.2f/%.2f 的程序: P(两项都≥.8)=%.3f' % (lvl, lvl, ((tp >= 36) & (tp / (tp + fp) >= 0.8)).mean()))
