"""第三轮正文里用到的直接计算。没有仿真的部分用精确二项分布；最后一段用 20 万次抽样。
计分：命中真 M +1，把 N 判成 M −20，把 U 判成 M −2。"""
from itertools import product
from math import comb
import numpy as np


def tail(k, n, p):
    """P(X ≥ k)，X ~ 二项(n, p)。"""
    return sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))


def interval(k, n, level=.95):
    """精确（Clopper–Pearson）双侧区间。"""
    a = (1 - level) / 2
    def solve(f):
        lo, hi = 0., 1.
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return lo
    low = 0. if k == 0 else solve(lambda p: tail(k, n, p) < a)
    high = 1. if k == n else solve(lambda p: 1 - tail(k + 1, n, p) > a)
    return low, high


print("一、新增命中里真 M 的比例，以及离不亏钱还差多少倍证据")
for name, right, total in (("复用旧读数新增 26 次", 13, 26), ("放宽阈值新增 61 次", 22, 61), ("新提示词命中 20 次", 8, 20)):
    wrong = total - right
    low, high = interval(right, total)
    print(f"  {name}: {right}/{total} = {right/total:.0%}，95% 区间 {low:.2f}–{high:.2f}；"
          f"错的全是 N 差 {20*wrong/right:.1f} 倍，错的一半是 U 差 {11*wrong/right:.1f} 倍")

print("二、最强 60 张里 N 达到 2 张就停：真实 N 占比不同时会停的概率")
for p in (.01, .0476, .05, .10):
    print(f"  真实占比 {p:.1%}: 停 {tail(2, 60, p):.1%}，不停 {1-tail(2, 60, p):.1%}")

print("三、用 150 个假事实筛观察器：出现 5 次误说“是”就淘汰")
for p in (.01, .03, .05, .08):
    print(f"  真实误报率 {p:.0%}: 淘汰 {tail(5, 150, p):.1%}，留下 {1-tail(5, 150, p):.1%}")

print("四、召回目标换算：89 个 M，现在命中 31，被零误报边界挡住 34–39 个")
for goal in (.5, .65):
    need = int(-(-89 * goal // 1)) - 31
    print(f"  召回 {goal:.0%} 还差 {need} 个，占被挡住的 {need/39:.0%}–{need/34:.0%}")
print(f"  若被挡住的抓回 59.4%：召回 {(31+.594*34)/89:.1%}–{(31+.594*39)/89:.1%}")

print("五、四个事实各读两遍，单次九成准，过线要求 20 倍证据，其中一个事实其实为假")
def outcomes(truth):
    """每个事实的证据倍数：两次都说是 81，一次 1，两次都说否 1/81。"""
    per = [[(81., .81), (1., .18), (1 / 81, .01)] if t else [(81., .01), (1., .18), (1 / 81, .81)] for t in truth]
    for combo in product(*per):
        yield [c[0] for c in combo], float(np.prod([c[1] for c in combo]))
rules = {"跨事实相乘": lambda e: np.prod(e), "跨事实取平均": np.mean, "取最弱的一个": min}
for name, rule in rules.items():
    wrong = sum(p for e, p in outcomes([True, True, True, False]) if rule(e) >= 20)
    right = sum(p for e, p in outcomes([True] * 4) if rule(e) >= 20)
    print(f"  {name}: 有一个事实为假时误判 {wrong:.1%}；四个都真时证成 {right:.1%}")

print("六、接着上例，之后每次都追问当前最弱的事实，直到证成，或某个事实的反证达到 20 倍（最多 60 次）")
def chase(truth, runs=200_000, seed=1):
    rng = np.random.default_rng(seed)
    truth = np.array(truth)
    score = np.zeros((runs, 4), int)                       # 单位是 log9 倍；20 倍要求净 2 次
    for _ in range(2):
        score += np.where(rng.random((runs, 4)) < np.where(truth, .9, .1), 1, -1)
    reads = np.full(runs, 8)
    alive = (score.min(1) < 2) & (score.min(1) > -2)
    while alive.any() and reads.max() < 60:
        rows = np.where(alive)[0]
        cols = score[rows].argmin(1)
        score[rows, cols] += np.where(rng.random(len(rows)) < np.where(truth[cols], .9, .1), 1, -1)
        reads[rows] += 1
        alive = (score.min(1) < 2) & (score.min(1) > -2)
    return (score.min(1) >= 2).mean(), reads.mean()
for name, truth in (("四个都真", [True] * 4), ("有一个为假", [True, True, True, False])):
    proven, reads = chase(truth)
    print(f"  {name}: 证成 {proven:.1%}，平均读 {reads:.1f} 次")
