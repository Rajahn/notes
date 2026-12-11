# 第 12 章练习用到的补充数字
import math
from fractions import Fraction as Fr
from math import comb

def shap2(q00, q10, q01, q11):
    a = Fr((q10 - q00) + (q11 - q01), 2)   # 因素一（题）
    b = Fr((q01 - q00) + (q11 - q10), 2)   # 因素二（规）
    inter = (q11 - q01) - (q10 - q00)
    return a, b, inter

print('== 2x2 交互（正文小世界）: q00=30 q10=29 q01=31 q11=24')
a, b, i = shap2(30, 29, 31, 24)
print('  交互 %d ; Shapley 题 %s 规 %s ; 合计 %s = q11-q00 = %d' % (i, a, b, a + b, 24 - 30))
print('  终版上的留一: 去掉规 24→29 (+5) ; 去掉题 24→31 (+7) ; 留一合计 12 vs 总改进 6')
print('  逐个对原父版试: 规 31>30 拒, 题 29<30 收 → 若被拒者不重提, 停在 29 ; 在新父版 29 上重试规 → 24')
print('== 练习 L2 的 2x2: q00=34 q10=33 q01=36 q11=28')
a, b, i = shap2(34, 33, 36, 28)
print('  交互 %d ; Shapley 题 %s 规 %s ; 合计 %s' % (i, a, b, a + b))
print('  终版留一: 去掉规 28→33 (+5) ; 去掉题 28→36 (+8) ; 合计 13 vs 总改进 6')

print('== 踏脚石提纯阈值 η ≥ 1 − σ q0 / (4(1−q0))')
for q0, s in ((0.4, 1.0), (0.4, 0.9), (0.5, 1.0), (0.5, 0.9), (0.55, 0.9), (0.625, 1.0), (0.625, 0.9), (0.625, 0.8), (0.70, 1.0), (0.70, 0.9), (5 / 7, 1.0)):
    print('  q0=%.3f σ=%.2f → η ≥ %.4f' % (q0, s, 1 - s * q0 / (4 * (1 - q0))))
print('  整数版 L2: 半成品 20 命中 = 11 TP / 9 FP (q0=0.55)')
for keep in (11, 10, 9):
    fpmax = keep // 4
    print('   保留 %d TP → FP ≤ %d → 至少剔 %d/9 (η ≥ %.3f) → 精确率 %.4f ; ΔL(并入)=%d' % (keep, fpmax, 9 - fpmax, (9 - fpmax) / 9, keep / (keep + fpmax), 2 * fpmax - keep))
print('  surfaceResidue 5 TP / 3 FP:')
for keep in (5, 4, 3):
    fpmax = keep // 4
    print('   保留 %d TP → FP ≤ %d → 精确率 %.4f ; ΔL=%d' % (keep, fpmax, keep / (keep + fpmax), 2 * fpmax - keep))
print('  污渍分支 15 TP / 6 FP (q0=%.4f): 原样并入 ΔL=%d ; 到 80%% 需 FP ≤ %d' % (15 / 21, 2 * 6 - 15, 15 // 4))
print('  每次调用期望收益 σq0 − 2(1−η)(1−q0): (0.4,0.9,0.85) → %.3f ; (0.625,0.9,0.8) → %.3f ; 提纯后精确率 %.3f' % (
    0.9 * 0.4 - 2 * 0.15 * 0.6, 0.9 * 0.625 - 2 * 0.2 * 0.375, 0.9 * 0.625 / (0.9 * 0.625 + 0.2 * 0.375)))

print('== “假设成功概率”的并集界: m ≥ ceil( ln(n/η) / (−ln(1−p)) )')
for n, p, eta in ((5, 0.3, 0.1), (5, 0.5, 0.1), (8, 0.3, 0.1), (3, 0.3, 0.1)):
    m = math.ceil(math.log(n / eta) / (-math.log(1 - p)))
    print('  n=%d 个待解机制, 单次成功率 p=%.1f, η=%.1f → 每个机制 m=%d 次, 共 %d 次尝试' % (n, p, eta, m, n * m))

print('== V8 对 P0 在 check 上: +4 TP, +1 FP')
def two_sided(k, n): 
    t = sum(comb(n, j) for j in range(k, n + 1)) / 2 ** n
    return min(1.0, 2 * t), t
for k, n in ((4, 4), (4, 5), (5, 6), (6, 8)):
    ts, os_ = two_sided(k, n)
    print('  不一致对 %d 个中 %d 个有利: 单侧 p=%.4f 双侧 p=%.4f' % (n, k, os_, ts))
def wilson(k, n, z=1.959964):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d
for nm, k in (('P0', 18), ('V8', 22), ('V6', 26)):
    lo, hi = wilson(k, 44)
    print('  %s 召回 %d/44 = %.4f Wilson95 [%.3f, %.3f]' % (nm, k, k / 44, lo, hi))
print('  每千次调用的检查集 L 降幅: V8 (34−32)/(2240−815)*1000 = %.2f ; V6 (34−28)/(2618−815)*1000 = %.2f' % (2 / 1425 * 1000, 6 / 1803 * 1000))
print('  visible: V8 (72−71)/1425*1000 = %.2f ; V6 (72−61)/1803*1000 = %.2f' % (1 / 1425 * 1000, 11 / 1803 * 1000))
