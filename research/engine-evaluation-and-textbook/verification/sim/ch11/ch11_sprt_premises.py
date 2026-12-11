#!/usr/bin/env python3
"""定理 1 去前提反例：复合假设的中间点、看过试读再挑、成组相关的命中（2/3 vs 0.85，α=β=0.1）。"""
import math
import numpy as np

up, lo = math.log(9), -math.log(9)
s1, s0 = math.log(0.85 / (2 / 3)), math.log(0.15 / (1 / 3))
rng = np.random.default_rng(11)
R = 40000


def run(q, start=0.0, group=1):
    llr, n = start, 0
    while lo < llr < up:
        hit_tp = rng.random() < q
        for _ in range(group):           # 一组里的命中结果完全相同（同卖家/同批次）
            llr += s1 if hit_tp else s0
            n += 1
            if not (lo < llr < up):
                break
    return llr >= up, n


for q in (2 / 3, 0.72, 0.76, 0.80, 0.85):
    res = [run(q) for _ in range(R)]
    print('真实 q=%.3f: P(判 H1)=%.3f ; 平均命中数 %.1f' % (q, np.mean([a for a, _ in res]), np.mean([n for _, n in res])))
# 看过试读再挑：只有前两个命中都是 TP 的机制被挑中，并把这两个命中计入 LLR
res = [run(2 / 3, start=2 * s1) for _ in range(R)]
print('q=2/3，以试读 2:0 为起点继续（试读既用来挑又计入证据）: P(判 H1)=%.3f' % np.mean([a for a, _ in res]))
print('q=2/3 的机制里前两个命中都是 TP 的比例 (2/3)^2 = %.3f' % ((2 / 3) ** 2))
for g in (2, 3):
    res = [run(2 / 3, group=g) for _ in range(R)]
    res1 = [run(0.85, group=g) for _ in range(R)]
    print('命中按 %d 个一组完全相关: q=2/3 下 P(判 H1)=%.3f ; q=0.85 下 P(判 H1)=%.3f ; 平均命中数 %.1f / %.1f' % (
        g, np.mean([a for a, _ in res]), np.mean([a for a, _ in res1]), np.mean([n for _, n in res]), np.mean([n for _, n in res1])))
k = 5
print('5 个无用机制(q=2/3)各跑一次 SPRT，至少一个被误收: 1-(1-0.0903)^5 = %.3f' % (1 - (1 - 0.0903) ** k))
