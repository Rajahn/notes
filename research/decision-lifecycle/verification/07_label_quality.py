"""第 7 章：怎么检验参照答案可不可靠。"""
import numpy as np
from common import binom_cdf, binom_sf, interval, pad, pct

rng = np.random.default_rng(20261224)

print("一、同样是 90% 一致，kappa 可以差很多")
print("（两个人各判 100 件；表里依次是：都说有 / 甲有乙无 / 甲无乙有 / 都说无）")
for name, (a, b, c, d) in (("有和无各占一半", (45, 5, 5, 45)), ("有很常见", (85, 5, 5, 5))):
    n = a + b + c + d
    po = (a + d) / n
    p1, p2 = (a + b) / n, (a + c) / n
    pe = p1 * p2 + (1 - p1) * (1 - p2)
    q = (p1 + p2) / 2
    pe1 = 2 * q * (1 - q)
    pe_alpha = 1 - 2 * q * (1 - q) * n * 2 / (2 * n - 1)
    alpha = 1 - (1 - po) / (1 - pe_alpha)
    print(f"  {pad(name, 16)} {a}/{b}/{c}/{d}  一致率 {pct(po)}  碰巧一致 {pct(pe)}  "
          f"kappa {(po-pe)/(1-pe):.2f}  Krippendorff alpha {alpha:.2f}  AC1 {(po-pe1)/(1-pe1):.2f}")

print()
print("二、抽查多少件，才能把错误率说到什么程度（95% 区间）")
for n, k in ((50, 2), (100, 4), (200, 8), (500, 20), (1000, 40)):
    lo, hi = interval(k, n)
    print(f"  抽查 {n:>4} 件，查出 {k:>2} 件错（4%）：实际错误率在 {pct(lo)} 到 {pct(hi)} 之间")

print()
print("三、参照答案错一点，量出来的精度和召回会差多少")
print("  设 1000 件里 160 件应支持；程序实际精度 95%、召回 75%")


def measured(miss, extra, real_p=0.95, real_r=0.75, pos=160, neg=840):
    tp = pos * real_r
    fp = tp / real_p - tp
    label_pos = pos * (1 - miss) + neg * extra
    agree = tp * (1 - miss) + fp * extra
    return agree / (tp + fp), agree / label_pos


for miss, extra in ((0, 0), (0.05, 0.01), (0.05, 0.02), (0.10, 0.02), (0.10, 0.04)):
    p, r = measured(miss, extra)
    print(f"  应支持的被标成不支持 {pct(miss,0):>3}，不该支持的被标成支持 {pct(extra,0):>2} → 量出精度 {pct(p)}、召回 {pct(r)}")
p, r = measured(0.05, 0.02, 1.0, 1.0)
print(f"  完全正确的程序，在 5% / 2% 的标错下量出来也只有：精度 {pct(p)}、召回 {pct(r)}")

print()
print("四、控制题（事先知道答案的题）能不能分出马虎的人")
for total, need in ((10, 8), (20, 17), (30, 26), (50, 43)):
    good = binom_sf(need, total, 0.95)
    bad = binom_sf(need, total, 0.70)
    print(f"  {total} 道题，对 {need} 道算过：准确率 95% 的人通过 {pct(good)}，准确率 70% 的人通过 {pct(bad)}")


def two_test_em(tables, steps=4000):
    """两位判定者、两批个案，没有标准答案，估计各自的准确程度（Hui–Walter 的设定，用 EM 求解）。
    tables[g] = [两位都说有, 只有甲说有, 只有乙说有, 都说无]
    """
    share = [0.4, 0.2]
    se, sp = [0.8, 0.8], [0.8, 0.8]
    calls = [(1, 1), (1, 0), (0, 1), (0, 0)]
    for _ in range(steps):
        num_se, num_sp, den_p, den_n = [0, 0], [0, 0], 0.0, 0.0
        new_share = []
        for g, table in enumerate(tables):
            tot_p = 0.0
            for (x, y), cnt in zip(calls, table):
                like_p = share[g] * (se[0] if x else 1 - se[0]) * (se[1] if y else 1 - se[1])
                like_n = (1 - share[g]) * (1 - sp[0] if x else sp[0]) * (1 - sp[1] if y else sp[1])
                w = like_p / (like_p + like_n)
                tot_p += w * cnt
                den_p += w * cnt
                den_n += (1 - w) * cnt
                for i, v in enumerate((x, y)):
                    if v:
                        num_se[i] += w * cnt
                    else:
                        num_sp[i] += (1 - w) * cnt
            new_share.append(tot_p / sum(table))
        share = new_share
        se = [v / den_p for v in num_se]
        sp = [v / den_n for v in num_sp]
    return share, se, sp


def simulate(n, share, se, sp, shared_error, rng):
    """shared_error：两位在同一件上一起错的额外概率（例如材料本身误导）。"""
    y = rng.random(n) < share
    a = np.where(y, rng.random(n) < se[0], rng.random(n) >= sp[0])
    b = np.where(y, rng.random(n) < se[1], rng.random(n) >= sp[1])
    trap = rng.random(n) < shared_error
    a = np.where(trap, ~y, a)
    b = np.where(trap, ~y, b)
    return [int((a & b).sum()), int((a & ~b).sum()), int((~a & b).sum()), int((~a & ~b).sum())]


print()
print("五、没有标准答案时，用两批占比不同的个案反推两位判定者各自的准确程度")
print("  实际：甲认出 90%、认对 95%；乙认出 80%、认对 97%；两批应支持的占比 16% 和 32%，各 1500 件")
for name, trap in (("两位的错互不相关", 0.0), ("有 6% 的个案会让两位一起错", 0.06)):
    rows = []
    for _ in range(120):
        t = [simulate(1500, s, (0.90, 0.80), (0.95, 0.97), trap, rng) for s in (0.16, 0.32)]
        share, se, sp = two_test_em(t, steps=600)
        rows.append([share[0], share[1], se[0], sp[0], se[1], sp[1]])
    m, s = np.mean(rows, axis=0), np.std(rows, axis=0)
    real = [0.9 * (1 - trap), 0.95 * (1 - trap), 0.8 * (1 - trap), 0.97 * (1 - trap)]
    print(f"  {name}：")
    print(f"    估计的占比 {pct(m[0])}、{pct(m[1])}")
    print(f"    甲：认出 {pct(m[2])}（实际 {pct(real[0])}），认对 {pct(m[3])}（实际 {pct(real[1])}）")
    print(f"    乙：认出 {pct(m[4])}（实际 {pct(real[2])}），认对 {pct(m[5])}（实际 {pct(real[3])}）")
    print(f"    120 次重复里，“甲认出的比例”上下浮动 {pct(s[2])}")

print()
print("六、自动找标错：随机标错好找，边界上的标错难找（用置信学习的做法）")


def confident(prob, given):
    """prob：模型给出的“应支持”概率（没有用到该样本自己的答案）；given：现有答案。返回被指为标错的样本。"""
    t1 = prob[given == 1].mean()
    t0 = (1 - prob)[given == 0].mean()
    says1, says0 = prob >= t1, (1 - prob) >= t0
    return ((given == 0) & says1 & ~says0) | ((given == 1) & says0 & ~says1)


for name in ("随机标错", "只在边界上标错"):
    found = []
    for _ in range(400):
        n = 2000
        z = rng.normal(0, 2.2, n)
        prob = 1 / (1 + np.exp(-(z - 1.2)))
        y = (rng.random(n) < prob).astype(int)
        if name == "随机标错":
            flip = rng.random(n) < 0.08
        else:
            near = np.abs(prob - 0.5)
            flip = np.zeros(n, bool)
            flip[np.argsort(near + rng.random(n) * 0.25)[: int(0.08 * n)]] = True
        given = np.where(flip, 1 - y, y)
        flag = confident(prob, given)
        found.append((flag.sum(), (flag & flip).sum() / max(1, flag.sum()), (flag & flip).sum() / flip.sum()))
    f = np.mean(found, axis=0)
    print(f"  {pad(name, 16)}：指出 {f[0]:.0f} 件，其中真标错 {pct(f[1])}；全部标错里找回 {pct(f[2])}")

print()
print("七、判断的噪声拆成三部分（虚构的 3 人 × 5 件 × 2 次打分，满分 10）")
score = np.array([  # 人, 件, 次
    [[7, 7], [3, 4], [8, 8], [2, 2], [5, 6]],
    [[5, 5], [2, 1], [7, 6], [1, 1], [6, 6]],
    [[6, 7], [5, 5], [7, 8], [3, 3], [3, 4]],
], dtype=float)
P, C, R = score.shape
cell = score.mean(axis=2)
ms_occ = score.var(axis=2, ddof=1).mean()
person, case, grand = cell.mean(axis=1), cell.mean(axis=0), cell.mean()
ms_p = C * R * ((person - grand) ** 2).sum() / (P - 1)
ms_pc = R * ((cell - person[:, None] - case[None, :] + grand) ** 2).sum() / ((P - 1) * (C - 1))
v_pattern = max(0.0, (ms_pc - ms_occ) / R)
v_level = max(0.0, (ms_p - ms_pc) / (C * R))
total = v_level + v_pattern + ms_occ
print(f"  宽严差异（有人总体偏高） {v_level:.2f}，占 {pct(v_level/total,0)}")
print(f"  因案而异（同一个人对某些个案偏高） {v_pattern:.2f}，占 {pct(v_pattern/total,0)}")
print(f"  前后不一（同一个人两次不同） {ms_occ:.2f}，占 {pct(ms_occ/total,0)}")
