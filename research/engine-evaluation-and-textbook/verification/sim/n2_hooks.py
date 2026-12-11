#!/usr/bin/env python3
"""N2：把旧笔记已有的定理接到引擎实测数字上的几个最小算例（旧笔记诊断时用的示意算例）。
全部是示意模型，假设写在每段注释里。"""
from math import sqrt
from statistics import NormalDist
N = NormalDist()

print("== A. 有效读员数（第 16 章定义 16.3）在 r_neg=0.683 下 ==")
rho = 0.683
for m in (2, 3, 5, 10):
    print(f"m={m:2d}  m_eff = m/(1+(m-1)rho) = {m/(1+(m-1)*rho):.3f}   上限 1/rho = {1/rho:.3f}")

print("\n== B. 等方差高斯打分模型：两道同源近义题取平均后的 AUC ==")
# 假设：每道题的打分在正、负例上都是单位方差高斯，均值差 d；两题相关系数 rho（正负例相同）。
# 单题 AUC = Phi(d/sqrt2)；平均后 d 放大 sqrt(2/(1+rho))。
auc1 = 0.606
d = sqrt(2) * N.inv_cdf(auc1)
for r in (0.0, 0.5, 0.683, 0.9, 1.0):
    d2 = d * sqrt(2 / (1 + r))
    print(f"rho={r:5.3f}  平均后 AUC = {N.cdf(d2/sqrt(2)):.4f}")
# 正负例相关不同：平均后 AUC = Phi(d / sqrt((1+r_neg)/2 + (1+r_pos)/2))
for rp in (0.683, 0.9, 1.0):
    print(f"r_neg=0.683, r_pos={rp}: 平均后 AUC = {N.cdf(d/sqrt((1.683)/2+(1+rp)/2)):.4f}")
print("说明：在两题同等信息量的等方差高斯模型里，r_neg=0.683 时平均后 AUC 至少约 0.610（r_pos=1），"
      "严格零增益不可能；实测 0.606→0.606 说明两题信息不对称、或打分离散/并列严重。这是示意模型，实测分布形态未核实。"
      "第 16、17 章只有多数投票错误率与重复计数的讲法，没有 AUC/排序视角。")

print("\n== C. 共同盲区地板（第 16 章命题 16.9）==")
p = 0.8
for r in (0.3, 0.5, 0.683):
    print(f"p={p} rho={r}: 多数投票错误率下限 rho(1-p) = {r*(1-p):.3f}")

print("\n== D. 争议案对『单人标签 vs 5 票多数』精确率的结构性上限 ==")
# 示意模型：评估池 760 例的票数分布取自 03-postmortem；假设单人标注员与 5 位盲标员可交换
# （即在 k/5 票的案例上以概率 k/5 标正），gold5 = 多数（>=3 票）。
dist = {0: 534, 1: 25, 2: 31, 3: 14, 4: 16, 5: 140}
tp = sum(n * k / 5 for k, n in dist.items() if k >= 3)
fp = sum(n * k / 5 for k, n in dist.items() if k < 3)
pos = sum(n for k, n in dist.items() if k >= 3)
print(f"期望 TP={tp:.1f}  FP={fp:.1f}  精确率={tp/(tp+fp):.4f}  召回={tp/pos:.4f}")
fp_disp = sum(n * k / 5 for k, n in dist.items() if 1 <= k <= 2)
print(f"FP 全部来自 1–2 票争议案：{fp_disp:.1f}/{fp:.1f}；争议案占池 {86/760:.4f}")
print("对照：实测线上单人标注员在 check(250) 上精确率 79.03%（49TP/13FP）。可交换模型给出约 90% 的『天花板』，"
      "实测更低说明线上标注员还在 0/5 或 5/5 案上有额外分歧。双 80% 目标几乎贴着单人标签的精确率。")

print("\n== E. 中间硬截断的召回连乘（02-literature 第 4 节）==")
for k in (1, 2, 3, 4):
    print(f"k={k}: 0.8^k = {0.8**k:.3f}")
