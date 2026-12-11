#!/usr/bin/env python3
"""第 11 章全部数字的核对脚本。用 python3 -B 运行，输出写到同目录 ch11.out。

口径与假设逐段注明；"示意假设" 表示仓库未提供、本章为演示结构而设的数。
"""
import math
from fractions import Fraction
import numpy as np
from scipy import special, stats


def h(title):
    print('\n======== %s ========' % title)


def kill_prob(pi, batches=(48, 96, 192, 90), verbose=False):
    alive, killed, rows = 1.0, 0.0, []
    for b in batches:
        z = (1 - pi) ** b
        contrib = alive * z
        killed += contrib
        rows.append((b, z, alive, contrib, killed))
        alive *= (1 - z)
    if verbose:
        for b, z, a, c, k in rows:
            print('    批量 %3d: z=(1-π)^%d=%.4f ; 走到这批的概率=%.4f ; 本批误杀贡献=%.4f ; 累计=%.4f' % (b, b, z, a, c, k))
        print('    四批全部有命中(走完)的概率=%.4f' % alive)
    return killed


# ---------------------------------------------------------------- 小世界 A
h('小世界 A：空手而归有多常见（口径：每批独立随机抽，命中即改对，只算整批零命中这一种停法）')
print('  试读后剩余 450-24 = %d 例，切成 48+96+192+90 = %d' % (450 - 24, 48 + 96 + 192 + 90))
for pi in (0.01, 0.015, 0.03, 0.05):
    n95 = math.ceil(math.log(0.05) / math.log(1 - pi))
    print('  π=%.3f: 48 例零命中=%.3f ; 95%% 把握至少 1 例需读 n=%d ; 误杀=%.3f ; 48 例期望命中=%.2f' % (
        pi, (1 - pi) ** 48, n95, kill_prob(pi), 48 * pi))
print('  π=1.5% 逐批展开:')
kill_prob(0.015, verbose=True)
print('  ln0.05/ln0.985 = %.2f' % (math.log(0.05) / math.log(0.985)))
print('  0/48 单侧 95%% 上界 1-0.05^(1/48) = %.4f ; 三法则 3/48 = %.4f' % (1 - 0.05 ** (1 / 48), 3 / 48))
print('  若真实发生率 5%%，48 例零命中概率 = %.3f（>0.05，故 0/48 排除不了 5%%）' % (0.95 ** 48))

# ---------------------------------------------------------------- 小世界 B
h('小世界 B：零命中批次的证据量')
p_zero = 0.985 ** 48
lr = 1 / p_zero
print('  P(0/48 | 有用且 π=1.5%%)=%.4f ; P(0/48 | 从不触发)=1 ; 似然比=%.3f ; log2=%.3f 比特' % (p_zero, lr, math.log2(lr)))
for prior in (0.5, 0.8):
    post = prior * p_zero / (prior * p_zero + (1 - prior))
    print('  先验 P(有用)=%.1f → 0/48 后 P(有用)=%.3f' % (prior, post))
# 去前提反例：触发率与精确率在先验里相关
good, bad = (0.015, 0.9), (0.06, 0.3)
lg, lb = (1 - good[0]) ** 48, (1 - bad[0]) ** 48
print('  反例(示意假设)：好机制 π=1.5%% q=0.9 ; 坏机制 π=6%% q=0.3 ; 各占先验一半')
print('    P(0/48|好)=%.4f P(0/48|坏)=%.4f ; 后验 P(好)=%.3f ; q 的后验均值 %.3f (先验均值 %.3f)' % (
    lg, lb, lg / (lg + lb), (lg * 0.9 + lb * 0.3) / (lg + lb), 0.6))

# ---------------------------------------------------------------- 小世界 C
h('小世界 C：换一种抽法（示意假设：载体占 10%，机制正例全在载体内）')
pin = 0.015 / 0.10
print('  载体内发生率 = 0.015/0.10 = %.3f' % pin)
print('  载体内读 24 例零命中 = 0.85^24 = %.4f ; 期望命中 %.2f ; 至少 2 个命中概率 %.3f' % (
    0.85 ** 24, 24 * pin, 1 - 0.85 ** 24 - 24 * 0.15 * 0.85 ** 23))
print('  每命中调用：随机 1/0.015=%.1f ; 载体 1/0.15=%.1f ; 倍数 %.1f' % (1 / 0.015, 1 / 0.15, 0.15 / 0.015))
print('  随机读 24 例零命中 = 0.985^24 = %.3f' % (0.985 ** 24))

# ---------------------------------------------------------------- 小世界 D 与 SPRT
h('小世界 D：一条序贯轨迹（0.5 vs 0.8，α=β=0.1）')
up, lo = math.log(0.9 / 0.1), math.log(0.1 / 0.9)
tp, fp = math.log(0.8 / 0.5), math.log(0.2 / 0.5)
print('  上界 ln9=%.4f 下界 %.4f ; TP %+.4f FP %+.4f' % (up, lo, tp, fp))
s, traj = 0.0, []
for c in 'TTFTTTTT':
    s += tp if c == 'T' else fp
    traj.append(round(s, 4))
print('  TTFTTTTT 累计:', traj)
print('  全 TP 越上界需 %d 个 ; 全 FP 越下界需 %d 个' % (math.ceil(up / tp), math.ceil(-lo / -fp)))
print('  一个 FP 抵消 %.2f 个 TP' % (-fp / tp))

h('SPRT 表（Wald 近似 + 20000 次模拟，种子 9；正文的精确值列见 ch11_exact.py 的 E1 节）')


def sprt(p0, p1, a=0.1, b=0.1, rng=None):
    up, lo = math.log((1 - b) / a), math.log(b / (1 - a))
    s1, s0 = math.log(p1 / p0), math.log((1 - p1) / (1 - p0))
    res = {}
    for truth in (p0, p1):
        n_tot = acc1 = 0
        for _ in range(20000):
            llr, n = 0.0, 0
            while lo < llr < up:
                llr += s1 if rng.random() < truth else s0
                n += 1
            n_tot += n
            acc1 += llr >= up
        res[truth] = (n_tot / 20000, acc1 / 20000)
    w1 = ((1 - b) * up + b * lo) / (p1 * s1 + (1 - p1) * s0)
    w0 = (a * up + (1 - a) * lo) / (p0 * s1 + (1 - p0) * s0)
    return s1, s0, w0, w1, res


rng = np.random.default_rng(9)
for p0, p1 in ((0.5, 0.8), (0.6, 0.8), (2 / 3, 0.8), (2 / 3, 0.85)):
    s1, s0, w0, w1, res = sprt(p0, p1, rng=rng)
    print('  %.3f vs %.2f: TP %+.4f FP %+.4f ; Wald E[M|H0]=%.1f E[M|H1]=%.1f ; 模拟 %.1f / %.1f (H0 下误收 %.3f, H1 下接受 %.3f) ; 全TP需 %d, 全FP需 %d' % (
        p0, p1, s1, s0, w0, w1, res[p0][0], res[p1][0], res[p0][1], res[p1][1],
        math.ceil(up / s1), math.ceil(-lo / -s0)))
print('  （模拟值受种子影响；正文表格用 ch11_exact.py 的精确值，不用模拟值）')
# 固定样本精确检验 2/3 vs 0.85
best = None
for n in range(1, 80):
    for c in range(n + 1):
        a_ = stats.binom.sf(c - 1, n, 2 / 3)
        pw = stats.binom.sf(c - 1, n, 0.85)
        if a_ <= 0.1 and pw >= 0.9:
            best = (n, c, a_, pw)
            break
    if best:
        break
print('  固定样本精确检验(2/3 vs 0.85, α=β=0.1): n=%d, TP>=%d 拒 H0 ; 实际 α=%.3f 功效=%.3f' % best)
z23 = math.log(0.85 / (2 / 3))
print('  试读 +2TP/0FP 在 2/3 vs 0.85 上: LLR=%.4f, 占上界 %.1f%%' % (2 * z23, 100 * 2 * z23 / up))
print('  试读 +2TP/0FP 在 0.5 vs 0.8 上: LLR=%.4f, 占上界 %.1f%%' % (2 * tp, 100 * 2 * tp / up))
print('  期望命中：visible 450×1.5%%=%.2f ; check 224×1.5%%=%.2f ; 合计 %.2f' % (450 * .015, 224 * .015, 674 * .015))
print('  随机抽要攒够 16.9 个命中需 %.0f 例；20.3 个需 %.0f 例' % (16.9 / .015, 20.3 / .015))

# ---------------------------------------------------------------- 偷看
h('偷看：每 20 个观测按 α=0.05 双侧 z 检验一次（零假设下的高斯随机游走，10 万次，种子 1）')
rng = np.random.default_rng(1)
peek = []
for looks in (1, 5, 10, 20):
    x = rng.normal(size=(100000, looks * 20))
    cs = np.cumsum(x, axis=1)
    idx = (np.arange(1, looks + 1) * 20) - 1
    z = cs[:, idx] / np.sqrt(idx + 1)
    peek.append(round(float((np.abs(z) > 1.96).any(axis=1).mean()), 3))
print('  看 1/5/10/20 次的总第一类错误:', peek)
print('  符号检验：3:0 单侧 p=%.4f ; 4:0 p=%.4f ; 5:0 p=%.4f ; 2:0 单侧 p=%.2f' % (0.5 ** 3, 0.5 ** 4, 0.5 ** 5, 0.5 ** 2))

# ---------------------------------------------------------------- 路由算术
h('载体路由算术（报告 01 第 5 节的口径：路由列标出占比 s，覆盖机制正例的比例 ρ_g；N=450, π=1.5%）')
N, pi = 450, 0.015
for s_, rg in ((0.10, 0.9), (0.05, 0.9), (0.10, 0.6), (0.15, 0.95)):
    calls = s_ * N
    hits = rg * pi * N
    print('  s=%.2f ρ_g=%.2f: 调用 %.1f ; 期望命中 %.2f ; 每命中调用 %.2f (随机 %.1f) ; 倍数 ρ_g/s=%.1f' % (
        s_, rg, calls, hits, s_ / (rg * pi), 1 / pi, rg / s_))
print('  路由闭合零命中 (1-πρ_g)^N = %.4f ; 其中本批根本无机制正例 (1-π)^N = %.4f' % ((1 - pi * 0.9) ** N, (1 - pi) ** N))

h('看不见的漏召回（报告 02 的 3.5 节口径：载体流行率 0.15、误触发 0.05、r=ρ_m=0.9、N=450）')
for rg in (0.9, 0.7):
    calls = N * (0.15 * rg + 0.85 * 0.05)
    print('  ρ_g=%.1f: 机制召回上限 %.3f ; 调用 %.1f ; 无声丢失占机制正例 %.3f' % (rg, rg * 0.81, calls, (1 - rg) * 0.81))
print('  路由判负案随机抽检要把上界压到 0.5%%：n >= ln0.05/ln0.995 = %.1f' % (math.log(0.05) / math.log(0.995)))


def hyper_hit(pop, bad, draw):
    return 1 - math.comb(pop - bad, draw) / math.comb(pop, draw)


for d in (3, 5):
    for n_ in (15, 30):
        print('  55 个残余漏判中 %d 个被路由漏掉，抽 %d 例至少撞见 1 个：超几何 %.3f ; 有放回近似 %.3f' % (
            d, n_, hyper_hit(55, d, n_), 1 - (1 - d / 55) ** n_))
for d in (3, 5, 7):
    print('  试读 12 个目标从 55 个漏判随机取，机制管 %d 例，一个都不在试读里: %.3f' % (d, 1 - hyper_hit(55, d, 12)))

# ---------------------------------------------------------------- 信息价值
h('信息价值：Beta–二项（均匀先验，2:1 下每个未来命中的净值 max(0,3q̄-2)）')


def betabin(n, k, a, b):
    return math.comb(n, k) * special.beta(a + k, b + n - k) / special.beta(a, b)


def evsi(a, b, n, verbose=False):
    now = max(0.0, 3 * a / (a + b) - 2)
    after = 0.0
    for k in range(n + 1):
        pr = betabin(n, k, a, b)
        m = (a + k) / (a + b + n)
        v = max(0.0, 3 * m - 2)
        after += pr * v
        if verbose:
            print('    %d 个 TP: 预测概率 %.4f ; 后验均值 %.4f ; 净值 %.4f' % (k, pr, m, v))
    return now, after, after - now


def tail(a, b, x):
    return stats.beta.sf(x, a, b)


print('  Beta(3,1): 均值 %.3f ; P(q>2/3)=%.4f ; P(q>0.8)=%.4f' % (0.75, tail(3, 1, 2 / 3), tail(3, 1, 0.8)))
now, after, ev = evsi(3, 1, 4, verbose=True)
print('  现在=%.4f ; 读 4 个命中后=%.4f ; EVSI=%.4f/未来命中 ; ×6.75=%.3f' % (now, after, ev, ev * 6.75))
print('  读 4 个命中在路由下调用: %.1f–%.1f' % (4 * 0.10 / (0.9 * 0.015), 4 / 0.15))
print('  EVSI(n)，Beta(3,1)，n=1..8:', ', '.join('%.4f' % evsi(3, 1, n)[2] for n in range(1, 9)))
for t_, f_ in ((5, 3), (6, 0), (6, 1)):
    print('  试读 %d TP/%d FP: P(q>2/3)=%.3f ; P(q>0.8)=%.3f ; 后验均值 %.3f' % (
        t_, f_, tail(t_ + 1, f_ + 1, 2 / 3), tail(t_ + 1, f_ + 1, 0.8), (t_ + 1) / (t_ + f_ + 2)))
print('  反例：读 1 个命中、Beta(9,1)（试读 8:0）：', 'EVSI=%.4f' % evsi(9, 1, 1)[2])
# 部署的总价值：路由闭合 visible
for rg, s_ in ((0.9, 0.10),):
    hits = rg * pi * N
    print('  路由闭合 visible：期望命中 %.2f × 净值 0.25 = 期望 L 下降 %.3f ; 调用 %.0f ; 每调用 %.4f' % (
        hits, hits * 0.25, s_ * N, hits * 0.25 / (s_ * N)))

# ---------------------------------------------------------------- 三本账
h('三本账')
print('  调用：4000-815=%d ; 面板一轮 visible 450-45=%d + check 224-22=%d = %d ; 可做 %.2f 轮' % (
    4000 - 815, 450 - 45, 224 - 22, 405 + 202, 3185 / 607))
for need, acc in ((8, 0.8), (8, 0.65), (10, 0.8)):
    print('  提问上限 12 留 1 次交付(11 次可用于采用)，需 %d 次采用、接受率 %.2f：够用概率 %.3f' % (
        need, acc, stats.binom.sf(need - 1, 11, acc)))
print('  稀有机制在检查集上零命中：按每个正例 1.5%% 计（正文不用这个口径） 0.985^44=%.3f ; 按每案 1.5%% 计 0.985^224=%.3f' % (
    0.985 ** 44, 0.985 ** 224))
print('  报告 02 的 3.4 节：PURIFY 每调用收益 q0=0.4,σ=0.9,η=0.85 → %.3f ; q0=0.625,σ=0.9,η=0.8 → %.3f' % (
    0.9 * 0.4 - 2 * 0.15 * 0.6, 0.9 * 0.625 - 2 * 0.2 * 0.375))
print('  V6 粗口径：(72-61)/(2618-815) = %.4f L/调用' % ((72 - 61) / (2618 - 815)))

# ---------------------------------------------------------------- 练习 L2
h('练习 L2')
pi2 = 0.02
print('(a) π=2%%: 48 例零命中 %.4f ; 误杀 %.3f ; 95%% 至少一例需 n=%d ; 0/48 上界 %.4f' % (
    0.98 ** 48, kill_prob(pi2), math.ceil(math.log(0.05) / math.log(0.98)), 1 - 0.05 ** (1 / 48)))
kill_prob(pi2, verbose=True)
tp6, fp6 = math.log(0.8 / 0.6), math.log(0.2 / 0.4)
s, traj, cross = 0.0, [], None
for i, c in enumerate('TTTFTTTTTT', 1):
    s += tp6 if c == 'T' else fp6
    traj.append(round(s, 4))
    if cross is None and s >= up:
        cross = i
print('(b) 0.6 vs 0.8 TTTFTTTTTT:', traj, '越线位置', cross)
s2 = s
extra = []
while s2 < up:
    s2 += tp6
    extra.append(round(s2, 4))
print('    之后若全是 TP，继续:', extra, '即第 %d 个命中越线' % (10 + len(extra)))
s_, rg, r_, rm = 0.08, 0.85, 0.9, 0.9
print('(c) s=0.08 ρ_g=0.85: 调用 %.1f ; 期望命中 %.3f ; 每命中调用 %.3f ; 倍数 %.2f ; 召回上限 %.4f ; 无声丢失 %.4f' % (
    s_ * N, rg * pi * N, s_ / (rg * pi), rg / s_, rg * r_ * rm, (1 - rg) * r_ * rm))
print('    对照随机每命中调用 %.1f' % (1 / pi))
print('(d) Beta(4,1): 均值 %.3f ; P(q>2/3)=%.4f ; P(q>0.8)=%.4f' % (0.8, tail(4, 1, 2 / 3), tail(4, 1, 0.8)))
now, after, ev = evsi(4, 1, 4, verbose=True)
print('    现在=%.4f ; 读 4 个后=%.4f ; EVSI=%.4f ; ×6.75=%.3f' % (now, after, ev, ev * 6.75))
print('    精确分数: (2/3)^4=%s, 0.8^4=%s' % (Fraction(2, 3) ** 4, Fraction(4, 5) ** 4))

# ---------------------------------------------------------------- 练习 L3（示意假设逐条标注）
h('练习 L3（V8 结束：已用 2240，剩 1760；盲测提问剩 5 次为示意假设）')
W = (450 - 49) + (224 - 27)
S = 45 + 22
P = 21 + 10
R = 24 * 2   # 示意假设：面板一次复读 24 例（多题合批，一案一次调用）+ 提纯列复读 24 例
E = 15
total = W + S + P + R + E
print('  W=401+197=%d ; S=45+22=%d ; P=21+10=%d ; R=2×24=%d ; E=%d ; 合计 %d ; 占 1760 的 %.1f%% ; 余 %d' % (
    W, S, P, R, E, total, 100 * total / 1760, 1760 - total))
print('  S 在 check 的期望补读 224×0.10=%.1f ; 期望路由命中 224×1.5%%×0.9=%.2f ; 零命中 (1-0.0135)^224=%.3f' % (
    224 * 0.10, 224 * 0.015 * 0.9, (1 - 0.0135) ** 224))
print('  S 在 visible 的期望命中 %.2f' % (0.9 * 0.015 * 450))
# 提纯 P 的示意：q0=15/21，σ=0.9，η=0.8
q0 = 15 / 21
for sig, eta in ((0.9, 0.8), (1.0, 2 / 3), (14 / 15, 0.5)):
    tp_, fp_ = sig * 15, (1 - eta) * 6
    print('  P 提纯(σ=%.3f, η=%.3f): 留 TP %.1f FP %.1f ; 边际精确率 %.3f ; 相对不采用 ΔL=%.1f ; 每调用(21 次) %.3f' % (
        sig, eta, tp_, fp_, tp_ / (tp_ + fp_), 2 * fp_ - tp_, (tp_ - 2 * fp_) / 21))
print('  不提纯直接并入: ΔL = 2×6-15 = %d ; 边际精确率 %.3f' % (2 * 6 - 15, 15 / 21))
print('  V8 精确率余量：visible 41/8 → floor(41/4)-8=%d ; check 22/5 → floor(22/4)-5=%d' % (41 // 4 - 8, 22 // 4 - 5))
for k, acc in ((3, 0.8),):
    print('  4 问中 3 个机制各按接受率 0.8、S 视作必过：全过概率 %.3f ; 至少一个被拒 %.3f' % (acc ** k, 1 - acc ** k))
print('  E 抽 15 例，d=3 时漏看概率 %.3f ; d=5 时 %.3f' % (1 - hyper_hit(55, 3, 15), 1 - hyper_hit(55, 5, 15)))

h('补充：V8 落差、打包性价比、路由闭合零命中的似然比')
print('  V8 visible 41/8/55: 精确率 %.4f 召回 %.4f ; check 22/5/22: 精确率 %.4f 召回 %.4f' % (41/49, 41/96, 22/27, 22/44))
print('  V8 落差：精确率 %.4f ; 召回 %.4f' % (41/49 - 22/27, 41/96 - 22/44))
print('  若 S 在 visible +6 TP/0 FP、check 不变：visible 精确率 %.4f 召回 %.4f ; 落差 精确率 %.4f 召回 %.4f' % (
    47/55, 47/96, 47/55 - 22/27, 47/96 - 22/44))
# 示意算例参数，与 ../lit5_q5_budget.py 相同（成功概率×(ΔTP-2ΔFP)）
val = dict(W=0.6 * (8 - 2 * 3), S_ocr=0.8 * 5, S_scale=0.5 * (3 - 2), P=0.7 * 4, C=0.0)
cost = dict(W=405 + 48, S_ocr=67, S_scale=45, P=36, C=202)
for k in val:
    print('  示意算例 %s: 期望 L 下降 %.2f / 调用 %d = %.4f' % (k, val[k], cost[k], val[k] / cost[k]))
b = ('W', 'S_ocr', 'C')
print('  打包 W+S_ocr+C: %.2f / %d = %.4f' % (sum(val[k] for k in b), sum(cost[k] for k in b), sum(val[k] for k in b) / sum(cost[k] for k in b)))
pz = (1 - 0.015 * 0.9) ** 450
print('  路由闭合零命中概率 %.5f ; 对“本人口无可收割”的似然比 1/%.5f = %.0f' % (pz, pz, 1 / pz))
print('  V8 check 余量：22/5 → 0 ; 若 P 在 check 上 +3TP/+0FP → 25/5 → floor(25/4)-5 = %d' % (25 // 4 - 5))
print('  SPRT 0.5 vs 0.8：E1[z]=%.4f E0[z]=%.4f' % (0.8 * tp + 0.2 * fp, 0.5 * tp + 0.5 * fp))
print('  Kaufmann 等 2016 式 (3) 的放松版下界：log(1/(2.4·0.1))/KL(0.85||2/3) = %.2f' % (
    math.log(1 / 0.24) / (0.85 * math.log(0.85 / (2 / 3)) + 0.15 * math.log(0.15 / (1 / 3)))))

h('补充 2：陷阱与 L3 的零散数字')
print('  常见机制(触发率 20%%) 48 例零命中 0.8^48 = %.2e' % (0.8 ** 48))
print('  S 不依赖 W、改随机抽 67 次的期望命中 %.2f ; 依赖 W 路由后 visible+check 期望命中 %.2f' % (67 * 0.015, 0.9 * 0.015 * (450 + 224)))
print('  平均分配 1760/5 = %.0f ; 随机读 352 例的期望命中 %.2f' % (1760 / 5, 352 * 0.015))
print('  L3 合计 759 + 最终复读 50 = %d ; 占 %.1f%% ; 余 %d' % (759 + 50, 100 * 809 / 1760, 1760 - 809))
sv, sc = math.ceil(0.15 * 450), math.ceil(0.15 * 224)
print('  若载体占比 15%%：S = %d + %d = %d（比 67 多 %d）; 总计 %d' % (sv, sc, sv + sc, sv + sc - 67, 809 + sv + sc - 67))
print('  P 达 80%%：保留 15 TP 时 FP ≤ floor(15/4) = %d ; 丢 1 TP 时 FP ≤ floor(14/4) = %d' % (15 // 4, 14 // 4))
print('  E 找到 1 个路由漏判时的粗估：残余漏判中被漏比例 ≈ 1/15 ⇒ 55 个中约 %.1f 个' % (55 / 15))

h('补充 3：正文零散算术')
print('  随机读攒 8 个命中平均需 8/0.015 = %.1f 例' % (8 / 0.015))
print('  路由列另起一轮：450+45 = %d 次 ; 每命中 %.1f 次' % (450 + 45, 495 / (0.9 * 0.015 * 450)))
print('  ρ_g 0.9→0.7：调用 %.1f→%.1f，省 %.1f 次 ; 无声丢失多 %.1f 个百分点' % (
    450 * (0.15 * 0.9 + 0.85 * 0.05), 450 * (0.15 * 0.7 + 0.85 * 0.05),
    450 * (0.15 * 0.2), 100 * (0.3 - 0.1) * 0.81))
print('  一个 FP 抵消 TP 数：0.6 vs 0.8 → %.2f' % (math.log(2) / math.log(4 / 3)))
print('  P 整数条件 FP ≤ floor(TP/4)：', {tp_: tp_ // 4 for tp_ in (15, 14, 13, 12, 11)}, '; 12/15=%.3f 13/16=%.4f' % (12 / 15, 13 / 16))
