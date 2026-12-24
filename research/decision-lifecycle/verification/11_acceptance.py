"""第 11 章：验收需要多少件；反复看、反复挑会造成多大的虚高。"""
import numpy as np
from common import binom_cdf, binom_sf, lower_bound, pad, pct

rng = np.random.default_rng(20261224)

print("一、要有 95% 的把握说“精度不低于 90%”，判支持的个案里允许错几件、要查几件")
plans = []
for wrong in range(0, 11):
    n = wrong + 1
    while binom_cdf(wrong, n, 0.10) > 0.05:
        n += 1
    plans.append((n, wrong))
print("  " + "；".join(f"错 {c} 件需 {n} 件" for n, c in plans))

print()
print("二、同一个验收方案，实际精度不同的程序各有多大机会通过（操作特性曲线）")
print("  " + pad("方案", 26) + "".join(pad(pct(p, 0), 8) for p in (0.80, 0.85, 0.90, 0.93, 0.95, 0.97, 0.99)))
for n, c in (plans[0], plans[2], plans[5], plans[10]):
    print("  " + pad(f"查 {n} 件，最多错 {c} 件", 26)
          + "".join(pad(pct(binom_cdf(c, n, 1 - p), 0), 8) for p in (0.80, 0.85, 0.90, 0.93, 0.95, 0.97, 0.99)))

print()
print("三、要有 95% 的把握说“召回不低于 70%”，需要多少件应支持的个案（使通过机会达到 80%）")
for real in (0.75, 0.80, 0.85, 0.90):
    n = 10
    while True:
        k = next((k for k in range(int(0.7 * n), n + 1) if lower_bound(k, n) >= 0.70), None)
        if k is not None and binom_sf(k, n, real) >= 0.80:
            break
        n += 1 if n < 100 else 5
    print(f"  实际召回 {pct(real, 0)}：约 {n} 件应支持的个案，其中至少找到 {k} 件")

print()
print("四、边查边看、够好就停，会把不合格的放过去（实际精度正好 90%，合格要求是高于 90%）")
print("  每查 20 件看一次，只要当时的 95% 下限达到 90% 就宣布合格，最多查 400 件")
runs = 4000
need = {}
for n in range(20, 401, 20):
    need[n] = next((k for k in range(int(0.9 * n), n + 1) if lower_bound(k, n) >= 0.90), n + 1)
for real in (0.85, 0.88, 0.90):
    x = (rng.random((runs, 400)) < real).cumsum(axis=1)
    early = np.zeros(runs, bool)
    for n, k in need.items():
        early |= x[:, n - 1] >= k
    once = x[:, 399] >= need[400]
    print(f"  实际精度 {pct(real, 0)}：只在最后看一次，误放 {pct(once.mean())}；边查边看，误放 {pct(early.mean())}")

print()
print("五、同一份验收数据反复用：每个新版本实际都一样，只保留看上去更好的")
print("  验收数据 308 件，其中 89 件应支持；每个版本实际召回 50%")
for k in (1, 3, 10, 40):
    best = rng.binomial(89, 0.5, size=(40000, k)).max(axis=1) / 89
    print(f"  试过 {k:>2} 个版本：留下来的版本看上去召回 {pct(best.mean())}，实际 50.0%，虚高 {100*(best.mean()-0.5):.1f} 个百分点")

print()
print("六、逐件累计证据的检验（Wald 序贯概率比检验）平均要查几件")
print("  要分清“精度 88%”和“精度 95%”，两种错误各控制在 5%")
p0, p1 = 0.88, 0.95
up, down = np.log(0.95 / 0.05), np.log(0.05 / 0.95)
s1, s0 = np.log(p1 / p0), np.log((1 - p1) / (1 - p0))
for real in (0.80, 0.88, 0.92, 0.95, 0.98):
    x = rng.random((4000, 1500)) < real
    path = np.where(x, s1, s0).cumsum(axis=1)
    stop = np.argmax((path >= up) | (path <= down), axis=1)
    ok = path[np.arange(4000), stop] >= up
    print(f"  实际精度 {pct(real, 0)}：平均查 {stop.mean()+1:.0f} 件就能停，判为合格的比例 {pct(ok.mean())}")
n = 20
while True:
    c = max((c for c in range(0, n) if binom_cdf(c, n, 1 - p0) <= 0.05), default=None)
    if c is not None and binom_cdf(c, n, 1 - p1) >= 0.95:
        break
    n += 1
print(f"  固定件数的方案要达到同样的把握，需查 {n} 件（最多错 {c} 件）")

from functools import lru_cache
from math import lgamma, log


@lru_cache(maxsize=None)
def least(n, need):
    """n 件里至少要对几件，95% 下限才达到 need（与逐件算 Clopper–Pearson 下限等价，但快得多）。"""
    k = np.arange(n + 1)
    lg = np.array([lgamma(v + 1) for v in range(n + 1)])
    pmf = np.exp(lg[n] - lg[k] - lg[n - k] + k * log(need) + (n - k) * log(1 - need))
    tail = np.cumsum(pmf[::-1])[::-1]            # P(X >= k)
    ok = np.where(tail <= 0.05)[0]
    return int(ok[0]) if len(ok) else n + 1


print()
print("七、精度和召回要同时过关：从真实流量里随机抽 N 件（16% 应支持），两条各按 95% 下限判断")
print("  要求：精度下限 ≥ 90% 且召回下限 ≥ 70%")
print("  " + pad("程序的实际水平（精度/召回）", 30) + "".join(pad(f"{n} 件", 10) for n in (400, 800, 1200, 2000, 3000)))
for p_real, r_real in ((0.90, 0.85), (0.95, 0.70), (0.93, 0.78), (0.95, 0.80), (0.97, 0.80), (0.97, 0.85)):
    row = []
    for n in (400, 800, 1200, 2000, 3000):
        pos = rng.binomial(n, 0.16, 3000)
        tp = rng.binomial(pos, r_real)
        fp = rng.binomial(n - pos, 0.16 * r_real * (1 - p_real) / p_real / 0.84)
        ok = [t >= least(int(t + f), 0.90) and t >= least(int(q), 0.70) for t, f, q in zip(tp, fp, pos) if t + f]
        row.append(sum(ok) / 3000)
    note = "（精度刚好在线上，不该过）" if p_real == 0.90 else "（召回刚好在线上，不该过）" if r_real == 0.70 else ""
    print("  " + pad(f"{pct(p_real, 0)} / {pct(r_real, 0)}", 30) + "".join(pad(pct(v, 0), 10) for v in row) + note)

print()
print("八、挑门槛时怎样保证真的达标：直接挑，和从严到松逐个检验")
print("  1000 件有答案的数据（约 16% 应支持），每件有一个把握分数；目标精度 90%。重复 2000 次")
grid = np.round(np.arange(0.98, 0.20, -0.02), 2)


def draw(n):
    z = rng.normal(0, 1, n)
    score = 1 / (1 + np.exp(-(5 * z - 5.4)))
    return score, rng.random(n) < score


score_big, y_big = draw(600000)
true_prec = {t: y_big[score_big >= t].mean() for t in grid}
true_rec = {t: (y_big & (score_big >= t)).sum() / y_big.sum() for t in grid}
print(f"  应支持 {pct(y_big.mean())}；实际精度刚好 90% 的门槛处，召回 "
      f"{pct(max(true_rec[t] for t in grid if true_prec[t] >= 0.90))}")
got = {"直接挑量出来精度够 90% 的最松门槛": [], "从严到松逐个检验，第一次不能确认就停": []}
for _ in range(2000):
    s, y = draw(1000)
    order = np.argsort(-s)
    hit = np.cumsum(y[order])
    count = np.searchsorted(-s[order], -grid, side="right")
    naive = safe = None
    alive = True
    for t, n in zip(grid, count):
        if n < 1:
            continue
        k = int(hit[n - 1])
        if n >= 20 and k / n >= 0.90:
            naive = t
        if alive and n >= 29:
            if k >= least(int(n), 0.90):
                safe = t
            else:
                alive = False
    got["直接挑量出来精度够 90% 的最松门槛"].append(naive)
    got["从严到松逐个检验，第一次不能确认就停"].append(safe)
for name, picks in got.items():
    have = [t for t in picks if t is not None]
    bad = np.mean([true_prec[t] < 0.90 for t in have]) if have else 0
    rec = np.mean([true_rec[t] for t in have]) if have else 0
    print("  " + pad(name, 42) + f"选得出门槛的 {pct(len(have)/len(picks), 0)}；其中实际精度不到 90% 的 {pct(bad)}；平均召回 {pct(rec)}")

print()
print("九、分四格抽样，用几百件同时验收精度和召回")
print("  总体 6000 件，16% 应支持；四格 = 程序结论 × 强 AI 结论；强 AI 平时认出 85%、认对 95%")
print("  精度和召回都按“估计值 − 1.645 × 标准误”作为 95% 下限；每格的标准误用（查出数+1）/（件数+2）来算，防止查出 0 件时误以为没有误差")


def stratified(p_real, r_real, catch_missed, alloc, runs=20000, total=6000):
    pos = round(total * 0.16)
    tp = round(pos * r_real)
    fp = round(tp / p_real - tp)
    fn, tn = pos - tp, total - pos - fp
    size = np.array([[round(tp * 0.85), round(fp * 0.05)], [tp - round(tp * 0.85), fp - round(fp * 0.05)],
                     [round(fn * catch_missed), round(tn * 0.05)],
                     [fn - round(fn * catch_missed), tn - round(tn * 0.05)]])
    N = size.sum(1).astype(float)
    est, var = [], []
    for (a, b), n, m in zip(size, alloc, N):
        n = min(n, int(m))
        k = rng.hypergeometric(a, b, n, runs)
        soft = (k + 1) / (n + 2)
        est.append(k / n * m)
        var.append(m * m * soft * (1 - soft) / n * (1 - n / m))
    T = est[0] + est[1]
    F = est[2] + est[3]
    said = N[0] + N[1]
    prec, se_p = T / said, np.sqrt(var[0] + var[1]) / said
    rec = T / (T + F)
    se_r = np.sqrt((1 - rec) ** 2 * (var[0] + var[1]) + rec ** 2 * (var[2] + var[3])) / (T + F)
    return ((prec - 1.645 * se_p >= 0.90) & (rec - 1.645 * se_r >= 0.70)).mean()


plans = {"共 300 件（40/80/60/120）": (40, 80, 60, 120), "共 400 件（50/100/80/170）": (50, 100, 80, 170),
         "共 600 件（70/130/120/280）": (70, 130, 120, 280)}
for title, catch in (("两者的错互不相关", 0.85), ("常常一起漏：程序漏掉的，AI 只认出 45%", 0.45)):
    print(f"  {title}")
    print("    " + pad("程序的实际水平（精度/召回）", 30) + "".join(pad(k, 28) for k in plans))
    for p_real, r_real in ((0.90, 0.85), (0.95, 0.70), (0.93, 0.78), (0.95, 0.80), (0.97, 0.80), (0.97, 0.85)):
        print("    " + pad(f"{pct(p_real, 0)} / {pct(r_real, 0)}", 30)
              + "".join(pad(pct(stratified(p_real, r_real, catch, a), 0), 28) for a in plans.values()))
