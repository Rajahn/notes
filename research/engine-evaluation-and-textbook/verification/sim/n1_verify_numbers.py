#!/usr/bin/env python3
"""N1 数值核对：(A) 复核旧笔记中被引用为"可原样保留"的关键算例；
(B) 计算"本可挂接引擎决策点"的示范数字（输入数字取自仓库的实验复盘文档）。
只用标准库。用法: python3 -I n1_verify_numbers.py
"""
import math
from math import comb, log, log2, sqrt, exp


def binom_cdf(k, n, p):
    return sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(0, k + 1))


def binom_sf(k, n, p):  # P(X >= k)
    return 1 - binom_cdf(k - 1, n, p) if k > 0 else 1.0


def bisect(f, lo, hi, it=200):
    for _ in range(it):
        mid = (lo + hi) / 2
        if f(mid):
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def clopper_pearson(k, n, alpha=0.05):
    lo = 0.0 if k == 0 else bisect(lambda p: binom_sf(k, n, p) >= alpha / 2, 0, 1)
    # upper: largest p with P(X<=k) >= alpha/2
    hi = 1.0 if k == n else bisect(lambda p: binom_cdf(k, n, p) <= alpha / 2, 0, 1)
    return lo, hi


print("=== (A) 复核旧笔记算例 ===")
# 0.1.2 贝叶斯：敏感度 .9 特异度 .95
for base in (0.5, 0.2, 0.02):
    post = 0.9 * base / (0.9 * base + 0.05 * (1 - base))
    print(f"0.1.2/练习0.1.1 base={base}: P(R|T)={post:.3f}")
# 0.1.3 条件独立两次读数
p11 = 0.2 * 0.9**2 + 0.8 * 0.05**2
print(f"0.1.3 P(T1∩T2)={p11:.3f}, P(R|T1,T2)={0.2*0.81/p11:.3f}, P(T2|T1)={p11/0.22:.3f}")
# 0.1.11 覆盖率表
def wald_cov(n, p):
    cov = 0.0
    for k in range(n + 1):
        ph = k / n
        h = 1.96 * sqrt(ph * (1 - ph) / n)
        if ph - h <= p <= ph + h:
            cov += comb(n, k) * p**k * (1 - p)**(n - k)
    return cov
for n, p in ((100, .5), (400, .05), (20, .05), (100, .01)):
    print(f"0.1.11 Wald coverage n={n} p={p}: {wald_cov(n,p):.3f}")
# 0.2.4/0.2.5 表：p=.01 n=1000 eps=.01
n, p, eps = 1000, 0.01, 0.01
hoeff = exp(-2 * n * eps**2)
cheb = p * (1 - p) / (n * eps**2)
bern = exp(-n * eps**2 / (2 * (p * (1 - p) + 0.99 * eps / 3)))
mu = n * p
chern = (math.e / 4) ** mu
exact = binom_sf(20, n, p)
print(f"0.2 表: Hoeffding {hoeff:.3f} Chebyshev {cheb:.3f} Bernstein {bern:.3f} Chernoff {chern:.3f} exact {exact:.4f}")
# 0.2.9 区间 n=400 k=20
print("0.2.9 Clopper-Pearson n=400,k=20:", tuple(round(x, 3) for x in clopper_pearson(20, 400)))
# 0.5.4 对偶间隙：三棵树
best = max(min(0.50 - l, 0.45, 0.20 + l) for l in [i / 10000 for i in range(0, 10001)])
print(f"0.5.4 max_lambda q(lambda)={best:.3f} (原问题最优 0.45, 间隙 {0.45-best:.2f})")
# 3.4.3 MDL 表（8 例）
K, m = 3, 2
def Lh(internal, leaves):
    return (internal + leaves) * 1 + internal * log2(m) + leaves * log2(K)
def LS(n, k):
    return log2(n + 1) + log2(comb(n, k)) + k * log2(K)
for name, (i, l, k) in {"甲": (2, 3, 2), "乙": (1, 2, 3), "常量B": (0, 1, 5)}.items():
    print(f"3.4.3 规则{name}: L(h)={Lh(i,l):.2f} L(S|h)={LS(8,k):.2f} total={Lh(i,l)+LS(8,k):.2f}")
for name, (i, l, k) in {"甲": (2, 3, 20), "乙": (1, 2, 30), "常量B": (0, 1, 50)}.items():
    print(f"3.4.3 x10 规则{name}: total={Lh(i,l)+LS(80,k):.2f}")
# 5.3 攻击估算
print(f"5.3.2 Phi(sqrt(k/(pi n))) k=n=1000: {0.5*(1+math.erf(sqrt(1/math.pi)/sqrt(2))):.3f}")
# 5.10 预算
def margin(b, k, n, d=0.05):
    return sqrt((b * log(2) + log(2 * k / d)) / (2 * n))
print(f"5.10 设计乙 20 轮: {margin(20*log2(6), 100, 1000):.3f}; 非自适应: {sqrt(log(2*100/0.05)/2000):.3f}")
for nn in (1000, 5000, 10000):
    r = 0
    while margin((r + 1) * log2(6), 5 * (r + 1), nn) <= 0.05:
        r += 1
    print(f"5.10 n={nn}: 余量<=0.05 可用轮数 {r}")

print()
print("=== (B) 引擎挂接示范（输入来自仓库的实验复盘文档） ===")
# B1 低先验陷阱：稀疏 OCR 模块，基础发生率约 1.5%，48 例批次 0 命中
base = 0.015
print(f"B1 48 例、发生率 1.5%：期望命中 {48*base:.2f}；即使模块完美检出，P(0 命中)={(1-base)**48:.3f}")
print(f"B1 0/48 的单侧 95% 上界(精确) = {1-0.05**(1/48):.4f}；三法则近似 3/48 = {3/48:.4f}")
for sens, spec in ((0.9, 0.95), (0.9, 0.99)):
    prec = sens * base / (sens * base + (1 - spec) * (1 - base))
    print(f"B1 读数 Se={sens} Sp={spec} 在 1.5% 发生率下的精确率 = {prec:.3f}")
# B2 check 集（224 例，44 正）上各版本的精确 95% 区间
check = {"P0": (18, 4, 26), "V8": (22, 5, 22), "V6": (26, 5, 18)}
for name, (tp, fp, fn) in check.items():
    pl, ph = clopper_pearson(tp, tp + fp)
    rl, rh = clopper_pearson(tp, tp + fn)
    print(f"B2 check {name}: P={tp/(tp+fp):.4f} CP[{pl:.3f},{ph:.3f}]  R={tp/(tp+fn):.4f} CP[{rl:.3f},{rh:.3f}]  L2={2*fp+fn}")
# B3 第 5 章交互记录界套在 judge 盲测上：224 例、查询上限 12
for bits_per in (1, 3):
    for nn, label in ((224, "按全部 224 例算的比例"), (44, "按 44 个正例算的召回")):
        print(f"B3 k=12, 每次 {bits_per} 比特, n={nn}({label}): 余量 {margin(12*bits_per, 12, nn):.3f}; "
              f"非自适应 {sqrt(log(2*12/0.05)/(2*nn)):.3f}")
print(f"B3 召回步长 1/44 = {1/44*100:.2f}pp")
# B4 加权标量化 L2=2FP+FN 与双门槛可行池（对偶间隙视角）：visible 集 96 正例
vis = {"P0": (38, 7, 58), "V8": (41, 8, 55), "V6": (49, 7, 47)}
for name, (tp, fp, fn) in vis.items():
    print(f"B4 visible {name}: P={tp/(tp+fp):.4f} R={tp/(tp+fn):.4f} L2={2*fp+fn}")
# 双 80% 目标在 96 正例上需要的最少 TP 与最多 FP
tp_need = math.ceil(0.8 * 96)
fp_max = math.floor(tp_need / 0.8 - tp_need)
print(f"B4 visible 双80%: TP>={tp_need}, 此时 FP<={fp_max}, 对应 L2<={2*fp_max+(96-tp_need)}")
tp_need_c = math.ceil(0.8 * 44)
fp_max_c = math.floor(tp_need_c / 0.8 - tp_need_c)
print(f"B4 check 双80%: TP>={tp_need_c}, FP<={fp_max_c}, L2<={2*fp_max_c+(44-tp_need_c)}")
# 一个反例：L2 更小却离可行池更远
# 点 A: TP=70, FP=40 (P=.636,R=.729) L2=80+26=106 ; 点 B: TP=77, FP=19 (P=.802,R=.802) L2=38+19=57
# 构造一个 L2 小但不可行的点 C：TP=60,FP=0 -> L2=36 < 57，但 R=.625 不可行
for name, (tp, fp) in {"B(可行)": (77, 19), "C(不可行)": (60, 0)}.items():
    print(f"B4 构造点 {name}: P={tp/(tp+fp):.3f} R={tp/96:.3f} L2={2*fp+96-tp}")
# B5 相关读数的有效读数（0.1.6 方差公式：两次等方差读数平均的方差 = σ²(1+ρ)/2）
rho = 0.683
print(f"B5 r_neg={rho}: 两次读数平均的有效读数 n_eff = 2/(1+rho) = {2/(1+rho):.3f}")
