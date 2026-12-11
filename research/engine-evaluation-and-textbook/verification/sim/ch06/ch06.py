"""第 6 章全部新增数字。运行：python3 -B ch06.py > ch06.out"""
import math
import random
import sys
from math import comb

import numpy as np
from scipy import optimize, stats

sys.path.insert(0, str(__import__('pathlib').Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')) / 'cli' / 'iteration'))
from ceiling_statistics import lower_bound, upper_bound, tail_at_least  # noqa: E402


def h(t):
    print('\n======== ' + t + ' ========')


# ------------------------------------------------------------------ 小世界 A
h('A1 三位读员，单人正确率 0.8')
p, rho = 0.8, 0.683
ind3 = p ** 3 + 3 * p * p * (1 - p)
print('独立多数决 = 0.8^3 + 3*0.8^2*0.2 = %.3f + %.3f = %.4f' % (p ** 3, 3 * p * p * (1 - p), ind3))
print('共同盲区 ρ=0.683: 0.683*0.8 + 0.317*0.896 = %.4f + %.4f = %.4f' % (rho * p, (1 - rho) * ind3, rho * p + (1 - rho) * ind3))
print('读员无穷多上限 = %.4f ; 错误地板 ρ(1-p) = %.4f' % (rho * p + (1 - rho), rho * (1 - p)))


def maj_indep(k, p):
    return sum(comb(k, j) * p ** j * (1 - p) ** (k - j) for j in range(k // 2 + 1, k + 1))


for k in (3, 5, 9, 25, 101):
    print('  k=%3d 独立多数决=%.4f  共同盲区(ρ=0.683)=%.4f' % (k, maj_indep(k, p), rho * p + (1 - rho) * maj_indep(k, p)))
# 抄袭模型下两读员“答对”指示量的相关系数 = ρ
both = rho * p + (1 - rho) * p * p
print('抄袭模型: P(两人都对)=%.4f, 相关系数=(P-p^2)/(p(1-p))=%.4f' % (both, (both - p * p) / (p * (1 - p))))
# 去掉“强于掷硬币”前提
for k in (3, 25, 101):
    print('  p=0.45 独立 k=%d 多数决=%.4f' % (k, maj_indep(k, 0.45)))
print('有效票数:', {k: round(k / (1 + (k - 1) * rho), 3) for k in (2, 3, 5, 10)}, '上限 %.3f' % (1 / rho))
print('有效票数 ρ=0.2:', {k: round(k / (1 + (k - 1) * 0.2), 3) for k in (2, 3, 5, 10)}, '上限 %.1f' % (1 / 0.2))

h('A2 十案例逐案表')
# 真相 y：案例 1-4 为正，5-10 为负。参考标签 = 真相，只有案例 4 被错标为 0。
y = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0]
ref = [1, 1, 1, 0, 0, 0, 0, 0, 0, 0]
A = [0, 0, 1, 1, 0, 0, 0, 0, 0, 0]   # 主程序所用读员：漏看 1、2
B = list(A)                          # 同源读员：同样漏看 1、2
A2 = list(A)                         # 第三位同源读员
C = [1, 1, 1, 1, 0, 0, 1, 1, 0, 0]   # 异源读员：误报 7、8
D = [1, 1, 1, 1, 1, 1, 0, 0, 0, 0]   # 另一位异源读员：误报 5、6
E = [1, 1, 1, 1, 0, 0, 0, 0, 1, 1]   # 再一位异源读员：误报 9、10
for name, r in [('A', A), ('B', B), ('C', C), ('D', D), ('E', E)]:
    print('  读员 %s 对真相正确数 = %d/10' % (name, sum(a == b for a, b in zip(r, y))))


def maj(*rs):
    return [1 if sum(v) >= 2 else 0 for v in zip(*rs)]


for title, rs in [('同源三票 A,B,A2', (A, B, A2)), ('两同源+一异源 A,B,C', (A, B, C)),
                  ('三位异源 C,D,E', (C, D, E)), ('A + 两异源 C,D', (A, C, D))]:
    m = maj(*rs)
    print('  %s 多数决对真相正确数 = %d/10 ; 错在 %s' % (title, sum(a == b for a, b in zip(m, y)),
                                                  [i + 1 for i in range(10) if m[i] != y[i]]))
agree = lambda r1, r2: sum(a == b for a, b in zip(r1, r2))
print('  A-B 一致 %d/10, A-C 一致 %d/10' % (agree(A, B), agree(A, C)))


def kappa(r1, r2):
    n = len(r1); po = agree(r1, r2) / n
    p1, p2 = sum(r1) / n, sum(r2) / n
    pe = p1 * p2 + (1 - p1) * (1 - p2)
    return (po - pe) / (1 - pe)


print('  κ(A,B)=%.3f  κ(A,C)=%.3f' % (kappa(A, B), kappa(A, C)))


def triage(program, opinion):
    out = {}
    for i in range(10):
        if program[i] != ref[i]:
            b = 'REFERENCE_SUSPECT' if opinion[i] == program[i] else 'PROGRAM_ERROR'
        else:
            b = 'CONFIRMED' if opinion[i] == ref[i] else 'CONTESTED'
        out.setdefault(b, []).append(i + 1)
    return out


print('  程序=A, 意见=B:', triage(A, B))
print('  程序=A, 意见=C:', triage(A, C))

# ------------------------------------------------------------------ 小世界 B
h('B 票数直方图')
hist = np.array([534, 25, 31, 14, 16, 140], float); N = hist.sum(); ks = np.arange(6)


def mix(ws, ths):
    return sum(w * stats.binom.pmf(ks, 5, t) for w, t in zip(ws, ths))


def fit(nll, bounds, seed=7, tries=40):
    random.seed(seed); best = None
    for _ in range(tries):
        s = [random.uniform(*b) for b in bounds]
        r = optimize.minimize(nll, s, bounds=bounds, method='L-BFGS-B')
        if best is None or r.fun < best.fun:
            best = r
    return best


r2 = fit(lambda x: -float(np.sum(hist * np.log(mix([x[0], 1 - x[0]], [x[1], x[2]]) + 1e-300))),
         [(0.01, 0.99), (1e-4, 0.5), (0.5, 1 - 1e-4)])
w, tn, tp = r2.x
e2 = N * mix([w, 1 - w], [tn, tp])
G = 2 * hist * np.log(hist / e2)
print('二类: w_neg=%.4f th_neg=%.4f th_pos=%.4f' % (w, tn, tp))
print('  期望', np.round(e2, 2), '  G2 分格贡献', np.round(G, 2), ' 合计 G2=%.2f p=%.2e' % (G.sum(), stats.chi2.sf(G.sum(), 2)))
# 用四位小数手算
wr, tnr, tpr = 0.7744, 0.0287, 0.9431
for k in (1, 2, 3):
    a = wr * comb(5, k) * tnr ** k * (1 - tnr) ** (5 - k)
    b = (1 - wr) * comb(5, k) * tpr ** k * (1 - tpr) ** (5 - k)
    print('  手算 k=%d: 负类项 %.6f + 正类项 %.6f = %.6f, ×760 = %.2f ; 2·O·ln(O/E)=%.2f' % (
        k, a, b, a + b, 760 * (a + b), 2 * hist[k] * math.log(hist[k] / (760 * (a + b)))))


def nll3(x):
    w0, w1, e, a = x
    if w0 + w1 >= 1:
        return 1e9
    return -float(np.sum(hist * np.log(mix([w0, w1, 1 - w0 - w1], [e, 1 - e, a]) + 1e-300)))


r3 = fit(nll3, [(0.3, 0.9), (0.05, 0.4), (1e-4, 0.2), (0.05, 0.95)])
w0, w1, e, a = r3.x; w2 = 1 - w0 - w1
e3 = N * mix([w0, w1, w2], [e, 1 - e, a])
G3 = 2 * hist * np.log(hist / e3)
print('三类对称: 清晰负=%.4f 清晰正=%.4f 模糊=%.4f e=%.4f a=%.4f' % (w0, w1, w2, e, a))
print('  期望', np.round(e3, 1), ' G2=%.2f p=%.3f' % (G3.sum(), stats.chi2.sf(G3.sum(), 1)))
print('  模糊类人数 ≈ %.1f ; 净水 674 中模糊类期望数(0 票+5 票) = %.2f' % (
    w2 * N, sum(N * w2 * stats.binom.pmf(k, 5, a) for k in (0, 5))))
for k in (0, 5):
    parts = [w0 * stats.binom.pmf(k, 5, e), w1 * stats.binom.pmf(k, 5, 1 - e), w2 * stats.binom.pmf(k, 5, a)]
    s = sum(parts)
    print('  %d 票案例的后验: 清晰负 %.5f 清晰正 %.5f 模糊 %.5f' % (k, parts[0] / s, parts[1] / s, parts[2] / s))
print('  模糊类多数判有责概率 P(Bin(5,a)>=3)=%.4f' % stats.binom.sf(2, 5, a))
# 自由三类（饱和）
def nll5(x):
    w0_, w1_, t0, t1, t2 = x
    if w0_ + w1_ >= 1:
        return 1e9
    return -float(np.sum(hist * np.log(mix([w0_, w1_, 1 - w0_ - w1_], [t0, t1, t2]) + 1e-300)))
r5 = fit(nll5, [(0.3, 0.9), (0.05, 0.4), (1e-6, 0.1), (0.9, 1 - 1e-6), (0.1, 0.9)])
e5 = N * mix([r5.x[0], r5.x[1], 1 - r5.x[0] - r5.x[1]], r5.x[2:])
print('  自由三类(5 参数): 期望', np.round(e5, 1), ' G2=%.2f' % (2 * np.sum(hist * np.log(hist / e5))))

h('B2 79.03% 推断链')
num = sum(k * hist[k] for k in (3, 4, 5)); den = sum(k * hist[k] for k in range(6))
print('可交换期望精确率 = %d/%d = %.4f' % (num, den, num / den))
print('lane01 争议案判有责 = 49-44 + 13 = %d / 26 = %.4f' % (49 - 44 + 13, 18 / 26))
q = (25 * 1 / 5 + 31 * 2 / 5) / 86
print('可交换下 P(判有责且多数否决|争议案) = %.4f, 期望 %.2f, P(X>=13)=%.2e' % (q, 26 * q, stats.binom.sf(12, 26, q)))
maj_pos_share = (14 + 16) / 86
M = 44 + 26 * maj_pos_share
print('若 check 争议案的多数决正例比例同全池 30/86=%.4f: M≈%.2f, 理想程序测得精确率≈49/M=%.4f' % (maj_pos_share, M, 49 / M))

h('B3 674/674 全同的概率（lane01 为独立第 6 人）')
# 二类
post0 = np.array([w * (1 - tn) ** 5, (1 - w) * (1 - tp) ** 5]); post0 /= post0.sum()
post5 = np.array([w * tn ** 5, (1 - w) * tp ** 5]); post5 /= post5.sum()
pa0 = post0[0] * (1 - tn) + post0[1] * (1 - tp); pa5 = post5[0] * tn + post5[1] * tp
print('二类: 0 票案同意概率 %.5f, 5 票案 %.5f, 674 全同 = %.2e' % (pa0, pa5, pa0 ** 534 * pa5 ** 140))
p0 = np.array([w0 * (1 - e) ** 5, w1 * e ** 5, w2 * (1 - a) ** 5]); p0 /= p0.sum()
p5 = np.array([w0 * e ** 5, w1 * (1 - e) ** 5, w2 * a ** 5]); p5 /= p5.sum()
qa0 = p0[0] * (1 - e) + p0[1] * e + p0[2] * (1 - a)
qa5 = p5[0] * e + p5[1] * (1 - e) + p5[2] * a
print('三类对称: 0 票案同意概率 %.5f, 5 票案 %.5f, 674 全同 = %.2e' % (qa0, qa5, qa0 ** 534 * qa5 ** 140))

# ------------------------------------------------------------------ 形式化
h('F1 指标互换反例')
# 程序不等于真相：check 上假设程序 = 真相但再多判 3 个真负例
print('命题 1 反例在正文用手算')

h('F2 两位标注者不可辨识')
def joint2(pi, se1, sp1, se2, sp2):
    t = {}
    for v1 in (0, 1):
        for v2 in (0, 1):
            pos = pi * (se1 if v1 else 1 - se1) * (se2 if v2 else 1 - se2)
            neg = (1 - pi) * ((1 - sp1) if v1 else sp1) * ((1 - sp2) if v2 else sp2)
            t[(v1, v2)] = pos + neg
    return t
base = (0.30, 0.90, 0.95, 0.80, 0.90)
tb = joint2(*base)
print('基准参数 π,Se1,Sp1,Se2,Sp2 =', base, ' 联合表', {k: round(v, 5) for k, v in tb.items()})
def resid(x, pi):
    t = joint2(pi, *x)
    return [t[(1, 1)] - tb[(1, 1)], t[(1, 0)] - tb[(1, 0)], t[(0, 1)] - tb[(0, 1)], x[0] - 0.85]
alt = optimize.fsolve(resid, [0.85, 0.95, 0.8, 0.9], args=(0.33,))
ta = joint2(0.33, *alt)
print('另一组 π=0.33, Se1=%.4f Sp1=%.4f Se2=%.4f Sp2=%.4f 联合表' % tuple(alt), {k: round(v, 5) for k, v in ta.items()},
      ' 最大差 %.1e' % max(abs(ta[k] - tb[k]) for k in tb))

h('F3 三元组恒等式与“复读者”反例')
def triplet(E12, E13, E23):
    return (math.sqrt(abs(E12 * E13 / E23)), math.sqrt(abs(E12 * E23 / E13)), math.sqrt(abs(E13 * E23 / E12)))
a1, a2, a3 = 0.6, 0.6, 0.4
print('条件独立: 真值 (0.6,0.6,0.4) → 估计', tuple(round(v, 4) for v in triplet(a1 * a2, a1 * a3, a2 * a3)))
print('读员 2 完全照抄读员 1: E12=1, E13=E23=a1*a3 → 估计', tuple(round(v, 4) for v in triplet(1, a1 * a3, a1 * a3)))
print('  对称模型下 a=2*准确率-1: 准确率 0.8 ↔ a=0.6, 0.7 ↔ a=0.4; 估计 a3=0.24 ↔ 准确率 %.2f' % ((1 + 0.24) / 2))
# 用模拟核对
rng = np.random.default_rng(1)
n = 200000
Y = rng.choice([-1, 1], n)
flip = lambda acc: np.where(rng.random(n) < acc, Y, -Y)
v1 = flip(0.8); v2 = v1.copy(); v3 = flip(0.7)
est = triplet(np.mean(v1 * v2), np.mean(v1 * v3), np.mean(v2 * v3))
print('  模拟(n=200000) 照抄情形估计', tuple(round(v, 3) for v in est), ' 真值 a', (round(np.mean(v1 * Y), 3), round(np.mean(v2 * Y), 3), round(np.mean(v3 * Y), 3)))

h('F4 平均两道相关题的 AUC')
d = math.sqrt(2) * stats.norm.ppf(0.606)
print("单题 AUC 0.606 → d'=%.4f" % d)
for k in (2, 3, 5):
    for r in (0, 0.2, 0.683, 1.0):
        print('  k=%d ρ=%.3f k_eff=%.3f AUC_avg=%.4f' % (k, r, k / (1 + (k - 1) * r), stats.norm.cdf(d / math.sqrt(2) * math.sqrt(k / (1 + (k - 1) * r)))))
# 两类相关不同
for r0, r1 in [(0.683, 1.0), (0.683, 0.0)]:
    print('  ρ_neg=%.3f ρ_pos=%.3f → AUC_avg=%.4f' % (r0, r1, stats.norm.cdf(d / math.sqrt((1 + r0) / 2 + (1 + r1) / 2))))
# 质量不等: d2 = ρ d1
d1 = d; d2 = rho * d1
avg = stats.norm.cdf(((d1 + d2) / 2) / math.sqrt(1 + rho))
lda = math.sqrt((d1 ** 2 + d2 ** 2 - 2 * rho * d1 * d2) / (1 - rho ** 2))
print('  d2=ρ·d1: 题2 单独 AUC=%.4f ; 简单平均 AUC=%.4f ; 最优线性组合 AUC=%.4f' % (
    stats.norm.cdf(d2 / math.sqrt(2)), avg, stats.norm.cdf(lda / math.sqrt(2))))
def hm(A, npos, nneg):
    q1, q2 = A / (2 - A), 2 * A * A / (1 + A)
    return math.sqrt((A * (1 - A) + (npos - 1) * (q1 - A * A) + (nneg - 1) * (q2 - A * A)) / (npos * nneg))
print('  Hanley-McNeil SE: 96/354 → %.4f ; 96/390 → %.4f ; 60/390 → %.4f ; 140/390 → %.4f' % (
    hm(0.606, 96, 354), hm(0.606, 96, 390), hm(0.606, 60, 390), hm(0.606, 140, 390)))
print('  预测增益 0.6153-0.606 = %.4f ; 是单个 AUC 标准误(0.0336)的 %.2f 倍——这不是该用的尺，配对差的标准误见 R6' % (0.6153 - 0.606, (0.6153 - 0.606) / hm(0.606, 96, 354)))

h('F5 相关系数的精度（Fisher z）')
def ci(r, n, z=1.959964):
    c = math.atanh(r); s = 1 / math.sqrt(n - 3)
    return math.tanh(c - z * s), math.tanh(c + z * s)
for r, n in [(0.683, 390), (0.683, 30), (0.683, 24), (0.2, 30), (0.70, 390)]:
    lo, hi = ci(r, n)
    print('  r=%.3f n=%d: 95%% 区间 [%.3f, %.3f] 半宽 %.4f' % (r, n, lo, hi, (hi - lo) / 2))
# 半宽 ≤ 0.05 的样本量
nn = 4
while True:
    lo, hi = ci(0.683, nn)
    if (hi - lo) / 2 <= 0.05:
        break
    nn += 1
approx = 3 + (1.959964 * (1 - 0.683 ** 2) / 0.05) ** 2
print('  r=0.683 半宽≤0.05 需 n=%d (精确 tanh 反算) ; 线性近似 n-3 ≥ (1.96(1-r²)/0.05)^2 → n ≥ %.1f' % (nn, approx))
print('  1-r^2 = %.4f ; 1.96*(1-r^2)/0.05 = %.3f' % (1 - 0.683 ** 2, 1.959964 * (1 - 0.683 ** 2) / 0.05))
print('  r=0.683 n=390 时 P(r_hat > 0.70) 近似 = %.3f' % (1 - stats.norm.cdf((math.atanh(0.70) - math.atanh(0.683)) * math.sqrt(387))))

h('F6 分诊纯度')
prec_lab, rec_prog, fpr = 0.79, 0.40, 0.02
fn_true = prec_lab * (1 - rec_prog); fn_false = (1 - prec_lab) * (1 - fpr)
tau = fn_true / (fn_true + fn_false)
print('τ = 0.79*0.6/(0.79*0.6+0.21*0.98) = %.4f/(%.4f+%.4f) = %.4f' % (fn_true, fn_true, fn_false, tau))
def purity(tau, m, s):
    return tau * m / (tau * m + (1 - tau) * s)
Rr = 0.4
for kap in (0, 0.5, 1.0):
    m = (1 - Rr) + kap * Rr
    print('  τ=0.70 s=0.41 κ=%.1f: m=%.2f P(真阳性|RS)=%.4f' % (kap, m, purity(0.70, m, 0.41)))
for s in (0.41, 0.6, 0.8, 1.0):
    print('  τ=0.85 κ=0 m=0.6 s=%.2f: P(真阳性|RS)=%.4f' % (s, purity(0.85, 0.6, s)))
# 好的异源读员
for m in (0.3, 0.2, 0.1):
    print('  τ=0.70 s=0.90 m=%.2f: P(标签真错|RS)=%.4f' % (m, 1 - purity(0.70, m, 0.90)))
m_need = 0.27 * (1 / 0.8 - 1) / 0.7
print('  要 P(标签真错|RS)≥0.8 (τ=0.7,s=0.9): m ≤ %.4f' % m_need)

h('F7 ceiling 14 例')
for n in (13, 14):
    print('  n=%d 全同: 单侧 95%% 下界 = %.4f (闭式 0.05^(1/n)=%.4f)' % (n, lower_bound(n, n, 0.05), 0.05 ** (1 / n)))

# ------------------------------------------------------------------ 练习
h('L3 预算与预实验')
print('不一致至少 55+8=63 ; --controls 54 + --include 9 = 63 ; 共问 126 例 ×2 份读数 = 252 ; +预实验 30 = 282 ; 余 18')
for m in (0.2, 0.3, 0.4, 0.6, 0.85, 1.0):
    print('  15 个金标漏判中意见读成负的数 c~Bin(15,m=%.2f): P(c≤6)=%.4f' % (m, stats.binom.cdf(6, 15, m)))
for c in range(0, 5):
    print('  55 个金标漏判中意见支持程序 c=%d: 单侧 95%% 上界 %.4f' % (c, upper_bound(c, 55, 0.05)))

h('L2 中间量')
for k in (1, 2, 3):
    print('  k=%d: C(5,k)=%d ; 0.0287^k=%.8f ; 0.9713^(5-k)=%.6f ; 0.9431^k=%.6f ; 0.0569^(5-k)=%.8f' % (
        k, comb(5, k), 0.0287 ** k, 0.9713 ** (5 - k), 0.9431 ** k, 0.0569 ** (5 - k)))
print('  ln(31/4.72)=%.4f ; ln(14/4.79)=%.4f' % (math.log(31 / 4.72), math.log(14 / 4.79)))
print('  2*31*ln(31/4.72)=%.2f ; 2*14*ln(14/4.79)=%.2f' % (2 * 31 * math.log(31 / 4.72), 2 * 14 * math.log(14 / 4.79)))
dd = math.sqrt(2) * stats.norm.ppf(0.606)
for r in (0.683, 0.2):
    ke = 3 / (1 + 2 * r); z = dd * math.sqrt(ke) / math.sqrt(2)
    print("  k=3 ρ=%.3f: 1+2ρ=%.3f k_eff=%.4f sqrt=%.4f d'_avg=%.4f /√2=%.4f Φ=%.4f" % (
        r, 1 + 2 * r, ke, math.sqrt(ke), dd * math.sqrt(ke), z, stats.norm.cdf(z)))
print('  Φ^-1(0.606)=%.4f' % stats.norm.ppf(0.606))
zc = math.atanh(0.683)
print('  atanh(0.683)=%.4f ; 1/sqrt(387)=%.4f ; 1.96/sqrt(387)=%.4f ; tanh(%.4f)=%.4f tanh(%.4f)=%.4f' % (
    zc, 1 / math.sqrt(387), 1.959964 / math.sqrt(387), zc - 1.959964 / math.sqrt(387), math.tanh(zc - 1.959964 / math.sqrt(387)),
    zc + 1.959964 / math.sqrt(387), math.tanh(zc + 1.959964 / math.sqrt(387))))
for n in (441, 442):
    lo, hi = ci(0.683, n)
    print('  n=%d: [%.4f, %.4f] 半宽 %.5f' % (n, lo, hi, (hi - lo) / 2))
print('  Hoeffding 界 exp(-2k(p-1/2)^2), p=0.8: k=25 → %.2e ; k=101 → %.2e' % (math.exp(-2 * 25 * 0.09), math.exp(-2 * 101 * 0.09)))

h('F1b 命题 1 去前提反例')
print('  程序=多数决真相但另在 3 个 lane01 判正的多数负例上判正: 测得召回 = (49+3)/62 = %.4f ≠ 标注员精确率 %.4f' % (52 / 62, 49 / 62))
print('  10 案例表: 同源意见的“参考存疑”桶 3 例（1、2、4 号），标签真错的只有 4 号，占 1/3 = %.4f ; 漏判方向 2 例（1、2 号）全是标签正确的真阳性' % (1 / 3))

# ================================================================== 审稿后新增
h('R1 检查集上的 M 与理想程序测得的精确率（3.2 节）')
# 26 个争议案里 lane01 判有责 18 例（5 例多数也判有责），判无责 8 例；M = 49 + m'，m' 为这 8 例里多数判有责的个数
print('硬界: m\'∈[0,8] → M∈[49,57] → 测得精确率 ∈ [49/57, 49/49] = [%.4f, %.4f]' % (49 / 57, 1.0))
num_ex = 14 * 2 / 5 + 16 * 1 / 5
den_ex = 25 * 4 / 5 + 31 * 3 / 5 + 14 * 2 / 5 + 16 * 1 / 5
print('五人之一口径: P(多数判有责 | 该人判无责, 争议案) = %.1f/%.1f = %.4f → m\'≈%.2f, M≈%.2f, 精确率≈%.4f' % (
    num_ex, den_ex, num_ex / den_ex, 8 * num_ex / den_ex, 49 + 8 * num_ex / den_ex, 49 / (49 + 8 * num_ex / den_ex)))
print('对照: P(多数判有责 | 该人判有责, 争议案) = %.4f，实测 5/18 = %.4f' % (
    (14 * 3 / 5 + 16 * 4 / 5) / (25 / 5 + 31 * 2 / 5 + 14 * 3 / 5 + 16 * 4 / 5), 5 / 18))
for mp_ in range(0, 5):
    print('  m\'=%d: P(lane01 判有责|多数有责)=5/%d=%.3f ; P(lane01 判有责|多数无责)=13/%d=%.3f ; 非负相关=%s ; 测得精确率 49/%d=%.4f' % (
        mp_, 5 + mp_, 5 / (5 + mp_), 21 - mp_, 13 / (21 - mp_), 5 / (5 + mp_) >= 13 / (21 - mp_), 49 + mp_, 49 / (49 + mp_)))
print('  非负相关 ⟺ 5(21-m\')>=13(5+m\') ⟺ m\'<=40/18=%.2f' % (40 / 18))
print('旧算法（忽略 lane01 的判断，按全池比例 30/86）: m\'=%.2f，等于假设 P(lane01 判有责|多数有责)=%.3f < P(lane01 判有责|多数无责)=%.3f' % (
    26 * 30 / 86 - 5, 5 / (26 * 30 / 86), 13 / (26 - 26 * 30 / 86)))


def sixth(comps):
    """同分布的第六人：给定五人票数 k，第六人判有责的概率。comps = [(类权重, 判有责率), ...]"""
    out = []
    for k in range(6):
        nume = sum(c * stats.binom.pmf(k, 5, t) * t for c, t in comps)
        deno = sum(c * stats.binom.pmf(k, 5, t) for c, t in comps)
        out.append(nume / deno)
    return np.array(out)


free = r5.x
models = {'二类': [(w, tn), (1 - w, tp)],
          '三类对称': [(w0, e), (w1, 1 - e), (w2, a)],
          '三类自由': [(free[0], free[2]), (free[1], free[3]), (1 - free[0] - free[1], free[4])]}
for name, comps in models.items():
    q6 = sixth(comps)
    mp = 8 * (hist[3] * (1 - q6[3]) + hist[4] * (1 - q6[4])) / sum(hist[k] * (1 - q6[k]) for k in (1, 2, 3, 4))
    print('  第六人口径（%s）: m\'≈%.2f → 精确率≈%.4f' % (name, mp, 49 / (49 + mp)))

h('R2 “五人之一”与“第六人”两种口径（3.3 节）')
print('五人之一: 期望精确率 %.4f ; 争议案上判有责且被多数否决 %.4f ; P(X>=13)=%.2e' % (num / den, q, stats.binom.sf(12, 26, q)))
for name, comps in models.items():
    qk = sixth(comps)
    prec6 = sum(hist[k] * qk[k] for k in (3, 4, 5)) / sum(hist[k] * qk[k] for k in range(6))
    veto = (hist[1] * qk[1] + hist[2] * qk[2]) / 86
    print('  第六人（%s）: 期望精确率 %.4f ; 判有责且被多数否决 %.4f ; 26 例期望 %.2f ; P(X>=13)=%.2e' % (
        name, prec6, veto, 26 * veto, stats.binom.sf(12, 26, veto)))
share = sum(k * hist[k] for k in (1, 2, 3, 4)) / (5 * 86)
print('争议案上的平均判有责票比例 = %d/%d = %.4f ; lane01 为 18/26 = %.4f ; P(Bin(26,%.4f)>=18) = %.4f' % (
    sum(k * hist[k] for k in (1, 2, 3, 4)), 5 * 86, share, 18 / 26, share, stats.binom.sf(17, 26, share)))

h('R3 自由三类模型（2.3 节两种三类模型并排）')
f0, f1, ft0, ft1, ft2 = free
f2 = 1 - f0 - f1
print('自由三类: 清晰负=%.4f 清晰正=%.4f 模糊=%.4f ; 判有责率 清晰负 %.4f 清晰正 %.4f 模糊 %.4f' % (f0, f1, f2, ft0, ft1, ft2))
print('  模糊类人数 ≈ %.1f ; 清晰正类单人漏判率 %.4f ; 模糊类多数判有责 P(Bin(5,%.4f)>=3) = %.4f' % (
    f2 * N, 1 - ft1, ft2, stats.binom.sf(2, 5, ft2)))
mixin = 0.0
for k in (0, 5):
    parts = [f0 * stats.binom.pmf(k, 5, ft0), f1 * stats.binom.pmf(k, 5, ft1), f2 * stats.binom.pmf(k, 5, ft2)]
    s_ = sum(parts)
    mixin += N * parts[2]
    print('  %d 票案例的后验: 清晰负 %.5f 清晰正 %.5f 模糊 %.5f' % (k, parts[0] / s_, parts[1] / s_, parts[2] / s_))
print('  净水 674 例中模糊类期望数 = %.2f' % mixin)
qf = sixth(models['三类自由'])
print('  674 例全同（lane01 为第六人）: 0 票案同意 %.5f, 5 票案 %.5f, 全同 = %.2e' % (1 - qf[0], qf[5], (1 - qf[0]) ** 534 * qf[5] ** 140))
print('  对称模型下一位标注员与多数决不一致的概率（模糊类）: a=%.4f 时 = %.4f' % (
    a, a * stats.binom.cdf(2, 5, a) + (1 - a) * stats.binom.sf(2, 5, a)))


def nll_half_sym(x):
    w0_, w1_, e_ = x
    if w0_ + w1_ >= 1:
        return 1e9
    return -float(np.sum(hist * np.log(mix([w0_, w1_, 1 - w0_ - w1_], [e_, 1 - e_, 0.5]) + 1e-300)))


def nll_half_free(x):
    w0_, w1_, t0, t1 = x
    if w0_ + w1_ >= 1:
        return 1e9
    return -float(np.sum(hist * np.log(mix([w0_, w1_, 1 - w0_ - w1_], [t0, t1, 0.5]) + 1e-300)))


rh = fit(nll_half_sym, [(0.3, 0.9), (0.05, 0.4), (1e-4, 0.2)])
eh = N * mix([rh.x[0], rh.x[1], 1 - rh.x[0] - rh.x[1]], [rh.x[2], 1 - rh.x[2], 0.5])
gh = 2 * np.sum(hist * np.log(hist / eh))
print('  把模糊类判有责率固定为 0.5（清晰类对称，3 参数）: G2=%.2f 自由度 2 p=%.3f' % (gh, stats.chi2.sf(gh, 2)))
rhf = fit(nll_half_free, [(0.3, 0.9), (0.05, 0.4), (1e-6, 0.1), (0.9, 1 - 1e-6)])
ehf = N * mix([rhf.x[0], rhf.x[1], 1 - rhf.x[0] - rhf.x[1]], [rhf.x[2], rhf.x[3], 0.5])
ghf = 2 * np.sum(hist * np.log(hist / ehf))
print('  把模糊类判有责率固定为 0.5（清晰类不设对称，4 参数）: G2=%.2f 自由度 1 p=%.3f' % (ghf, stats.chi2.sf(ghf, 1)))

h('R4 定理 1 的构造性证明：按证明的步骤把参数算回来')
pi_t = 0.30
se_t = (0.90, 0.80, 0.70); sp_t = (0.95, 0.90, 0.85)
Mj = [np.array([[sp, 1 - se], [1 - sp, se]]) for se, sp in zip(se_t, sp_t)]   # 行: 票 0/1；列: 真相 0/1
Dpi = np.diag([1 - pi_t, pi_t]); D3 = np.diag([1 - sp_t[2], se_t[2]])
A_ = Mj[0] @ Dpi @ Mj[1].T
B_ = Mj[0] @ Dpi @ D3 @ Mj[1].T
print('A = P(v1=a, v2=b) =', np.round(A_, 4).tolist(), ' det A = %.5f' % np.linalg.det(A_))
print('B = P(v1=a, v2=b, v3=1) =', np.round(B_, 5).tolist())
C_ = B_ @ np.linalg.inv(A_)
print('B A^-1 =', np.round(C_, 4).tolist())
ev, evec = np.linalg.eig(C_)
assert abs(ev.imag).max() < 1e-12 and abs(evec.imag).max() < 1e-12
ev, evec = ev.real, evec.real
order = np.argsort(ev)
ev = ev[order]; evec = evec[:, order]
cols = evec / evec.sum(axis=0)
print('  特征值（应为 1-Sp3, Se3）= %.4f, %.4f' % (ev[0], ev[1]))
print('  特征向量按列和归一（应为 M1 的两列）=', np.round(cols, 4).tolist())
M1_hat = cols
pi_hat = np.linalg.solve(M1_hat, A_.sum(axis=1))
print('  由 P(v1)=M1(1-π,π)^T 解得 (1-π, π) = (%.4f, %.4f)' % tuple(pi_hat))
C2 = B_.T @ np.linalg.inv(A_.T)
ev2, evec2 = np.linalg.eig(C2)
assert abs(ev2.imag).max() < 1e-12 and abs(evec2.imag).max() < 1e-12
ev2, evec2 = ev2.real, evec2.real
o2 = np.argsort(ev2)
cols2 = evec2[:, o2] / evec2[:, o2].sum(axis=0)
print('  对 B^T (A^T)^-1 重复: 特征值 %.4f, %.4f ; M2 的两列 =' % tuple(ev2[o2]), np.round(cols2, 4).tolist())
# 去掉“每位都有信息量”：读员 3 与真相无关，两组两人参数给出同一张三人表
def joint3(pi, se1, sp1, se2, sp2, se3, sp3):
    t = {}
    for v1_ in (0, 1):
        for v2_ in (0, 1):
            for v3_ in (0, 1):
                pos = pi * (se1 if v1_ else 1 - se1) * (se2 if v2_ else 1 - se2) * (se3 if v3_ else 1 - se3)
                neg = (1 - pi) * ((1 - sp1) if v1_ else sp1) * ((1 - sp2) if v2_ else sp2) * ((1 - sp3) if v3_ else sp3)
                t[(v1_, v2_, v3_)] = pos + neg
    return t
ta3 = joint3(*base, 0.6, 0.4)
tb3 = joint3(0.33, *alt, 0.6, 0.4)
print('  读员 3 无信息 (Se3=0.6, Sp3=0.4): 两组参数的三人联合表最大差 %.1e' % max(abs(ta3[k] - tb3[k]) for k in ta3))
alt_r = (0.33, 0.8500, 0.9634, 0.7755, 0.9193)
tr = joint2(*alt_r)
print('  第二组参数按四位小数代入的两人联合表', {k: round(v, 7) for k, v in tr.items()}, ' 最大差 %.1e' % max(abs(tr[k] - tb[k]) for k in tb))
A0 = Mj[0] @ Dpi @ np.array([[0.4, 0.4], [0.6, 0.6]]).T
print('  若读员 2 无信息 (Se2=0.6, Sp2=0.4): det A = %.1e（A 不可逆，证明第一步就走不下去）' % np.linalg.det(A0))

h('R5 对称翻转噪声的样本量代价（命题 2）')
for eta in (0.1, 0.2, 0.3, 0.4):
    print('  η=%.1f: 1-2η=%.1f ; 样本量放大 1/(1-2η)^2 = %.2f' % (eta, 1 - 2 * eta, 1 / (1 - 2 * eta) ** 2))
# 模拟核对：两程序分歧率 0.2，分歧案上程序 1 判对的概率 0.65
rng = np.random.default_rng(2)
n_sim = 400000
disc = rng.random(n_sim) < 0.2
h1_right = rng.random(n_sim) < 0.65
D_true = np.where(disc, np.where(h1_right, 1, -1), 0)
for eta in (0.0, 0.2):
    flipped = rng.random(n_sim) < eta
    D_noisy = np.where(flipped, -D_true, D_true)
    print('  模拟 η=%.1f: 均值 %.4f（理论 %.4f） 方差 %.4f（理论 %.4f） 均值/标准差 %.4f' % (
        eta, D_noisy.mean(), (1 - 2 * eta) * 0.2 * 0.3, D_noisy.var(), 0.2 - ((1 - 2 * eta) * 0.06) ** 2,
        D_noisy.mean() / D_noisy.std()))
delta, pd_ = 0.06, 0.2
for eta in (0.1, 0.2, 0.3):
    exact = (pd_ - ((1 - 2 * eta) * delta) ** 2) / ((1 - 2 * eta) ** 2 * (pd_ - delta ** 2))
    print('  分歧率 0.2、真实差 0.06: η=%.1f 时精确的样本量比 %.3f（下界 %.3f）' % (eta, exact, 1 / (1 - 2 * eta) ** 2))
# 分层噪声
eta_clear, eta_fuzzy, w_fuzzy = 0.005, 0.45, 0.10
eta_bar = (1 - w_fuzzy) * eta_clear + w_fuzzy * eta_fuzzy
print('  分层: 清晰层 90%% 翻转率 %.3f，模糊层 10%% 翻转率 %.2f → 全池平均 %.4f，套公式放大 %.2f 倍' % (
    eta_clear, eta_fuzzy, eta_bar, 1 / (1 - 2 * eta_bar) ** 2))
print('    两程序只在模糊层分歧: 放大 %.0f 倍 ; 只在清晰层分歧: 放大 %.3f 倍' % (
    1 / (1 - 2 * eta_fuzzy) ** 2, 1 / (1 - 2 * eta_clear) ** 2))
for mp in (0, 1.5, 8):
    print('  检查集: m\'=%.1f 时争议层 lane01 与多数决不一致 (13+m\')/26 = %.3f ; 全检查集 (13+m\')/250 = %.4f → 套公式 %.2f 倍' % (
        mp, (13 + mp) / 26, (13 + mp) / 250, 1 / (1 - 2 * (13 + mp) / 250) ** 2))
# 对称噪声 + 类别不平衡时，理想程序测得的召回（命题 1 与命题 2 的交点）
for eta in (0.05, 0.10):
    lab_pos = 0.2 * (1 - eta) + 0.8 * eta
    print('  π=0.2、对称翻转 η=%.2f: 标签为正的占比 %.3f，其中真为正 %.3f → 标签精确率 = 理想程序测得的召回 = %.4f' % (
        eta, lab_pos, 0.2 * (1 - eta), 0.2 * (1 - eta) / lab_pos))
print('  π=0.2 时标签精确率恰为 0.8 的翻转率: 0.2(1-η)=0.8[0.2(1-η)+0.8η] → η = 0.04/0.68 = %.4f' % (0.04 / 0.68))

h('R6 平均后与单题 AUC 之差的抽样误差（3.7 节）')


def auc_fast(pos, neg):
    allv = np.concatenate([pos, neg])
    ranks = stats.rankdata(allv)
    return (ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


rng = np.random.default_rng(3)
Lc = np.linalg.cholesky(np.array([[1, rho], [rho, 1]]))
for npos, nneg in ((96, 390), (60, 390), (140, 390), (96, 354)):
    diffs, singles = [], []
    for _ in range(4000):
        zn = rng.standard_normal((nneg, 2)) @ Lc.T
        zp = rng.standard_normal((npos, 2)) @ Lc.T + d
        a_single = auc_fast(zp[:, 0], zn[:, 0])
        a_avg = auc_fast(zp.mean(axis=1), zn.mean(axis=1))
        diffs.append(a_avg - a_single); singles.append(a_single)
    diffs = np.array(diffs)
    print('  %d 正 / %d 负: 单题 AUC 标准误 %.4f ; 差的均值 %+.4f ; 差的标准误 %.4f ; 增益/标准误 %.2f ; P(差<=0) = %.3f' % (
        npos, nneg, np.std(singles), diffs.mean(), diffs.std(), diffs.mean() / diffs.std(), np.mean(diffs <= 0)))
print('  两份分数（单题与两题平均）的类内相关 = sqrt((1+ρ)/2) = %.4f' % math.sqrt((1 + rho) / 2))

h('R7 零增益的解释（3.7 节）')
ratio = math.sqrt(2 * (1 + rho)) - 1
print('  简单平均不涨 ⟺ d2/d1 ≤ sqrt(2(1+ρ)) - 1 = %.4f ; 此时第二题单独 AUC ≤ %.4f' % (ratio, stats.norm.cdf(ratio * d / math.sqrt(2))))
chk = stats.norm.cdf(((d + ratio * d) / 2) / math.sqrt((1 + rho) / 2) / math.sqrt(2))
print('  核对: d2/d1 取该值时平均后 AUC = %.4f（单题 0.6060）' % chk)
g_pos1 = stats.norm.cdf(d / math.sqrt((1 + rho) / 2 + 1)) - 0.606
print('  负例相关 0.683、正例完全相关: 平均后增益 %+.4f（两类相关不同压不到零）' % g_pos1)

h('R8 分诊：t 的取值、φ 与 m 的关系、85% 的另一种来源（3.8 节）')
for phi_ in (0, 0.5, 1.0):
    m_ = 0.6 + 0.4 * phi_
    print('  φ=%.1f m=%.2f: t=0.6973 → %.4f ; t=0.70 → %.4f' % (phi_, m_, purity(tau, m_, 0.41), purity(0.70, m_, 0.41)))


def m_general(q_o, q_h, phi_):
    """程序漏判率 q_h、意见漏判率 q_o（都在正例上）、两种漏判的相关系数 φ → P(意见漏判 | 程序漏判)"""
    return q_o + phi_ * math.sqrt(q_o * (1 - q_o) * (1 - q_h) / q_h)


for phi_ in (0, 0.5, 1.0):
    print('  一般式: q_o=q_h=0.6, φ=%.1f → m=%.4f（照抄混合式 0.6+0.4φ=%.2f）' % (phi_, m_general(0.6, 0.6, phi_), 0.6 + 0.4 * phi_))
print('  两者召回不同: 程序漏判率 0.6、意见漏判率 0.3、φ=0.5 → m=%.4f ; 照抄比例为 0.5 的混合式给 %.2f' % (
    m_general(0.3, 0.6, 0.5), 0.5 + 0.5 * 0.3))
print('  同源 φ=1、t=0.70 恰好给出 85%% 所需的 s = 0.7*1*0.15/(0.85*0.3) = %.4f' % (0.7 * 0.15 / (0.85 * 0.3)))
t90 = 0.90 * 0.6 / (0.90 * 0.6 + 0.10 * 0.98)
print('  标签精确率 0.90 时 t = 0.54/(0.54+0.098) = %.4f' % t90)
for s_ in (1.0, 0.41):
    print('  t=0.85, m=0.6, s=%.2f: 0.51/(0.51+%.4f) = %.4f' % (s_, 0.15 * s_, purity(0.85, 0.6, s_)))
for s_ in (1.0, 0.41):
    print('  t=0.70, m=0.6, s=%.2f: %.4f' % (s_, purity(0.70, 0.6, s_)))

h('R9 同源名单扣支持度：SUPPORT_BELOW_MINIMUM 的概率（L3）')
eta_rs = 0.7 * (0.6 + 0.8 * 0.4) + 0.3 * 0.7
print('  带噪池参数 t=0.7, φ=0.8 (m=0.92), s=0.7: 救回的案例进“参考存疑”桶的概率 η = %.3f' % eta_rs)
print('  救回 k 例、扣减后不足 3 例的概率 P(Bin(k,0.85) ≥ k-2):', '; '.join(
    'k=%d %.3f' % (k, stats.binom.sf(k - 3, k, 0.85) if k >= 3 else 1.0) for k in range(1, 11)))
print('  异源但召回低 (φ=0, m=0.6, s=0.7): η = %.2f' % (0.7 * 0.6 + 0.3 * 0.7))
print('  L3: 55 个漏判中属于模糊类的期望数: 对称模型 %.2f ; 自由模型 %.2f' % (55 * 0.01038, 55 * 0.0031))

h('R10 引理（相关读数的平均）去掉“两两相关都相同”（3.6 节）')
import numpy as np
def k_eff(C):
    k = C.shape[0]
    assert np.all(np.linalg.eigvalsh(C) > 0)  # 相关矩阵正定
    return k * k / C.sum()  # Var(均值) = σ²·ΣC/k²，令其等于 σ²/k_eff
C3 = np.array([[1, .5, 0], [.5, 1, 0], [0, 0, 1.]])
print('  k=3，只有第 1、2 份相关 0.5：ΣC=%.1f k_eff=%.4f，对照 1/ρ=%.1f；平均两两相关 %.4f 代入等相关公式得 %.4f' % (
    C3.sum(), k_eff(C3), 1 / 0.5, (C3.sum() - 3) / 6, 3 / (1 + 2 * (C3.sum() - 3) / 6)))
for k in (10, 100, 1000):
    i = np.arange(k)
    C = 0.5 ** np.abs(i[:, None] - i[None, :])
    print('  相关按 0.5^|i-j| 衰减，k=%d：k_eff=%.4f，k_eff/k=%.4f（极限 (1-ρ)/(1+ρ)=%.4f）' % (k, k_eff(C), k_eff(C) / k, 0.5 / 1.5))
