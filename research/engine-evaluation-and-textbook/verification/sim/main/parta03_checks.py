#!/usr/bin/env python3
"""报告 03（架构师决策手册）的数值核对。只用标准库；随机种子固定。

每个小节对应报告 03 的一节，输出里的数字与正文逐一对应。
运行：python3 -B parta03_checks.py > parta03_checks.out
"""
import itertools
import math
import random
from math import comb, log, sqrt, erf


# ---------- 小工具 ----------
def binom_pmf(n, k, p):
    return comb(n, k) * p ** k * (1 - p) ** (n - k)


def binom_cdf(n, k, p):
    """P(X <= k)"""
    if k < 0:
        return 0.0
    return sum(binom_pmf(n, i, p) for i in range(0, min(k, n) + 1))


def binom_sf(n, k, p):
    """P(X >= k)"""
    return 1.0 - binom_cdf(n, k - 1, p)


def hyper_pmf(N, K, n, k):
    if k < 0 or k > K or n - k > N - K or n - k < 0:
        return 0.0
    return comb(K, k) * comb(N - K, n - k) / comb(N, n)


def hyper_sf(N, K, n, k):
    return sum(hyper_pmf(N, K, n, i) for i in range(k, n + 1))


def cp_lower(k, n, alpha=0.05):
    """单侧 Clopper–Pearson 下界：最大的 p 使 P(X >= k | p) <= alpha。"""
    if k == 0:
        return 0.0
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if binom_sf(n, k, mid) > alpha:
            hi = mid
        else:
            lo = mid
    return lo


def Phi(x):
    return 0.5 * (1 + erf(x / sqrt(2)))


P_STAR = 0.8
RATE = (1 - P_STAR) / P_STAR  # 每个干净真阳性附带的误报额度 0.25


# ---------- 1　购买力引理 ----------
print("== S1: 后验排序引理与购买力 ==")


def kappa(b, p=P_STAR):
    """每 1 个干净真阳性的额度，能从纯度为 b 的一层里再买到多少个真阳性。"""
    price = (1 - b) / b - (1 - p) / p
    return math.inf if price <= 0 else ((1 - p) / p) / price


for b in (0.20, 0.348, 0.35, 0.40, 0.50, 0.625, 2 / 3, 0.75):
    price = (1 - b) / b - RATE
    print(f" 纯度 b={b:.3f}: 每买 1 个真阳性耗额度 {price:.3f}; 购买力 kappa={kappa(b):.3f}")


def frac_greedy(etas, p=P_STAR):
    """分数背包：按后验从高到低纳入，直到平均后验降到 p。返回最大 sum(eta*x)。"""
    order = sorted(etas, reverse=True)
    tp = 0.0
    slack = 0.0  # sum (eta - p) x
    for e in order:
        if e >= p:
            tp += e
            slack += e - p
        else:
            need = p - e
            x = min(1.0, slack / need) if need > 0 else 1.0
            tp += e * x
            slack -= need * x
            if x < 1.0:
                break
    return tp


def best_subset(etas, p=P_STAR):
    best = 0.0
    n = len(etas)
    for mask in range(1, 1 << n):
        s = [etas[i] for i in range(n) if mask >> i & 1]
        if sum(s) / len(s) >= p - 1e-12:
            best = max(best, sum(s))
    return best


def best_prefix(etas, p=P_STAR):
    order = sorted(etas, reverse=True)
    best, tot = 0.0, 0.0
    for i, e in enumerate(order, 1):
        tot += e
        if tot / i >= p - 1e-12:
            best = tot
    return best


rng = random.Random(20261209)
viol = 0
gap_max = 0.0
for _ in range(300):
    etas = [round(rng.random(), 3) for _ in range(11)]
    fg, bs, bp = frac_greedy(etas), best_subset(etas), best_prefix(etas)
    if fg < bs - 1e-9 or bs < bp - 1e-9:
        viol += 1
    gap_max = max(gap_max, fg - bp)
print(f" 300 个随机实例（11 例）: 分数贪心 >= 最优子集 >= 最优前缀 的违例数 {viol}; 分数解与最优前缀的最大差 {gap_max:.3f}")


# ---------- 2　第一层：标签与业务定义 ----------
print("== S2: 第一层 标签与业务定义 ==")
w = (0.6896, 0.1999, 0.1105)  # 清晰负 / 清晰正 / 模糊（报告 01 第 3 节的三类模型）
a = (0.0, 0.9833, 0.3483)  # 各类单人判有责率
pos_mass = sum(wi * ai for wi, ai in zip(w, a))
print(f" 单人标签为尺: 正例占比 {pos_mass:.4f}（清晰正贡献 {w[1]*a[1]:.4f}，模糊贡献 {w[2]*a[2]:.4f}）")
print(f" 只判清晰正: 召回 {w[1]*a[1]/pos_mass:.4f} 精确率 {a[1]:.4f}")
x_no_amb = P_STAR * pos_mass / (w[1] * a[1])
print(f" 不碰模糊案时，净水正例召回须 >= {x_no_amb:.4f}")


def feasible_single_ruler(x, f, grid=2001):
    """清晰正召回 x、清晰负误报率 f 时，是否存在模糊案纳入比例 t 使双 80% 成立。"""
    for i in range(grid):
        t = i / (grid - 1)
        tp = w[1] * a[1] * x + w[2] * a[2] * t
        pred = w[1] * x + w[2] * t + w[0] * f
        if pred > 0 and tp / pred >= P_STAR - 1e-12 and tp / pos_mass >= P_STAR - 1e-12:
            return t
    return None


for f in (0.0, 0.005, 0.01, 0.02):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if feasible_single_ruler(mid, f) is None:
            lo = mid
        else:
            hi = mid
    t = feasible_single_ruler(hi, f)
    msg = f"x_min={hi:.3f} (此时模糊案纳入比例 t={t:.3f})" if hi < 0.9999 else "不可行（x=1 也不行）"
    print(f" 清晰负误报率 f={f:.3f}: {msg}")

# lane01 尺（检查集 250 例）
clean_pos, lane_amb_pos, amb_total = 44, 18, 26
lane_pos = clean_pos + lane_amb_pos
print(f" lane01 尺: 正例 {lane_pos}; 多数决神谕的召回 49/62 = {49/62:.4f}; 过线需 TP >= {math.ceil(P_STAR*lane_pos)}")
need_tp = math.ceil(P_STAR * lane_pos)
x_min_lane = (need_tp - lane_amb_pos) / clean_pos
print(f"  即使 26 个争议案全部判正，净水正例也要命中 {need_tp - lane_amb_pos}/44 = {x_min_lane:.3f};"
      f" 此时精确率 {need_tp/(need_tp - lane_amb_pos + amb_total):.3f}")
print(f"  净水全对时，还要在 lane01 判正的 18 个争议案中命中 >= {need_tp - clean_pos} 个，其中多数也判正的只有 5 个")

# 五票直方图的形状检验：中间票（2 或 3 票）
hist = [534, 25, 31, 14, 16, 140]
N = sum(hist)
p_mid_obs = (hist[2] + hist[3]) / N
exp2 = [508.78, 75.19, 4.72, 4.79, 38.59, 127.93]
p_mid_2c = (exp2[2] + exp2[3]) / sum(exp2)
print(f" 每例出现中间票的概率: 实测 {p_mid_obs:.4f}; 二类独立模型 {p_mid_2c:.4f}")
for n in (60, 100, 150):
    best = None
    for c in range(1, 15):
        fa = binom_sf(n, c, p_mid_2c)
        pw = binom_sf(n, c, p_mid_obs)
        if fa <= 0.05:
            best = (c, fa, pw)
            break
    print(f"  抽 {n} 例各 5 票（{5*n} 次人工判断）: 中间票案例数 >= {best[0]} 即判“难度异质”; 误报警 {best[1]:.3f} 检出率 {best[2]:.3f}")
# 三票时两种模型的非一致率
s2, t2, pi2 = 0.9431, 0.9713, 0.2256
nu3_2c = pi2 * (1 - s2 ** 3 - (1 - s2) ** 3) + (1 - pi2) * (1 - t2 ** 3 - (1 - t2) ** 3)
nu3_3c = sum(wi * (1 - ai ** 3 - (1 - ai) ** 3) for wi, ai in zip(w, a))
nu5_3c = sum(wi * (1 - ai ** 5 - (1 - ai) ** 5) for wi, ai in zip(w, a))
print(f" 只有 3 票时的非一致率: 二类模型 {nu3_2c:.4f}; 三类模型 {nu3_3c:.4f}（分不清）; 5 票三类模型 {nu5_3c:.4f}（实测 {86/760:.4f}）")

# 发生率漂移对精确率的影响
for name, tpr, fpr in (("V8", 22 / 44, 5 / 180), ("V6", 26 / 44, 5 / 180)):
    row = []
    for pi in (44 / 224, 0.15, 0.10, 0.05):
        prec = pi * tpr / (pi * tpr + (1 - pi) * fpr)
        row.append(f"pi={pi:.3f}:{prec:.3f}")
    print(f" 发生率漂移 {name}（TPR {tpr:.3f}, FPR {fpr:.4f}）: " + "  ".join(row))
pi_min = None
tpr, fpr = 22 / 44, 5 / 180
# 精确率 >= 0.8 所需的最低发生率
pi_min = 4 * fpr / (tpr + 4 * fpr)
print(f"  V8 的误报率下，精确率 >= 0.8 需要发生率 >= {pi_min:.3f}")


# ---------- 3　第二层：原始材料的信息 ----------
print("== S3: 第二层 原始材料的信息 ==")
for R in (1.0, 0.85, 0.73, 0.6):
    print(f" 可处理机制的端到端召回 R={R:.2f}: 需覆盖现存漏判的 {14/(22*R):.3f}")
print(" 召回上限 V = (1-rho)*(1+kappa(b))，rho 为证据不在材料里的正例占比，b 为该层内的正例纯度:")
for b in (0.20, 0.35, 0.50):
    row = []
    for rho in (0.10, 0.20, 0.25, 0.30, 0.36, 0.40):
        v = min(1.0, (1 - rho) * (1 + kappa(b)))
        row.append(f"{rho:.2f}:{v:.3f}")
    rho_max = 1 - P_STAR / (1 + kappa(b))
    print(f"  b={b:.2f}  " + "  ".join(row) + f"   过 0.8 线要求 rho <= {rho_max:.3f}")

# 材料充分性抽检：从 55 个残余漏判里不放回抽 n 例
NRES = 55
for share0, share1 in ((0.75, 0.50), (0.75, 0.60)):
    K0, K1 = round(NRES * share0), round(NRES * share1)
    for n in (20, 30, 40):
        best = None
        for c in range(0, n + 1):
            alpha = 1 - hyper_sf(NRES, K0, n, c)  # 真实够用却判“不够”
            beta = hyper_sf(NRES, K1, n, c)  # 真实不够却判“够”
            score = max(alpha, beta)
            if best is None or score < best[0]:
                best = (score, c, alpha, beta)
        _, c, alpha, beta = best
        print(f" 抽检 n={n}: 可读 {K0}/55 对 {K1}/55, 阈值“可读数 >= {c} 判够用”: 误判不够 {alpha:.3f}  误判够用 {beta:.3f}")


# ---------- 4　第三层：算子表征与关系分解 ----------
print("== S4: 第三层 算子表征与关系分解 ==")
print(f" 成证档单独可用的负例饱和率上限: 可见集 12/354 = {12/354:.4f}; 检查集 5/180 = {5/180:.4f}")
for k in (5, 8, 15, 30):
    print(f" 抽检 {k} 个命中、0 例不纯: 不纯率上界 双侧 95% 区间上端 {1 - 0.025 ** (1 / k):.3f}; 单侧 95% {1 - 0.05 ** (1 / k):.3f}")
for target in (0.2, 0.1, 0.05):
    k2 = math.ceil(log(0.025) / log(1 - target))
    k1 = math.ceil(log(0.05) / log(1 - target))
    print(f"  要把上界压到 {target:.2f}: 需要连续 {k2} 例纯（双侧口径）; {k1} 例（单侧口径）")

pi = 0.015
print(" 稀疏机制的每端提取误差容限（发生率 1.5%，精确率 0.8）:")
for c in (1.0, 0.30, 0.15):
    row = []
    for k in (1, 3, 5):
        # 精确解：(c - pi) * (1 - (1-e)^k) <= pi/4
        rhs = pi / (4 * (c - pi))
        e_exact = 1 - (1 - rhs) ** (1 / k)
        row.append(f"k={k}: {100*rhs/k:.3f}%（精确 {100*e_exact:.3f}%）")
    tag = "不路由" if c == 1.0 else f"载体流行率 {c:.2f}"
    print(f"  {tag}: " + "  ".join(row))
print(f"  富集倍数 (1-pi)/(c-pi), c=0.15: {(1-pi)/(0.15-pi):.2f}; c=0.30: {(1-pi)/(0.30-pi):.2f}")
for e in (0.0038, 0.0013, 0.0093, 0.0278):
    print(f"  用零差错样本证明 e <= {100*e:.2f}%: 需要 {math.ceil(log(0.05)/log(1-e))} 次无差错读取")

for h in (10, 15, 20):
    c = h // 2 + 1
    fa = binom_sf(h, c, 0.2)
    miss = binom_cdf(h, c - 1, 0.8)
    print(f" 黑图对照 {h} 例: 仍判真的数 >= {c} 即判“读的不是图”; 读图者（残留触发率 0.2）被误判 {fa:.4f}; 不读图者（0.8）漏判 {miss:.4f}")
for q in (0.8, 0.9):
    print(f" 合取链召回（独立时）q={q}: " + "  ".join(f"k={k}:{q**k:.3f}" for k in (2, 3, 4, 5)))
print(f" 近义题有效票数 2/(1+0.683) = {2/1.683:.3f}; 极限 1/0.683 = {1/0.683:.3f}")


# ---------- 5　第四层：搜索与信用分配 ----------
print("== S5: 第四层 搜索与信用分配 ==")
states = {
    "P0 可见": (38, 7, 96), "P0 检查集": (18, 4, 44),
    "V8 可见": (41, 8, 96), "V8 检查集": (22, 5, 44),
    "V6 可见": (49, 7, 96), "V6 检查集": (26, 5, 44),
}
for name, (tp, fp, pos) in states.items():
    allow_now = tp // 4 - fp
    need = math.ceil(P_STAR * pos - 1e-9)
    fp_cap = need // 4
    d_tp, d_fp = need - tp, fp_cap - fp
    print(f" {name}: TP/FP {tp}/{fp}  当前误报额度 {allow_now}  到双 80% 需 +{d_tp} TP、新增 FP <= {d_fp}，"
          f"新增部分的边际精确率 >= {d_tp/(d_tp+d_fp):.3f}")
for pi_m in (0.01, 0.015, 0.03, 0.05):
    print(f" 发生率 {pi_m:.3f}: 48 例零命中概率 {(1-pi_m)**48:.3f}; 要把零命中概率压到 5% 需 {math.ceil(log(0.05)/log(1-pi_m))} 例随机样本")
print(f" 载体路由后（流行率 15%，路由误触发 5%）450 例里专项读取数约 {450*0.15 + 450*0.85*0.05:.0f}")
# “九试一中”的门禁通量：好机制整链通过率 0.19–0.49（报告 02 的 2.3 节）
for good in (3, 5):
    row = []
    for p in (0.19, 0.49):
        le1 = binom_cdf(good, 1, p)
        row.append(f"通过率 {p:.2f}: {le1:.3f}")
    print(f" {good} 个真有效的小机制里至多采用 1 个的概率: " + "  ".join(row))
print(f" 全套诊断的调用账: 材料抽检 40 + 黑图对照 15 + 路由富集抽检 30 + 复读 0 = 85 次，占预算 {85/4000:.4f}")


# ---------- 6　第五层：有限样本的分辨率 ----------
print("== S6: 第五层 有限样本的分辨率 ==")
print(f" 检查集一例正例 = {100/44:.2f} pp 召回; 可见集一例 = {100/96:.2f} pp")
for r in (0.80, 0.85, 0.88, 0.90):
    print(f" 真实召回 {r:.2f}: 44 例上读出 >= 36 的概率 {binom_sf(44, 36, r):.3f}")
print(" 以单侧 95% 下界证明召回 >= 0.8、把握 0.8 所需的正例数（精确二项）:")
pos_rate = 44 / 224
for r in (0.85, 0.88, 0.90, 0.95):
    found = None
    for n in range(10, 1200):
        # 最小的 k 使下界 >= 0.8，即 P(X >= k | 0.8) <= 0.05
        k = None
        lo, hi = 0, n
        # 单调：找最小 k
        for kk in range(int(0.8 * n), n + 1):
            if binom_sf(n, kk, 0.8) <= 0.05:
                k = kk
                break
        if k is None:
            continue
        if binom_sf(n, k, r) >= 0.8:
            # 检查之后是否保持（二项的锯齿）：要求连续 5 个 n 都满足
            ok = True
            for n2 in range(n + 1, n + 6):
                k2 = next(kk for kk in range(int(0.8 * n2), n2 + 1) if binom_sf(n2, kk, 0.8) <= 0.05)
                if binom_sf(n2, k2, r) < 0.8:
                    ok = False
                    break
            if ok:
                found = (n, k)
                break
    n, k = found
    print(f"  真实召回 {r:.2f}: 正例 >= {n}（其中须命中 >= {k}）; 按检查集的正例占比折合约 {n/pos_rate:.0f} 例")
for target in (0.05, 0.02, 0.01):
    print(f" 复读零翻转要把翻判率上界压到 {target:.2f}: 需 {math.ceil(log(0.05)/log(1-target))} 例")
print(f" 36 例零翻转的上界 {1 - 0.05 ** (1/36):.4f}")
print(f" 模块全对 n 例的精确率下界: n=9 {0.05**(1/9):.3f}  n=13 {0.05**(1/13):.3f}  n=14 {0.05**(1/14):.3f}")
# 符号检验
print(f" 符号检验 +4/-1 单侧 p = {binom_sf(5, 4, 0.5):.4f}; 0 害时单侧 0.05 需 {next(k for k in range(1, 20) if 0.5**k <= 0.05)} 个净改对")
# 配对差的分辨率：召回差的标准误（只有不一致对贡献）
for d in (2, 4, 6, 8):
    print(f"  检查集上 {d} 个不一致对: 召回差的标准误上限约 {100*sqrt(d)/44:.2f} pp")


# ---------- 7　补充：正文里用到的几个小数 ----------
print("== S7: 补充 ==")
# 试读作为“否决检验”：36 次读取里提取差错 >= 2 次即否决
for e in (0.0093, 0.03, 0.05, 0.10):
    print(f" 每次提取差错率 {e:.4f}: 36 次读取中差错 >= 2 的概率 {binom_sf(36, 2, e):.3f}")
# 先净化后扩张：去掉 1 个存量误报释放 1 个额度，可放行多少个纯度为 b 的新增真阳性
for b in (0.625, 2 / 3, 0.70, 0.75):
    price = (1 - b) / b - RATE
    print(f" 去掉 1 个存量误报，可多放行纯度 {b:.3f} 的新增真阳性 {1/price:.2f} 个")
# 不可分割的格子：按纯度排序不再最优的小例子
cells = {"B": (3, 2), "C": (1, 1)}
base_tp, base_fp = 4, 0
best = None
for mask in range(4):
    tp, fp, names = base_tp, base_fp, []
    for i, (name, (a_, b_)) in enumerate(cells.items()):
        if mask >> i & 1:
            tp += a_
            fp += b_
            names.append(name)
    ok = tp / (tp + fp) >= P_STAR - 1e-12
    print(f"  纳入 {names or '无'}: TP {tp} FP {fp} 精确率 {tp/(tp+fp):.3f} {'可行' if ok else '不可行'}")
# P0 的两把尺子
print(f" P0 在净水集上合并的精确率 (38+18)/(38+18+7+4) = {56/67:.4f}")
# 检查集一侧的路由补读数
print(f" 检查集 224 例的专项补读数约 {224*0.15 + 224*0.85*0.05:.0f}")
# 误报一例对精确率的影响
for tp, fp in ((22, 5), (26, 5), (41, 8)):
    print(f" TP/FP {tp}/{fp}: 多 1 个误报，精确率 {tp/(tp+fp):.4f} -> {tp/(tp+fp+1):.4f}（-{100*(tp/(tp+fp)-tp/(tp+fp+1)):.2f} pp）")
# 发生率与“一例”的换算：检查集正例数 n 时的召回步长
for n in (30, 44, 100, 153):
    print(f" 正例 {n} 个: 一例 = {100/n:.2f} pp")

# 两把尺子同时过线（检查集 250 例：净水 44 正 / 180 负；争议 26 例，lane01 判正 18 个，
# 其中多数也判正 5 个；lane01 判负的 8 个里多数判正 m 个）
print(" 两把尺子（lane01 与五票多数决）同时双 80%:")
for m in (0, 1, 2):
    maj_pos = 5 + m
    # 策略 A：争议案全判正；策略 B：争议案全判负（净水部分全对）
    pa_maj = (44 + maj_pos) / 70
    rb_lane = 44 / 62
    rb_maj = 44 / (44 + maj_pos)
    # 混合策略：争议案中判正比例 t（与两位裁判的分歧无关地抽取），净水召回 x、净水误报 F
    def window(x, F):
        lo = (0.8 * 62 - 44 * x) / 18
        hi = (0.2 * 44 * x - 0.8 * F) / (0.8 * 26 - maj_pos)
        # 多数决尺下的召回
        return max(lo, 0.0), min(hi, 1.0)
    lo, hi = window(1.0, 0)
    # 窗口非空所需的最小净水召回
    def x_min(F):
        a, b = 0.0, 1.0
        for _ in range(60):
            mid = (a + b) / 2
            l, h = window(mid, F)
            ok = l <= h and (44 * mid + maj_pos * l) / (44 + maj_pos) >= 0.8
            if ok:
                b = mid
            else:
                a = mid
        return b
    print(f"  m={m}: 全判正在多数决尺下精确率 {pa_maj:.3f}; 全判负在 lane01 尺下召回 {rb_lane:.3f}、多数决尺下召回 {rb_maj:.3f};"
          f" 净水全对时可行的判正比例 t∈[{lo:.3f},{hi:.3f}];"
          f" 窗口非空需净水召回 >= {x_min(0):.3f}（净水误报 0）/ {x_min(4):.3f}（净水误报 4）")

# 单人尺下第一层的损耗 Delta_1 = 1 - V(W)：W 知道每例属于哪一类
clear_tp = w[1] * a[1]
clear_fp = w[1] * (1 - a[1])
allow = clear_tp * RATE - clear_fp
price_amb = (1 - a[2]) / a[2] - RATE
bought = min(w[2] * a[2], allow / price_amb)
VW = (clear_tp + bought) / pos_mass
print(f" 单人尺: V(W) = {VW:.4f}（模糊案纳入比例 {bought/(w[2]*a[2]):.3f}）; 不碰模糊案时 {clear_tp/pos_mass:.4f};"
      f" Delta_1 = {1-VW:.4f} 或 {1-clear_tp/pos_mass:.4f}")

# 材料抽检的对照组：10 例最近邻真负例里被说成“证据可见”的例数
for fp_rate in (0.05, 0.10, 0.30):
    print(f" 审阅人在对照负例上的误认率 {fp_rate:.2f}: 10 例里 >= 3 例的概率 {binom_sf(10, 3, fp_rate):.3f}")
# 抽检 30 例时可读占比估计的精度（超几何，从 55 里抽 30）
for K in (41, 33, 28):
    mean = 30 * K / 55
    var = 30 * (K / 55) * (1 - K / 55) * (55 - 30) / (55 - 1)
    print(f" 真实可读 {K}/55: 30 例里可读数的均值 {mean:.1f} 标准差 {sqrt(var):.2f}（占比 ±{100*sqrt(var)/30:.1f} pp）")


# ---------- 8　第 5–8 节补充：准入线、区间、V8 演练 ----------
print("== S8: 准入线递推、区间与 V8 演练 ==")


def admission(tp, fp, npos, r=0.8, p=P_STAR):
    """还差的真阳性 m、终点还容得下的新增误报 F、剩余增量的最低平均边际精确率 m/(m+F)。"""
    need = math.ceil(r * npos - 1e-12) - tp
    room = math.floor((tp + need) * (1 - p) / p + 1e-12) - fp
    return need, room, need / (need + room) if need + room > 0 else float("nan")


for name, tp, fp, npos in (("P0 可见", 38, 7, 96), ("V8 可见", 41, 8, 96), ("P0 检查", 18, 4, 44), ("V8 检查", 22, 5, 44)):
    m, F, lam = admission(tp, fp, npos)
    print(f" {name}: 还差 {m} 个真阳性，终点还容 {F} 个新增误报，准入线 {lam:.4f}")

# 命题 5.1：采用 (a,b) 后准入线上升 当且仅当 a/(a+b) < 当前准入线（穷举核对）
viol = 0
checked = 0
for m in range(2, 40):
    for F in range(1, 15):
        lam = m / (m + F)
        for a_ in range(0, m):
            for b_ in range(0, F + 1):
                if a_ + b_ == 0 or (m - a_) + (F - b_) == 0:
                    continue
                lam2 = (m - a_) / ((m - a_) + (F - b_))
                q = a_ / (a_ + b_)
                checked += 1
                if (lam2 > lam + 1e-12) != (q < lam - 1e-12) and abs(q - lam) > 1e-12:
                    viol += 1
print(f" 命题 5.1 穷举 {checked} 组 (m,F,a,b): 违例 {viol}")

# 从 V8 检查集出发，连续采用“保本”增量（+2 TP / +1 FP，边际精确率 2/3）
tp, fp = 22, 5
for j in range(0, 5):
    m, F, lam = admission(tp + 2 * j, fp + j, 44)
    L = (44 - (tp + 2 * j)) + 2 * (fp + j)
    prec = (tp + 2 * j) / (tp + 2 * j + fp + j)
    print(f"  采用 {j} 个保本增量后: TP/FP {tp+2*j}/{fp+j} 代价 {L} 精确率 {prec:.4f} 还差 {m}，还容 {F}，准入线 {lam:.3f}")
# 同样四步，换成严格降代价的增量（+3 TP / +1 FP，边际精确率 0.75）
for j in range(0, 5):
    m, F, lam = admission(tp + 3 * j, fp + j, 44)
    L = (44 - (tp + 3 * j)) + 2 * (fp + j)
    prec = (tp + 3 * j) / (tp + 3 * j + fp + j)
    lam_s = f"{lam:.3f}" if m > 0 else "—"
    print(f"  采用 {j} 个 0.75 的增量后: TP/FP {tp+3*j}/{fp+j} 代价 {L} 精确率 {prec:.4f} 还差 {m}，还容 {F}，准入线 {lam_s}")
# 对照：先净化存量误报
for k in range(0, 4):
    m, F, lam = admission(22, 5 - k, 44)
    print(f"  检查集净化 {k} 个存量误报后: 还差 {m}，还容 {F}，准入线 {lam:.3f}")
for k in range(0, 4):
    m, F, lam = admission(41, 8 - k, 96)
    print(f"  可见集净化 {k} 个存量误报后: 还差 {m}，还容 {F}，准入线 {lam:.3f}")

print(f" 16 条分支的非空并集数 2^16-1 = {2**16-1}")


def cp_two_sided(k, n, alpha=0.05):
    def upper(k, n, a):
        if k == n:
            return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(80):
            mid = (lo + hi) / 2
            if binom_cdf(n, k, mid) > a:
                lo = mid
            else:
                hi = mid
        return lo
    return cp_lower(k, n, alpha / 2), upper(k, n, alpha / 2)


for name, k, n in (("V8 检查集召回 22/44", 22, 44), ("V8 检查集精确率 22/27", 22, 27),
                   ("V8 可见集召回 41/96", 41, 96), ("V8 可见集精确率 41/49", 41, 49),
                   ("V6 检查集召回 26/44", 26, 44), ("V6 检查集精确率 26/31", 26, 31)):
    lo, hi = cp_two_sided(k, n)
    print(f" {name}: 点估计 {k/n:.4f}，双侧 95% 精确区间 [{lo:.3f}, {hi:.3f}]")

# 读数的标准差
for r, n, what in ((0.5, 44, "检查集召回"), (0.8, 44, "检查集召回"), (0.8, 27, "检查集精确率(27 个判正)"),
                   (0.8, 44, "检查集精确率(44 个判正)"), (0.5, 96, "可见集召回"), (0.8, 96, "可见集召回")):
    print(f" 真实水平 {r:.2f} 时 {what} 在 n={n} 上的标准差 {100*sqrt(r*(1-r)/n):.1f} pp")

# 检查人口加大后，“读出召回 >= 0.8”的概率
for true_r in (0.80, 0.85, 0.88):
    row = []
    for npos in (44, 88, 132, 220, 440):
        need = math.ceil(0.8 * npos - 1e-12)
        row.append(f"{npos} 个正例 {binom_sf(npos, need, true_r):.3f}")
    print(f" 真实召回 {true_r:.2f}: 读出 >= 0.8 的概率  " + "  ".join(row))

# 无守卫随机批次的零命中概率（发生率 1.5%）
print(" 发生率 1.5% 时零命中概率: " + "  ".join(f"{n} 例 {(1-0.015)**n:.3f}" for n in (24, 36, 48, 96, 199)))

# V8 演练：可见集残余漏判里要读得出来的占比
for R in (1.0, 0.85, 0.73, 0.6):
    print(f" 端到端召回 R={R:.2f}: 可见集 55 个残余漏判里须落在可处理机制上的占比 {36/(55*R):.3f}；检查集 22 个里 {14/(22*R):.3f}")

# 材料抽检结果与召回上限（推论 1.2，层内纯度 0.2；假设材料读不出的正例都在残余漏判里）
for readable in (41, 37, 36, 33, 31, 28):
    rho = (55 - readable) / 96
    V = min(1.0, (1 - rho) * (1 + kappa(0.2)))
    print(f" 残余漏判 55 例里可读 {readable} 例: 读不出的正例占全部正例 {rho:.3f}，召回上限 {V:.3f}")
print(f" 召回上限 >= 0.8 要求读不出的正例不超过 {math.floor(0.25*96)} 例（占 55 例残余漏判的 {0.25*96/55:.3f}）")

# 转录模块并入的期望贡献（发生率 1.5%，路由链 0.9*0.9*0.9）
chain = 0.9 * 0.9 * 0.9
for name, n, misses, need in (("可见集", 450, 55, 36), ("检查集", 224, 22, 14)):
    exp_pos = n * 0.015
    got = exp_pos * chain
    rest_need = need - got
    rest_miss = misses - got
    print(f" {name}: 机制正例期望 {exp_pos:.2f}，经路由链后 {got:.2f}；此后还差 {rest_need:.2f}，"
          f"占剩余漏判 {rest_need/rest_miss:.3f}（R=0.85 时须覆盖 {rest_need/rest_miss/0.85:.3f}，R=0.73 时 {rest_need/rest_miss/0.73:.3f}）")

print(f" 全套诊断 85 次调用占剩余预算 {85/(4000-2240):.3f}；路由补读约 {87+43} 次占剩余预算 {(87+43)/(4000-2240):.3f}")

# 支持数 k（k 例全对、0 例错）能证明的边际精确率：单侧 95% 下界 0.05^(1/k)
print(" k 例全对的边际精确率单侧 95% 下界: " + "  ".join(f"k={k} {0.05**(1/k):.3f}" for k in (3, 5, 8, 9, 12, 14, 19)))
for target, label in ((2 / 3, "保本线 2/3"), (14 / 18, "检查集准入线 0.778"), (0.8, "门槛 0.8"), (0.85, "规划线 0.85")):
    k = math.ceil(log(0.05) / log(target) - 1e-12)
    print(f"  要证明边际精确率 >= {label}: 至少 {k} 例全对")
# 符号检验：k 个改对、0 个改错的单侧 p
print(" k:0 的单侧符号检验 p: " + "  ".join(f"{k}:0 {0.5**k:.4f}" for k in (2, 3, 4, 5, 6)))
# 召回增量 dr 的机制在可见集上的期望改对，以及改对不足 3 例的概率
# （与报告 02 的 2.3 节同一参数化：58 个可救回漏判，各以 dr/0.6 的概率救回）
for dr in (0.015, 0.02, 0.05, 0.09):
    rho = dr / 0.6
    print(f" 召回增量 {100*dr:.1f} pp: 可见集期望改对 {58*rho:.2f} 例，不足 3 例的概率 {binom_cdf(58, 2, rho):.3f}")
# 翻判率上界折合成例数
for n_pop in (224, 450):
    print(f" 翻判率上界 0.0798 折合 {n_pop} 例人口上至多约 {0.0798*n_pop:.1f} 例")

# 第 8 节：材料可读占比 s 与算子端到端召回 R 的交换关系（需 s*R >= 所差/残余漏判）
for s_ in (1.0, 0.9, 0.8, 0.75, 0.7):
    print(f" 残余漏判可读占比 {s_:.2f}: 算子对可读部分的端到端召回须 >= 可见集 {36/55/s_:.3f} / 检查集 {14/22/s_:.3f}")
for readable in (41, 37, 36):
    print(f"  可见集 55 例里可读 {readable} 例: 须救回其中 36 例，即 R >= {36/readable:.3f}")
# 转录模块并入后，检查集剩余增量的准入线（不净化 / 净化 1、2 个存量误报）
rest = 14 - 224 * 0.015 * 0.729
for k in (0, 1, 2):
    print(f" 并入转录模块后检查集还差 {rest:.2f} 个真阳性；净化 {k} 个存量误报时还容 {4+k} 个新增误报，准入线 {rest/(rest+4+k):.3f}")
print(f" 诊断 85 次 + 路由补读 130 次 = {85+130} 次，占剩余预算 {(85+130)/(4000-2240):.3f}")
# 路由列若没有现成的：对冠军判负的案例各读一次面板（V8 可见集判正 49 例、检查集判正 27 例）
route_panel = (450 - 49) + (224 - 27)
print(f" 路由面板: 可见集 {450-49} + 检查集 {224-27} = {route_panel} 次；连同诊断 85 与专项补读 130 合计 {85+130+route_panel} 次，"
      f"占剩余预算 {(85+130+route_panel)/(4000-2240):.3f}；余 {4000-2240-85-130-route_panel} 次")
# 至少需要的采用次数：每个机制在检查集上带来 1–2 个正例
for per in (1, 1.5, 2):
    print(f"  每次采用带来 {per} 个检查集正例: 补 {rest:.1f} 个需要约 {math.ceil(rest/per)} 次采用")

# 第 8 节：V7 的污渍分支（15 TP / 6 FP）作为踏脚石，提纯到 80% 需要什么（整数枚举）
print(" 污渍分支 15/6 提纯后仍 >= 0.8 的 (保留 TP, 剩余 FP) 组合里，各保留数允许的最多剩余误报:")
for keep in range(15, 9, -1):
    max_fp = max(f for f in range(0, 7) if keep / (keep + f) >= 0.8)
    print(f"  保留 {keep} 个真阳性: 误报至多剩 {max_fp} 个（须剔除 >= {6-max_fp} 个）")
q0 = 15 / 21
for sigma in (1.0, 0.9, 0.8):
    print(f"  命题 3.3: q0={q0:.3f}, sigma={sigma:.1f} 时须 eta >= {1 - sigma*q0/(4*(1-q0)):.3f}")
