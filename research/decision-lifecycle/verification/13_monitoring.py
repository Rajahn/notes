"""第 13 章：上线以后怎样发现变化；只看有反馈的个案为什么会看错。"""
import numpy as np
from common import binom_sf, interval, pad, pct

rng = np.random.default_rng(20261224)

print("一、每天 200 件，平时应支持的占比 16%：每天的比例在什么范围内算正常（p 控制图，正负三倍标准差）")
p0, n = 0.16, 200
se = (p0 * (1 - p0) / n) ** 0.5
lo, hi = p0 - 3 * se, p0 + 3 * se
print(f"  标准差 {100*se:.1f} 点；控制线 {pct(lo)} 到 {pct(hi)}")

print()
print("二、占比变了以后，几天能发现（没有变化时，两种办法都调成平均 370 天左右才误报一次）")


def shewhart(p, runs=3000, days=3000, limit=None):
    x = rng.binomial(n, p, size=(runs, days)) / n
    out = np.abs(x - p0) > limit
    first = np.where(out.any(axis=1), out.argmax(axis=1) + 1, days)
    return first.mean()


def cusum(p, h, k, runs=3000, days=3000):
    z = (rng.binomial(n, p, size=(runs, days)) / n - p0) / se
    up = np.zeros(runs)
    down = np.zeros(runs)
    first = np.full(runs, days)
    alive = np.ones(runs, bool)
    for d in range(days):
        up = np.maximum(0, up + z[:, d] - k)
        down = np.maximum(0, down - z[:, d] - k)
        hit = alive & ((up > h) | (down > h))
        first[hit] = d + 1
        alive &= ~hit
        if not alive.any():
            break
    return first.mean()


limit, h, k = 3.0 * se, 4.77, 0.5
print("  " + pad("实际占比变成", 16) + pad("只看每天是否越线", 20) + "累计和（CUSUM）")
for p in (0.16, 0.17, 0.18, 0.20, 0.24):
    print("  " + pad(pct(p, 0), 16) + pad(f"平均 {shewhart(p, limit=limit):.0f} 天", 20) + f"平均 {cusum(p, h, k):.0f} 天")

print()
print("三、只看申诉，会以为自己只犯一种错")
print("  10000 件，程序判支持 1700 件（错 170 件），判不支持 8300 件（错 332 件）")
print("  不该支持却支持了：没有人申诉。该支持却没支持：三成的人申诉")
seen = 0.3 * 332
print(f"  申诉里能看到 {seen:.0f} 件错，全部是“该支持没支持”；实际共错 502 件，错误率 {pct(502/10000, 2)}")
m, est1, est2 = 400, [], []
a = rng.hypergeometric(170, 1530, 200, 20000)
b = rng.hypergeometric(332, 7968, 200, 20000)
print(f"  随机抽查两类各 200 件：查出“错误支持”约 {a.mean():.0f} 件，精度估计 {pct(1-a.mean()/200)}（标准差 {100*np.std(a/200):.1f} 点）；"
      f"查出“漏掉”约 {b.mean():.0f} 件，召回估计 {pct(np.mean((1-a/200)*1700/((1-a/200)*1700+b/200*8300)))}（标准差 "
      f"{100*np.std((1-a/200)*1700/((1-a/200)*1700+b/200*8300)):.1f} 点）")
print(f"  实际精度 {pct(1530/1700)}，实际召回 {pct(1530/(1530+332))}")

print()
print("四、每周随机抽查多少件判“支持”的，多久能发现精度从 92% 掉到 85%")
print("  做法：把最近四周的抽查合起来，查出的错多到“精度 92% 时出现的机会不到 1%”就报警")
for week in (20, 40, 80, 150):
    size = 4 * week
    c = next(c for c in range(size + 1) if binom_sf(c, size, 0.08) < 0.01)
    x = rng.binomial(week, 0.15, size=(8000, 200))
    y = rng.binomial(week, 0.08, size=(8000, 3))
    full = np.concatenate([y, x], axis=1)
    roll = full.cumsum(axis=1)
    roll = roll[:, 3:] - np.concatenate([np.zeros((8000, 1)), roll[:, :-4]], axis=1)
    hit = roll >= c
    first = np.where(hit.any(axis=1), hit.argmax(axis=1) + 1, 200)
    print(f"  每周 {week:>3} 件：四周 {size} 件里错到 {c} 件报警，平均 {first.mean():.1f} 周发现")

print()
print("五、只按申诉来改规则，指标会越来越好看，精度却一路下降（虚构）")
print("  60 种情形，每月 3000 件；判“不支持”而本应支持的，三成申诉并改判；判“支持”而不该支持的，没有人申诉")


def loop(months, audit, runs=300):
    """audit = 每月随机抽查件数；0 表示只看申诉。返回每月的申诉率、精度、召回。"""
    rows = np.zeros((months + 1, 3))
    for _ in range(runs):
        w = rng.dirichlet(np.full(60, 0.6))
        kind = rng.choice(3, 60, p=[0.68, 0.18, 0.14])                 # 基本不该支持 / 说不清 / 基本该支持
        q = np.where(kind == 0, rng.uniform(0.0, 0.06, 60), np.where(kind == 1, rng.uniform(0.15, 0.45, 60), rng.uniform(0.85, 1.0, 60)))
        support = np.where(kind == 2, rng.random(60) < 0.6, rng.random(60) < 0.03)
        seen = np.zeros(60)
        right = np.zeros(60)
        for m in range(months + 1):
            good = (w * q * support).sum()
            said = (w * support).sum()
            appeal = 0.3 * (w * q * ~support).sum()
            rows[m] += [appeal, good / said if said else 1.0, good / (w * q).sum()]
            n = rng.multinomial(3000, w)
            won = rng.binomial(rng.binomial(n, q) * ~support, 0.3)
            if audit:
                look = rng.multinomial(audit, w)
                seen += look
                right += rng.binomial(look, q)
                # 申诉只用来提示该看哪些情形；改不改看随机抽查加定向查看里应支持的比例
                extra = np.where(won >= 8, 10, 0)
                seen += extra
                right += rng.binomial(extra, q)
                enough = seen >= 10
                support = np.where(enough, right / np.maximum(seen, 1) > 0.75, support)
            else:
                support = support | (won >= 8)                          # 申诉成功的多，就改成支持
    return rows / runs


for title, audit in (("只看申诉：某种情形当月申诉成功 8 件以上，就改成支持", 0),
                     ("申诉只用来提示，每月另外随机抽查 150 件，按应支持的比例决定", 150)):
    out = loop(12, audit)
    print("  " + title)
    print("    " + pad("月份", 10) + "".join(pad(f"第 {m} 月", 10) for m in (0, 1, 3, 6, 12)))
    for name, col in (("申诉率", 0), ("精度", 1), ("召回", 2)):
        print("    " + pad(name, 10) + "".join(pad(pct(out[m, col]), 10) for m in (0, 1, 3, 6, 12)))
