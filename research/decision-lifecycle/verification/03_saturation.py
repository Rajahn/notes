"""第 3 章：还要看多少个案，才不容易再遇到规则没管到的新情形。

Good–Turing 估计：看过 n 件以后，下一件属于“从没见过的情形”的概率，
约等于 只见过一次的情形数 / n。
这里假设一共有 120 种情形，第 i 种出现的概率和 1/i 成正比，用随机抽样核对这个估计准不准。
"""
import numpy as np

rng = np.random.default_rng(20261224)
K = 120
prob = 1 / np.arange(1, K + 1)
prob /= prob.sum()

print("一次具体的抽样")
print("看过的件数  见过的情形  只见过一次的  估计下一件是新情形的概率  实际概率")
order = rng.choice(K, size=1600, p=prob)
for n in (50, 100, 200, 400, 800, 1600):
    count = np.bincount(order[:n], minlength=K)
    seen, once = int((count > 0).sum()), int((count == 1).sum())
    print(f"{n:>8}  {seen:>8}  {once:>10}  {100*once/n:>18.1f}%  {100*prob[count == 0].sum():>12.1f}%")

print()
print("重复 2000 次的平均")
print("看过的件数  平均见过的情形  估计值平均  实际值平均")
for n in (50, 100, 200, 400, 800, 1600):
    est, real, seen = [], [], []
    for _ in range(2000):
        count = rng.multinomial(n, prob)
        est.append((count == 1).sum() / n)
        real.append(prob[count == 0].sum())
        seen.append((count > 0).sum())
    print(f"{n:>8}  {np.mean(seen):>12.1f}  {100*np.mean(est):>8.1f}%  {100*np.mean(real):>8.1f}%")
