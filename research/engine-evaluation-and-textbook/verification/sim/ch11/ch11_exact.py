#!/usr/bin/env python3
"""第 11 章二审补充：不用模拟的精确数。用 python3 -B 运行，输出写到同目录 ch11_exact.out。

E1  SPRT 在 (TP 数, FP 数) 格点上逐步推进概率质量：期望命中数、实际错误率（计入越界）
E2  定理 1 的去前提反例：中间点 q、零漂移点、2-SPRT 对照、看过试读再挑、成组相关的命中
E3  信息下界：变化测度引理给出的 E[M] 下界，与 Wald 近似、精确值对照
E4  e 过程门槛（2/3 对 0.85，证据达到 20）
E5  其余零散数字：Beta 后验、检查集上的命中、按规则停而不按后验决策、贪心反例、报告 04 的 6.1 节
E6  偷看的总第一类错误：每看一次做一次双侧 z 检验，用数值积分精确计算（不是模拟）
E7  引理 1 的去前提反例：两个假设下发生率不同时，未命中的读取也是关于 q 的证据
E8  推论 1 的数字（单个错误率高于名义值时精确值仍不小于 Wald 近似；把 OC 换成实际值的反例；参数扫描）、
    命题 3 的两种口径、成组案例的反例、判“0.8”与判“0.5”的最少命中数、预算的不包含口径
"""
import math
from collections import defaultdict
from fractions import Fraction as Fr

import numpy as np


def h(title):
    print('\n======== %s ========' % title)


ALPHA = BETA = Fr(1, 10)
A_BOUND, B_BOUND = (1 - BETA) / ALPHA, BETA / (1 - ALPHA)       # 9 与 1/9
UP, LO = math.log(A_BOUND), math.log(B_BOUND)


def make_classifier(q0, q1):
    """格点 (u, v) 上的停止判定：Λ ≥ 9 判 H1，Λ ≤ 1/9 判 H0（含等号）。贴近边界时用分数精确比较。"""
    zt, zf = math.log(q1 / q0), math.log((1 - q1) / (1 - q0))
    rt, rf = q1 / q0, (1 - q1) / (1 - q0)
    cache = {}

    def cls(u, v):
        key = (u, v)
        if key in cache:
            return cache[key]
        s = u * float(zt) + v * float(zf)
        if s >= UP + 1e-9:
            c = 1
        elif s <= LO - 1e-9:
            c = 0
        elif LO + 1e-9 < s < UP - 1e-9:
            c = None
        else:
            lam = rt ** u * rf ** v
            c = 1 if lam >= A_BOUND else (0 if lam <= B_BOUND else None)
        cache[key] = c
        return c
    return cls, float(zt), float(zf)


def sprt_exact(q0, q1, q, group=1, start=(0, 0), tol=1e-14):
    """返回 (P(判 H1), P(判 H0), E[M])；M 从 start 之后算起；group>1 时一组命中结果完全相同、逐个计分。"""
    cls, zt, zf = make_classifier(q0, q1)
    mass = {start: 1.0}
    p1 = p0 = em = 0.0
    base = start[0] + start[1]
    while sum(mass.values()) > tol:
        new = defaultdict(float)
        for (u, v), m in mass.items():
            for is_tp, p in ((True, q), (False, 1 - q)):
                uu, vv = u, v
                stopped = False
                for _ in range(group):
                    if is_tp:
                        uu += 1
                    else:
                        vv += 1
                    c = cls(uu, vv)
                    if c is not None:
                        w = m * p
                        if c == 1:
                            p1 += w
                        else:
                            p0 += w
                        em += w * (uu + vv - base)
                        stopped = True
                        break
                if not stopped:
                    new[(uu, vv)] += m * p
        mass = new
    return p1, p0, em


def sprt_split(q0, q1, q, tol=1e-14):
    """同 sprt_exact（group=1, start=(0,0)），另返回停在上、下边界时累计分 S_M 的概率加权和。"""
    cls, zt, zf = make_classifier(q0, q1)
    mass = {(0, 0): 1.0}
    p1 = p0 = em = s1 = s0 = 0.0
    while sum(mass.values()) > tol:
        new = defaultdict(float)
        for (u, v), m in mass.items():
            for du, dv, p in ((1, 0, q), (0, 1, 1 - q)):
                uu, vv = u + du, v + dv
                c = cls(uu, vv)
                w = m * p
                if c is None:
                    new[(uu, vv)] += w
                    continue
                s = uu * zt + vv * zf
                em += w * (uu + vv)
                if c == 1:
                    p1 += w
                    s1 += w * s
                else:
                    p0 += w
                    s0 += w * s
        mass = new
    return p1, p0, em, s1, s0


def two_sprt(q0, q1, mid, ln_a, ln_b, q, tol=1e-12):
    """Lorden 的 2-SPRT：mid 对 q0 的对数似然比 ≥ ln_a 判 H1；mid 对 q1 的 ≥ ln_b 判 H0。返回 (P(判 H1), P(判 H0), E[M])。"""
    at, af = math.log(mid / q0), math.log((1 - mid) / (1 - q0))
    bt, bf = math.log(mid / q1), math.log((1 - mid) / (1 - q1))
    mass = {(0, 0): 1.0}
    p1 = p0 = em = 0.0
    while sum(mass.values()) > tol:
        new = defaultdict(float)
        for (u, v), m in mass.items():
            for du, dv, p in ((1, 0, q), (0, 1, 1 - q)):
                uu, vv = u + du, v + dv
                w = m * p
                if uu * at + vv * af >= ln_a:
                    p1 += w
                    em += w * (uu + vv)
                elif uu * bt + vv * bf >= ln_b:
                    p0 += w
                    em += w * (uu + vv)
                else:
                    new[(uu, vv)] += w
        mass = new
    return p1, p0, em


def kl_bern(a, b):
    return a * math.log(a / b) + (1 - a) * math.log((1 - a) / (1 - b))


PAIRS = ((Fr(1, 2), Fr(4, 5)), (Fr(3, 5), Fr(4, 5)), (Fr(2, 3), Fr(4, 5)), (Fr(2, 3), Fr(17, 20)))

h('E1 SPRT 精确值（α=β=0.1，边界 ±ln 9；在格点上逐步推进概率质量，剩余质量 < 1e-14 时停止）')
exact = {}
for q0, q1 in PAIRS:
    _, zt, zf = make_classifier(q0, q1)
    a1, _, m0 = sprt_exact(q0, q1, float(q0))
    _, b0, m1 = sprt_exact(q0, q1, float(q1))
    ez0, ez1 = float(q0) * zt + (1 - float(q0)) * zf, float(q1) * zt + (1 - float(q1)) * zf
    w0 = (0.1 * UP + 0.9 * LO) / ez0
    w1 = (0.9 * UP + 0.1 * LO) / ez1
    exact[(q0, q1)] = (m0, m1, a1, b0, zt, zf, ez0, ez1)
    print('  %s vs %s: TP %+.4f FP %+.4f ; Wald 近似 %.2f / %.2f ; 精确 E[M] %.3f / %.3f ; 实际 α\'=%.4f β\'=%.4f（H1 下接受 %.4f）' % (
        q0, q1, zt, zf, w0, w1, m0, m1, a1, b0, 1 - b0))
print('  精确值减 Wald 近似：' + '；'.join('%s vs %s: %+.2f / %+.2f' % (
    q0, q1, exact[(q0, q1)][0] - (0.1 * UP + 0.9 * LO) / exact[(q0, q1)][6],
    exact[(q0, q1)][1] - (0.9 * UP + 0.1 * LO) / exact[(q0, q1)][7]) for q0, q1 in PAIRS))
m0, m1, a1, b0, zt, zf, ez0, ez1 = exact[(Fr(2, 3), Fr(17, 20))]
print('  2/3 vs 0.85 的 Wald 恒等式：E0[S_M] = E0[M]·E0[z] = %.3f × %.4f = %.3f ; Wald 近似取 0.9·b- + 0.1·b+ = %.3f ; 差 %.3f' % (
    m0, ez0, m0 * ez0, 0.9 * LO + 0.1 * UP, m0 * ez0 - (0.9 * LO + 0.1 * UP)))
print('  越界量上界：上边界 < 单个 TP 得分 %.4f ; 下边界 < 单个 FP 得分的绝对值 %.4f' % (zt, -zf))
for name, q, nom_oc in (('H0', 2 / 3, 0.9), ('H1', 0.85, 0.1)):
    p1, p0, em, s1, s0 = sprt_split(Fr(2, 3), Fr(17, 20), q)
    nominal = nom_oc * LO + (1 - nom_oc) * UP
    actual_oc = p0 * LO + p1 * UP
    print('  分解（%s 下）：E[S_M]=%.4f ; 停在上边界时平均越过 %.4f，下边界时 %.4f ; 名义错误率、不越界 %.4f → 实际错误率、不越界 %.4f（错误率部分 %+.4f）→ 精确 %.4f（越界部分 %+.4f）' % (
        name, s1 + s0, s1 / p1 - UP, LO - s0 / p0, nominal, actual_oc, actual_oc - nominal, s1 + s0, s1 + s0 - actual_oc))
print('  实际错误率都不超过名义值（因而精确值不小于 Wald 近似，见 E3）：' + '；'.join(
    '%s vs %s: α\'=%.4f≤0.1 %s, β\'=%.4f≤0.1 %s' % (q0, q1, exact[(q0, q1)][2], exact[(q0, q1)][2] <= 0.1, exact[(q0, q1)][3], exact[(q0, q1)][3] <= 0.1)
    for q0, q1 in PAIRS))
print('  错误率不等式：α\'=%.4f ≤ α/(1-β)·(1-β\')=%.4f ≤ α/(1-β)=%.4f ; β\'=%.4f ≤ β/(1-α)·(1-α\')=%.4f ; α\'+β\'=%.4f ≤ 0.2' % (
    a1, (1 / 9) * (1 - b0), 1 / 9, b0, (1 / 9) * (1 - a1), a1 + b0))
alls = [exact[p] for p in PAIRS]
print('  四组的实际 α\' 范围 %.4f–%.4f ; H1 下接受 1-β\' 范围 %.4f–%.4f' % (
    min(x[2] for x in alls), max(x[2] for x in alls), min(1 - x[3] for x in alls), max(1 - x[3] for x in alls)))

h('E2 定理 1 的去前提反例（2/3 vs 0.85）')
q0, q1 = Fr(2, 3), Fr(17, 20)
_, zt, zf = make_classifier(q0, q1)
qstar = -zf / (zt - zf)
for q in (0.72, 0.76, qstar, 0.80):
    p1, p0, em = sprt_exact(q0, q1, q)
    tag = '（零漂移点）' if q == qstar else ''
    print('  真实 q=%.4f%s: P(判 H1)=%.4f ; E[M]=%.2f' % (q, tag, p1, em))
ez2 = qstar * zt ** 2 + (1 - qstar) * zf ** 2
print('  零漂移点 q*=%.4f ; E[z^2]=%.4f ; 二阶近似 E[M]≈b+·|b-|/E[z^2]=%.3f/%.4f=%.1f' % (qstar, ez2, UP * (-LO), ez2, UP * (-LO) / ez2))
fixed_n = 37
print('  对照：同错误水平的固定样本检验在每个 q 下都读 %d 个命中' % fixed_n)
a_sprt, b_sprt = exact[(q0, q1)][2], exact[(q0, q1)][3]
best = None
for i in range(130, 300, 2):
    for j in range(130, 300, 2):
        la, lb = i / 100, j / 100
        a2 = two_sprt(float(q0), float(q1), qstar, la, lb, float(q0))[0]
        if a2 > a_sprt:
            continue
        b2 = two_sprt(float(q0), float(q1), qstar, la, lb, float(q1))[1]
        if b2 > b_sprt:
            continue
        e2 = two_sprt(float(q0), float(q1), qstar, la, lb, 0.76)[2]
        if best is None or e2 < best[0]:
            best = (e2, la, lb)
_, la, lb = best
print('  2-SPRT 对照（中点取零漂移点 q*；门槛在 [1.30, 2.98] 上按 0.02 的网格搜，要求两类实际错误都不超过 SPRT 的 %.4f / %.4f，使 q=0.76 处的 E[M] 最小）：ln A=%.2f ln B=%.2f' % (a_sprt, b_sprt, la, lb))
for q in (float(q0), 0.72, 0.76, qstar, 0.80, float(q1)):
    p1, p0, em = two_sprt(float(q0), float(q1), qstar, la, lb, q)
    s1, _, sm = sprt_exact(q0, q1, q)
    print('    q=%.4f: 2-SPRT P(判 H1)=%.4f E[M]=%.2f ; SPRT P(判 H1)=%.4f E[M]=%.2f' % (q, p1, em, s1, sm))
print('  SPRT 在 q=0.76 处 P(判 H1)=%.5f（五位小数，供取整核对）' % sprt_exact(q0, q1, 0.76)[0])
grid = [float(q0) + k * 0.002 for k in range(int((float(q1) - float(q0)) / 0.002) + 1)] + [float(q1)]
better, worst_mid = [], None
for q in grid:
    d = two_sprt(float(q0), float(q1), qstar, la, lb, q)[2] - sprt_exact(q0, q1, q)[2]
    if d < 0:
        better.append((q, d))
    if 0.72 <= q <= 0.80 and (worst_mid is None or d > worst_mid[1]):
        worst_mid = (q, d)
print('  细网格（q 从 2/3 到 0.85，步长 0.002，共 %d 点）：2-SPRT 的 E[M] 比 SPRT 少的 q 落在 [%.4f, %.4f]（%d 点，且连成一段：%s）；最多少 %.2f（q=%.4f）' % (
    len(grid), better[0][0], better[-1][0], len(better),
    all(abs(b[0] - a[0] - 0.002) < 1e-9 for a, b in zip(better, better[1:])),
    -min(d for _, d in better), min(better, key=lambda t: t[1])[0]))
print('  [0.72, 0.80] 内两者 E[M] 之差（2-SPRT 减 SPRT）的最大值 %.2f（q=%.4f），小于 0 即处处更少' % (worst_mid[1], worst_mid[0]))
p_sel, _, _ = sprt_exact(q0, q1, 2 / 3, start=(2, 0))
print('  看过试读再挑：q=2/3，从试读 2:0 的累计分起步: P(判 H1)=%.4f（不挑时 %.4f）' % (p_sel, exact[(q0, q1)][2]))
print('  5 个无用机制各跑一次、至少误收一个：1-(1-%.4f)^5 = %.4f' % (exact[(q0, q1)][2], 1 - (1 - exact[(q0, q1)][2]) ** 5))
for g in (2, 3):
    pa, _, ma = sprt_exact(q0, q1, 2 / 3, group=g)
    pb, _, mb = sprt_exact(q0, q1, 0.85, group=g)
    print('  命中 %d 个一组完全相关、逐个计分：q=2/3 下 P(判 H1)=%.5f ; q=0.85 下 P(判 H1)=%.5f ; E[M] %.1f / %.1f' % (g, pa, pb, ma, mb))

h('E3 信息下界：E_1[M]·KL(q1||q0) ≥ kl(1-β, α)，E_0[M]·KL(q0||q1) ≥ kl(1-α, β)')
for q0, q1 in PAIRS:
    m0, m1, a1, b0 = exact[(q0, q1)][:4]
    f0, f1 = float(q0), float(q1)
    k10, k01 = kl_bern(f1, f0), kl_bern(f0, f1)
    nom = kl_bern(0.9, 0.1)
    print('  %s vs %s: KL(q1||q0)=%.5f KL(q0||q1)=%.5f ; kl(0.9,0.1)=%.4f ; 名义下界 H1 %.2f / H0 %.2f ; 按实际错误率 H1 %.2f / H0 %.2f ; 精确 %.2f / %.2f' % (
        q0, q1, k10, k01, nom, nom / k10, nom / k01, kl_bern(1 - b0, a1) / k10, kl_bern(1 - a1, b0) / k01, m1, m0))
k10 = kl_bern(0.85, 2 / 3)
print('  文献常见的放松版 ln(1/(2.4α))/KL(0.85||2/3) = %.2f' % (math.log(1 / (2.4 * 0.1)) / k10))
print('  kl(0.9,0.1) = 0.8·ln 9 = %.4f' % (0.8 * math.log(9)))

h('E4 e 过程门槛：Λ=(0.85/(2/3))^u·(0.15/(1/3))^v ≥ 20')
for v in (0, 1, 2):
    u = 0
    while u * zt + v * zf < math.log(20):
        u += 1
    print('  %d 个误报时需要 %d 个真阳性（Λ=%.2f）' % (v, u, math.exp(u * zt + v * zf)))
for n in range(1, 20):
    if 0.05 ** (1 / n) > 2 / 3:
        print('  对照：固定样本、零误报时单侧 95%% 下界越过 2/3 需 %d 例全对（下界 %.3f）' % (n, 0.05 ** (1 / n)))
        break

h('E5 其余零散数字')
print('  Beta(9,1) 均值 %.4f ; 加 1 个 TP 后 Beta(10,1) 均值 %.4f ; 加 1 个 FP 后 Beta(9,2) 均值 %.4f' % (9 / 10, 10 / 11, 9 / 11))
pi, rho = 0.015, 0.9
print('  检查集 224 例：机制正例零个 0.985^224=%.4f ; 期望 %.2f ; 路由后读得到的期望 %.3f ; 一个都读不到 (1-0.0135)^224=%.4f' % (
    (1 - pi) ** 224, 224 * pi, 224 * pi * rho, (1 - pi * rho) ** 224))
z48 = (1 - pi) ** 48
print('  “随机读 48 例、零命中即停”的规则（先验 Beta(3,1)）：期望价值 (1-%.4f)×0.25=%.4f，比不读的 0.25 低 %.4f' % (
    z48, (1 - z48) * 0.25, 0.25 - (1 - z48) * 0.25))
rand, routed, t_other = 67 * pi, rho * pi * (450 + 224), 3.0
print('  贪心反例（单位代价，预算 2 步，目标是稀有机制的期望命中总数）：W 单独 0，S 随机读 %.3f、W 之后 %.3f，T（示意）%.1f ; 贪心先 T 后 S 得 %.3f，最优先 W 后 S 得 %.3f，比值 %.3f ; 1-1/e=%.3f' % (
    rand, routed, t_other, t_other + rand, routed, (t_other + rand) / routed, 1 - math.exp(-1)))
print('  不等代价反例：预算 600 次硬上限；A 31 次价值 1，B 598 次价值 10 ; 价值/调用 %.4f 对 %.4f ; 贪心得 1，最优 10 ; 按比例随机截断时 B 被算入的概率 569/598=%.4f，期望价值 %.2f' % (
    1 / 31, 10 / 598, 569 / 598, 1 + 10 * 569 / 598))
print('  W 之前的 S（只能随机读）：示意算例里 S 的期望 L 下降 0.8×5=4.0 按命中比例折算 4.0×%.3f/%.3f=%.3f，每次调用 %.4f（W 为 1.2/453=%.4f）' % (
    rand, routed, 4.0 * rand / routed, 4.0 * rand / routed / 67, 1.2 / 453))
print('  报告 04 的 6.1 节：余 871、预留约 120、可用约 750 ; 差 36 / 31.1 / 19.1 个 → 每次 %.4f / %.4f / %.4f ; 对 V6 的 0.0061 是 %.1f / %.1f / %.1f 倍' % (
    36 / 750, 31.1 / 750, 19.1 / 750, 36 / 750 / 0.0061, 31.1 / 750 / 0.0061, 19.1 / 750 / 0.0061))
print('  V6 的效率：可见集 +11 TP、0 FP，调用 2618-815=%d，每次 %.4f' % (2618 - 815, 11 / (2618 - 815)))
print('  富集抽检撞见 1 个时的粗估：抽样框按 55 计，55/15=%.2f 个' % (55 / 15))
print('  1760/5=%d ; 352-31=%d ; 598-352=%d ; 352×0.015=%.2f' % (1760 // 5, 352 - 31, 598 - 352, 352 * 0.015))
print('  s=0.05 时专项调用 0.05×450=%.1f' % (0.05 * 450))

h('E6 偷看：零假设下的高斯随机游走，每看一次做一次双侧 z 检验（|Z|>1.96），任意一次越线即报出差异；数值积分，步长 0.001')


def peek_alpha(k_max, step=0.001):
    """W_k 为 k 个独立标准正态之和；在第 k 次看时 |W_k| > 1.96·√k 即越线。逐次把未越线部分的密度与标准正态卷积。"""
    c = 1.959963984540054
    lim = c * math.sqrt(k_max) + 0.5
    x = np.arange(-lim, lim + step / 2, step)
    dens = np.exp(-x ** 2 / 2) / math.sqrt(2 * math.pi) * (np.abs(x) < c)
    out = [1 - np.trapezoid(dens, x)]
    kx = np.arange(-9, 9 + step / 2, step)
    ker = np.exp(-kx ** 2 / 2) / math.sqrt(2 * math.pi)
    shift = int(round(-kx[0] / step))
    for k in range(2, k_max + 1):
        conv = np.convolve(dens, ker, mode='full')[shift:shift + len(x)] * step
        dens = conv * (np.abs(x) < c * math.sqrt(k))
        out.append(1 - np.trapezoid(dens, x))
    return out


pk = peek_alpha(20)
print('  看 1 / 2 / 3 / 4 / 5 / 10 / 20 次的总第一类错误：' + ' / '.join('%.4f' % pk[i - 1] for i in (1, 2, 3, 4, 5, 10, 20)))
coarse = peek_alpha(20, step=0.002)
print('  步长 0.002 时（检查收敛）：' + ' / '.join('%.4f' % coarse[i - 1] for i in (1, 5, 10, 20)))

h('E7 引理 1 的去前提反例：H0 为 π=6%、q=2/3，H1 为 π=1.5%、q=0.85（示意），在全部读取上做 SPRT（α=β=0.1）')


def sprt_reads(p0, q0, p1, q1, p, q, tol=1e-13):
    """每次读取三种结局：未命中、命中且 TP、命中且 FP。返回 (P(判 H1), P(判 H0), E[命中数], E[读取数], 三种得分)。"""
    zn = math.log((1 - p1) / (1 - p0))
    zt_ = math.log(p1 * q1 / (p0 * q0))
    zf_ = math.log(p1 * (1 - q1) / (p0 * (1 - q0)))
    mass = {(0, 0): 1.0}
    n = 0
    a1 = a0 = em = en = 0.0
    while sum(mass.values()) > tol:
        n += 1
        new = defaultdict(float)
        for (u, v), m in mass.items():
            for du, dv, pr in ((0, 0, 1 - p), (1, 0, p * q), (0, 1, p * (1 - q))):
                uu, vv = u + du, v + dv
                sc = (n - uu - vv) * zn + uu * zt_ + vv * zf_
                w = m * pr
                if sc >= UP:
                    a1 += w
                    em += w * (uu + vv)
                    en += w * n
                elif sc <= LO:
                    a0 += w
                    em += w * (uu + vv)
                    en += w * n
                else:
                    new[(uu, vv)] += w
        mass = new
    return a1, a0, em, en, (zn, zt_, zf_)


P0_, Q0_, P1_, Q1_ = 0.06, 2 / 3, 0.015, 0.85
r0 = sprt_reads(P0_, Q0_, P1_, Q1_, P0_, Q0_)
r1 = sprt_reads(P0_, Q0_, P1_, Q1_, P1_, Q1_)
zn, zt7, zf7 = r1[4]
print('  每次读取的得分：未命中 %+.4f ; TP %+.4f ; FP %+.4f' % (zn, zt7, zf7))
print('  H0 下：P(判 H1)=%.4f ; E[命中]=%.2f ; E[读取]=%.1f' % (r0[0], r0[2], r0[3]))
print('  H1 下：P(判 H0)=%.4f ; E[命中]=%.3f ; E[读取]=%.1f' % (r1[1], r1[2], r1[3]))
a_, b_ = r0[0], r1[1]
kl_hits = kl_bern(Q1_, Q0_)
kl_reads = (1 - P1_) * zn + P1_ * Q1_ * zt7 + P1_ * (1 - Q1_) * zf7
print('  只看命中的检验在同样错误率下：E_1[命中] ≥ kl(1-%.4f, %.4f)/KL(0.85||2/3) = %.4f/%.5f = %.1f 个命中' % (
    b_, a_, kl_bern(1 - b_, a_), kl_hits, kl_bern(1 - b_, a_) / kl_hits))
print('  以读取为观测单位：每次读取的平均区分度 %.5f ; 下界 %.4f/%.5f = %.1f 次读取（精确值 %.1f）' % (
    kl_reads, kl_bern(1 - b_, a_), kl_reads, kl_bern(1 - b_, a_) / kl_reads, r1[3]))



h('E8 推论 1、命题 3 的口径与成组反例、零散核对')


def sprt_general(q0, q1, q, A, B, tol=1e-14):
    """任意边界的 SPRT：Λ ≥ A 判 H1，Λ ≤ B 判 H0（含等号，贴近边界时用分数精确比较）。q0、q1、A、B 用分数。"""
    rt, rf = q1 / q0, (1 - q1) / (1 - q0)
    zt, zf = math.log(rt), math.log(rf)
    up, lo = math.log(A), math.log(B)

    def cls(u, v):
        s_ = u * zt + v * zf
        if s_ >= up + 1e-9:
            return 1
        if s_ <= lo - 1e-9:
            return 0
        if lo + 1e-9 < s_ < up - 1e-9:
            return None
        lam = rt ** u * rf ** v
        return 1 if lam >= A else (0 if lam <= B else None)
    mass = {(0, 0): 1.0}
    p1 = p0 = em = 0.0
    qf = float(q)
    while sum(mass.values()) > tol:
        new = defaultdict(float)
        for (u, v), m in mass.items():
            for du, dv, pr in ((1, 0, qf), (0, 1, 1 - qf)):
                uu, vv = u + du, v + dv
                c = cls(uu, vv)
                w = m * pr
                if c is None:
                    new[(uu, vv)] += w
                    continue
                em += w * (uu + vv)
                if c == 1:
                    p1 += w
                else:
                    p0 += w
        mass = new
    return p1, p0, em


def wald_pair(q0, q1, al, be):
    """两个端点处的 Wald 近似（OC 取名义值）：(E_0, E_1)。"""
    return (kl_bern(1 - float(al), float(be)) / kl_bern(float(q0), float(q1)),
            kl_bern(1 - float(be), float(al)) / kl_bern(float(q1), float(q0)))


print('  [推论 1 的例子] q0=0.1、q1=0.2，α=β=0.2（边界 ±ln 4）：')
q0_, q1_, al_, be_ = Fr(1, 10), Fr(2, 10), Fr(2, 10), Fr(2, 10)
A_, B_ = (1 - be_) / al_, be_ / (1 - al_)
x1, _, e0_ = sprt_general(q0_, q1_, q0_, A_, B_)
_, y0, e1_ = sprt_general(q0_, q1_, q1_, A_, B_)
w0_, w1_ = wald_pair(q0_, q1_, al_, be_)
print('    实际 α\'=%.4f、β\'=%.4f（β\' 高于名义值 0.2）；精确 E0=%.3f、E1=%.3f ；Wald 近似 %.3f、%.3f' % (x1, y0, e0_, e1_, w0_, w1_))

print('  [推论 1 的反例] 把近似里的 OC 换成实际值、越界量取 0：q0=0.45、q1=0.90，边界 ±ln 4：')
q0_, q1_ = Fr(45, 100), Fr(90, 100)
x1, _, e0_ = sprt_general(q0_, q1_, q0_, A_, B_)
_, y0, e1_ = sprt_general(q0_, q1_, q1_, A_, B_)
up_, lo_ = math.log(A_), math.log(B_)
variant = (y0 * lo_ + (1 - y0) * up_) / kl_bern(0.9, 0.45)
w0_, w1_ = wald_pair(q0_, q1_, al_, be_)
print('    q1 处：实际 β\'=%.4f ；按实际 OC、越界量取 0 的近似 %.4f > 精确 %.4f ；按名义 OC 的 Wald 近似 %.4f' % (y0, variant, e1_, w1_))

print('  [推论 1 的参数扫描] q0<q1 取 k/20、相差至少 0.1，四组 (α,β)；两个端点各比一次：')
tot = bad = above = 0
grid = [Fr(k, 20) for k in range(1, 20)]
for al_, be_ in ((Fr(1, 10), Fr(1, 10)), (Fr(2, 10), Fr(2, 10)), (Fr(1, 20), Fr(1, 5)), (Fr(1, 5), Fr(1, 20))):
    A_, B_ = (1 - be_) / al_, be_ / (1 - al_)
    for i, q0_ in enumerate(grid):
        for q1_ in grid[i + 1:]:
            if q1_ - q0_ < Fr(1, 10):
                continue
            x1, _, e0_ = sprt_general(q0_, q1_, q0_, A_, B_, tol=1e-12)
            _, y0, e1_ = sprt_general(q0_, q1_, q1_, A_, B_, tol=1e-12)
            w0_, w1_ = wald_pair(q0_, q1_, al_, be_)
            tot += 2
            bad += (e0_ < w0_ - 1e-9) + (e1_ < w1_ - 1e-9)
            above += (x1 > float(al_) + 1e-12) or (y0 > float(be_) + 1e-12)
print('    比较 %d 次，精确值小于 Wald 近似 %d 次；其中有单个实际错误率高于名义值的参数 %d 组' % (tot, bad, above))

print('  [命题 3 的两种口径] π=1.5%，ρ_g=r=ρ_m=0.9：')
pi_, rg_, r_, rm_ = 0.015, 0.9, 0.9, 0.9
for N_, name in ((450, '可见集'), (224, '检查集')):
    ea, eb = rg_ * pi_ * N_, rg_ * r_ * rm_ * pi_ * N_
    za, zb = (1 - rg_ * pi_) ** N_, (1 - rg_ * r_ * rm_ * pi_) ** N_
    print('    %s %d 例：本章口径（读到即命中）期望 %.3f、零命中 %.4f（似然比 %.0f）；机制真正例口径期望 %.3f、零命中 %.4f（似然比 %.0f）' % (
        name, N_, ea, za, 1 / za, eb, zb, 1 / zb))
pb = rg_ * r_ * rm_ * pi_
print('    检查集、机制真正例口径：至少 1、2、3 个命中的概率 ' + '、'.join(
    '%.3f' % (1 - sum(math.comb(224, j) * pb ** j * (1 - pb) ** (224 - j) for j in range(k))) for k in (1, 2, 3)))
e_c = 0.85 * 0.9 * 0.9 * 0.015 * 450
print('    练习 11.2(c) 换成机制真正例口径：期望命中 0.6885×6.75=%.2f，每命中 36/%.3f=%.2f 次调用，随机抽每命中 %.1f，倍数 %.1f' % (
    e_c, e_c, 36 / e_c, 1 / (0.81 * 0.015), (1 / (0.81 * 0.015)) / (36 / e_c)))

print('  [命题 3 去掉“逐案独立”] 450 例两两成组，组内是否为机制正例相同，路由对每例独立：')
g_ = 1 - pi_ * (1 - (1 - rg_) ** 2)
print('    每组零命中 %.5f ；225 组全零 %.4f（似然比 %.1f）；期望命中仍是 %.3f' % (g_, g_ ** 225, 1 / g_ ** 225, 450 * pi_ * rg_))

print('  [最少命中数] 2/3 门槛表之外的示例（0.5 对 0.8，边界 ln 9）：全是 TP 要 %d 个，全是 FP 要 %d 个' % (
    math.ceil(math.log(9) / math.log(1.6)), math.ceil(math.log(9) / math.log(2.5))))
print('  [预算的不包含口径] 4000-815-2240=%d ；扣掉第一周的 889 次后余 %d 次' % (4000 - 815 - 2240, 4000 - 815 - 2240 - 889))
