"""第 5 章 杂项新增数字：有限类界、试读检出力、0.8^k。运行：python3 -B ch05_misc.py"""
import math
from math import comb

def occam(H, n, delta=0.05):
    return math.sqrt((math.log(H) + math.log(1 / delta)) / (2 * n))
print('== 1. 有限类界 sqrt((ln|H|+ln(1/δ))/(2n))，δ=0.05')
for H, n, tag in [(44, 24, 'probe-matrix 网格 × 24 案试读'), (44, 450, '网格 × visible 全量'), (60, 24, 'knobs 胶囊网格 5×3×4'),
                  (625, 24, '四题各取 AUTO_GRID 5 档'), (625, 450, '四题各 5 档 × visible'), (5, 24, '单题 5 档'),
                  (60, 450, 'knobs 胶囊网格 × visible')]:
    print('  |H|=%4d n=%3d (%s): ±%.3f' % (H, n, tag, occam(H, n)))
print('  网格点数: TAUS=%d × PENALTIES=%d = %d' % (len(range(30, 81, 5)), 4, len(range(30, 81, 5)) * 4))

print('== 2. 0.8^k')
print('  ', [(k, round(0.8 ** k, 4)) for k in range(1, 7)])

print('== 3. 试读检出力：veto 合格正例 m 个，真实误挡率 v，观测到 >=j 次误挡的概率')
def tail(m, v, j):
    return sum(comb(m, i) * v ** i * (1 - v) ** (m - i) for i in range(j, m + 1))
for m in (4, 6, 8):
    for v in (0.1, 0.3, 0.5):
        print('  m=%d v=%.1f: P(>=1)=%.3f P(>=2)=%.3f P(0)=%.3f' % (m, v, tail(m, v, 1), tail(m, v, 2), 1 - tail(m, v, 1)))

print('== 4. 期望正例数：24 案试读，若正例占比 96/450')
print('  24 × 96/450 = %.2f' % (24 * 96 / 450))
print('  目标/保护各 12 例：目标组正例上限 12')

print('== 5. 陷阱 3：小世界 2:1 下两种截法的风险差，放大到 450 例')
d = 0.2000 - 0.1660
print('  每案差 %.4f ；×450 = %.1f 个代价单位（假设 450 例都服从小世界分布）' % (d, d * 450))
print('== 6. k=2 截断差距 0.611-0.580 = %.3f（来源 main/parta04_graded_outlet.out）；×96 个正例 = %.2f 个 TP' % (0.611 - 0.580, (0.611 - 0.580) * 96))

print('== 7. 审稿补充：有限类界的单侧 / 双侧 / 按每案代价 [0,2] 计')
def occam2(H, n, delta=0.05):
    return math.sqrt((math.log(H) + math.log(2 / delta)) / (2 * n))
for H, n, tag in [(44, 24, '网格 × 24 案'), (44, 450, '网格 × 450 案'), (625, 24, '四题各 5 档 × 24 案'),
                  (625, 450, '四题各 5 档 × 450 案'), (5, 24, '单题 5 档 × 24 案')]:
    print('  |H|=%4d n=%3d (%s): 单侧 %.3f  双侧 %.3f  双侧×2（代价在 [0,2]）%.3f' % (H, n, tag, occam(H, n), occam2(H, n), 2 * occam2(H, n)))

print('== 8. 审稿补充：命题 2，一位阈值保留的 Fisher 信息 φ(z)^2/[Φ(z)(1-Φ(z))]，z = c-ξ')
def phi(z): return math.exp(-z * z / 2) / math.sqrt(2 * math.pi)
def Phi(z): return 0.5 * (1 + math.erf(z / math.sqrt(2)))
def fisher_bit(z): return phi(z) ** 2 / (Phi(z) * (1 - Phi(z)))
print('  2/π = %.4f' % (2 / math.pi))
for z in (0, 0.5, 1, 2):
    print('  |z|=%.1f: %.4f' % (z, fisher_bit(z)))
grid = [i / 1000 for i in range(-6000, 6001)]
zmax = max(grid, key=fisher_bit)
print('  网格 [-6,6] 步长 0.001 上的最大点 z=%.3f，最大值 %.4f' % (zmax, fisher_bit(zmax)))
gap = min(Phi(z) * (1 - Phi(z)) - math.exp(-z * z) / 4 for z in grid)
print('  证明用的不等式 Φ(z)(1-Φ(z)) >= exp(-z^2)/4：网格上左减右的最小值 %.2e（在 z=0 处取等）' % gap)
print('  拉普拉斯位置模型（原始读数的 Fisher 信息为 1）在门槛偏离中位数 c 处的一位 Fisher 信息 e^{-c}/(2-e^{-c})：',
      ['c=%.1f: %.4f' % (c, math.exp(-c) / (2 - math.exp(-c))) for c in (0, 0.5, 1, 2)])
def kl_bern(p, q): return p * math.log(p / q) + (1 - p) * math.log((1 - p) / (1 - q))
for dprime in (0.2, 0.5, 1.0):
    p1, p0 = 1 - Phi(dprime / 2 - dprime), 1 - Phi(dprime / 2)      # 门槛放在两类均值的中点
    print("  两类均值差 d'=%.1f、门槛在中点：一位读数的 KL / 原始读数的 KL (d'^2/2) = %.4f" % (dprime, kl_bern(p1, p0) / (dprime ** 2 / 2)))
def fisher3(a): return 2 * phi(a) ** 2 / Phi(-a)          # 对称三档，切点 ±a，位置参数为 0；中间档的导数为 0
abest = max([i / 1000 for i in range(1, 3000)], key=fisher3)
print('  对称三档（切点 ±a）：最优 a=%.3f，保留 %.4f；a=1.0 时 %.4f' % (abest, fisher3(abest), fisher3(1.0)))

print('== 9. 审稿补充：命题 3，二元熵 h_b(ε)（比特）与多一个 unknown 出口时的上限')
def hb(e): return 0.0 if e in (0, 1) else -e * math.log2(e) - (1 - e) * math.log2(1 - e)
print('  ', ['ε=%.2f: %.3f' % (e, hb(e)) for e in (0.01, 0.05, 0.10, 0.20)])
def ent(ps): return -sum(q * math.log2(q) for q in ps if q > 0)
print('  三值出口（对 / unknown / 错）的熵：unknown 率 0.20、错误率 0.05 时 %.3f 比特；上限 log2(3) = %.3f' % (ent([0.75, 0.20, 0.05]), math.log2(3)))
print('  软输出反例：C≡0，p̂=0.01+0.001·Y，Y 均衡：按 0.5 截断后错误率 0、h_b(0)=0；I(Y; p̂ | C) = H(Y) = %.0f 比特' % hb(0.5))

print('== 10. 审稿补充：命题 C，λ* = (rΔ_T-Δ_C)/(Δ_T-rΔ_C) 与线性尺度上的 AUC（单位方差、类内相关 r）')
def lam_star(dT, dC, r): return (r * dT - dC) / (dT - r * dC)
def auc_lin(dT, dC, r, lam):
    d = (dT - lam * dC) / math.sqrt(1 + lam * lam - 2 * lam * r)
    return Phi(d / math.sqrt(2))
for dC in (0.0, -0.3, 0.6, 0.8):
    print('  Δ_T=1 Δ_C=%+.1f r=0.6: λ*=%+.3f  AUC(λ=0)=%.4f  AUC(λ*)=%.4f' % (dC, lam_star(1, dC, 0.6), auc_lin(1, dC, 0.6, 0), auc_lin(1, dC, 0.6, lam_star(1, dC, 0.6))))
print('  线性尺度闭式，r=0.6，λ=1：', ['Δ_C=%.1f: %.3f' % (dC, auc_lin(1, dC, 0.6, 1)) for dC in (0, 0.3, 0.6, 1.0)])
print('  去掉“Δ_T > rΔ_C”：Δ_T=0.5 Δ_C=1 r=0.6 -> w ∝ (%.2f, %.2f)，公式给 λ*=%+.1f（为正），而 Δ_C=1 > rΔ_T=0.3' % (0.5 - 0.6 * 1, 1 - 0.6 * 0.5, lam_star(0.5, 1, 0.6)))
print('     此时判别方向里目标题的权重为负：x_T - 7x_C 的 AUC=%.3f，取反后 %.3f' % (auc_lin(0.5, 1, 0.6, 7), 1 - auc_lin(0.5, 1, 0.6, 7)))
