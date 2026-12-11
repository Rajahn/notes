#!/usr/bin/env python3
"""报告 04 第 3.2 节、报告 02 第 1.6 节：硬截断放弃了多少，出口从布尔改成“证据等级”能找回多少。

模型（合取型线索）：正例率 96/450；正例带齐 k 条线索；负例各条线索独立地以概率 p 出现；
每道题对“线索在/不在”的读数是单位方差正态，均值相差 d。指标是精确率不低于 0.8 时的最大召回。比较五种出口：
  cont   : 连续融合（按似然比排序，理论上限）。蒙特卡洛 200 万例，固定种子，需要 numpy。
  and    : 每题一个公共阈值，硬截断后取“与”。精确计算。
  count  : 每题一个公共阈值，硬截断后“至少 m 个为真”。精确计算。
  grade3 : 每题量化成 3 档（两个公共切点），整数等级求和后与门槛比较，不拟合任何权重。精确计算。
  woe3   : 同样的 3 档，各档按模型给出的证据权重（对数似然比）求和，是 3 档量化所能达到的上限。精确计算。
四种离散出口的概率都有闭式（正态分布函数加二项或多项卷积），阈值与切点在细网格上搜索：
布尔出口步长 0.001，等级出口步长 0.02（更粗，所以等级一栏偏保守）。

附：阈值网格的粗细对布尔出口的读数影响很大。可行域的边界上召回对阈值是锯齿形的：
阈值再低一点精确率就破线，召回从最大值直接掉到 0（或掉到更严的 m）。本脚本同时打印步长 0.1 网格上的读数作对照。

运行：python3 -B parta04_graded_outlet.py > parta04_graded_outlet.out
"""
import math

import numpy as np

PRIOR = 96 / 450
PSTAR = 0.8


def Phi(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def binom_tail(k, q):
    """返回 [P(Bin(k,q) >= m) for m in 0..k]。"""
    pm = [math.comb(k, j) * q ** j * (1 - q) ** (k - j) for j in range(k + 1)]
    out, s = [0.0] * (k + 1), 0.0
    for m in range(k, -1, -1):
        s += pm[m]
        out[m] = s
    return out


def feasible(tpr, fpr):
    den = PRIOR * tpr + (1 - PRIOR) * fpr
    return den > 0 and PRIOR * tpr / den >= PSTAR


def bool_outlets(k, p, d, step):
    best_and, best_cnt = (0.0, None), (0.0, None, None)
    n = int(round(3.5 / step))
    for i in range(n + 1):
        t = -0.5 + i * step
        a = Phi(d - t)
        b = p * Phi(d - t) + (1 - p) * Phi(-t)
        ta, tb = binom_tail(k, a), binom_tail(k, b)
        if feasible(ta[k], tb[k]) and ta[k] > best_and[0]:
            best_and = (ta[k], t)
        for m in range(1, k + 1):
            if feasible(ta[m], tb[m]) and ta[m] > best_cnt[0]:
                best_cnt = (ta[m], t, m)
    return best_and, best_cnt


def conv(dist, k):
    out = [1.0]
    for _ in range(k):
        new = [0.0] * (len(out) + len(dist) - 1)
        for i, u in enumerate(out):
            for j, v in enumerate(dist):
                new[i + j] += u * v
        out = new
    return out


def grade_outlets(k, p, d, step):
    best_g, best_w = (0.0, None), (0.0, None)
    n = int(round(3.5 / step))
    ts = [-0.5 + i * step for i in range(n + 1)]
    comps = [(n0, n1, k - n0 - n1) for n0 in range(k + 1) for n1 in range(k + 1 - n0)]
    for i, t1 in enumerate(ts):
        for t2 in ts[i + 1:]:
            cp = [Phi(t1 - d), Phi(t2 - d) - Phi(t1 - d), 1 - Phi(t2 - d)]
            c0 = [Phi(t1), Phi(t2) - Phi(t1), 1 - Phi(t2)]
            cn = [p * u + (1 - p) * v for u, v in zip(cp, c0)]
            # 等级求和
            sp, sn = conv(cp, k), conv(cn, k)
            tp = fp = 0.0
            for s in range(2 * k, -1, -1):
                tp += sp[s]
                fp += sn[s]
                if feasible(tp, fp) and tp > best_g[0]:
                    best_g = (tp, (t1, t2))
            # 证据权重
            if min(cp) <= 0 or min(cn) <= 0:
                continue
            w = [math.log(u / v) for u, v in zip(cp, cn)]
            cells = []
            for n0, n1, n2 in comps:
                mult = math.factorial(k) // (math.factorial(n0) * math.factorial(n1) * math.factorial(n2))
                cells.append((n0 * w[0] + n1 * w[1] + n2 * w[2],
                              mult * cp[0] ** n0 * cp[1] ** n1 * cp[2] ** n2,
                              mult * cn[0] ** n0 * cn[1] ** n1 * cn[2] ** n2))
            cells.sort(key=lambda c: -c[0])
            tp = fp = 0.0
            for _, u, v in cells:
                tp += u
                fp += v
                if feasible(tp, fp) and tp > best_w[0]:
                    best_w = (tp, (t1, t2))
    return best_g, best_w


def cont_fusion(k, p, d, rng, n=2_000_000):
    y = rng.random(n) < PRIOR
    cues = np.where(y[:, None], True, rng.random((n, k)) < p)
    x = rng.normal(size=(n, k)) + d * cues
    llr = -np.log(p + (1 - p) * np.exp(-d * x + d * d / 2)).sum(1)
    order = np.argsort(-llr, kind='stable')
    ys = y[order]
    tp = np.cumsum(ys)
    fp = np.cumsum(~ys)
    ok = tp / (tp + fp) >= PSTAR
    return float(tp[ok].max() / y.sum()) if ok.any() else 0.0


rng = np.random.default_rng(20261209)
print('k | 连续融合 | 硬“与” | 至少 m 个 | 3 档等级求和 | 3 档加证据权重 | 等级求和找回的差距占比（相对两种布尔出口中较好者）')
rows = []
for k, p, d in ((2, 0.15, 2.0), (4, 0.20, 1.6), (6, 0.25, 1.3)):
    cont = cont_fusion(k, p, d, rng)
    a, c = bool_outlets(k, p, d, 0.001)
    g, w = grade_outlets(k, p, d, 0.02)
    base = max(a[0], c[0])
    rows.append((k, p, d, cont, a, c, g, w))
    print(' k=%d p=%.2f d=%.1f | %.3f | %.3f (t=%.3f) | %.3f (t=%.3f, m=%d) | %.3f (切点 %.2f, %.2f) | %.3f (切点 %.2f, %.2f) | %.2f' % (
        k, p, d, cont, a[0], a[1], c[0], c[1], c[2], g[0], g[1][0], g[1][1], w[0], w[1][0], w[1][1],
        (g[0] - base) / (cont - base)))
print()
print('与连续融合的差距（百分点）: k | 硬“与” | 至少 m 个 | 3 档等级求和')
for k, p, d, cont, a, c, g, w in rows:
    print(' k=%d | %.1f | %.1f | %.1f' % (k, 100 * (cont - a[0]), 100 * (cont - c[0]), 100 * (cont - g[0])))
print()
print('对照：阈值网格步长 0.1 时布尔出口的读数（网格落不到可行域边界上，读数偏低）')
for k, p, d in ((2, 0.15, 2.0), (4, 0.20, 1.6), (6, 0.25, 1.3)):
    a, c = bool_outlets(k, p, d, 0.1)
    print(' k=%d | 硬“与” %.3f (t=%.1f) | 至少 m 个 %.3f (t=%.1f, m=%d)' % (k, a[0], a[1], c[0], c[1], c[2]))
print()
print('每题各取 80% 召回点再取“与”：召回 0.8^k，精确率')
for k, p, d in ((2, 0.15, 2.0), (4, 0.20, 1.6), (6, 0.25, 1.3)):
    # 单题召回 0.8 的阈值：Phi(d - t) = 0.8
    lo, hi = -5.0, 5.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if Phi(d - mid) > 0.8:
            lo = mid
        else:
            hi = mid
    t = (lo + hi) / 2
    tpr = 0.8 ** k
    fpr = (p * 0.8 + (1 - p) * Phi(-t)) ** k
    print(' k=%d | 召回 %.3f | 精确率 %.3f' % (k, tpr, PRIOR * tpr / (PRIOR * tpr + (1 - PRIOR) * fpr)))
