"""第 6 章：少量人工答案加大量 AI 答案，怎样估得又准又省；从人的答案里总结规则，能去掉哪种错。"""
import numpy as np
from common import pad, pct

rng = np.random.default_rng(20261224)
N, n = 5000, 200


def one(sens, spec, share=0.16):
    y = rng.random(N) < share
    g = np.where(y, rng.random(N) < sens, rng.random(N) < 1 - spec).astype(float)
    y = y.astype(float)
    pick = rng.choice(N, n, replace=False)
    yy, gg = y[pick], g[pick]
    out = {}
    out["只用 AI 答案"] = (g.mean(), g.std() / np.sqrt(N))
    out["只用 200 条人工"] = (yy.mean(), yy.std(ddof=1) / np.sqrt(n))
    d = yy - gg
    out["人工校正 AI（PPI）"] = (g.mean() + d.mean(), np.sqrt(g.var() / N + d.var(ddof=1) / n))
    cov = np.cov(yy, gg)
    lam = cov[0, 1] / (cov[1, 1] * (1 + n / N)) if cov[1, 1] > 0 else 0.0
    d = yy - lam * gg
    out["人工校正 AI，自动定权重（PPI++）"] = (lam * g.mean() + d.mean(),
                                     np.sqrt(lam**2 * g.var() / N + d.var(ddof=1) / n))
    return y.mean(), out


for name, sens, spec in (("较弱的 AI：该支持的认出 85%，不该支持的认对 88%", 0.85, 0.88),
                         ("较强的 AI：该支持的认出 92%，不该支持的认对 98%", 0.92, 0.98)):
    print(name)
    print("  " + pad("做法", 34) + pad("平均估计", 12) + pad("95% 区间半宽", 20) + "区间盖住实际值的比例")
    keep = {}
    for _ in range(4000):
        real, out = one(sens, spec)
        for k, (m, se) in out.items():
            keep.setdefault(k, []).append((m, 1.96 * se, abs(m - real) <= 1.96 * se))
    base = None
    for k, rows in keep.items():
        a = np.array(rows, dtype=float).mean(axis=0)
        if k == "只用 200 条人工":
            base = a[1]
        extra = "" if base is None or k == "只用 200 条人工" else f"   相当于 {n*(base/a[1])**2:.0f} 条人工"
        print("  " + pad(k, 34) + pad(pct(a[0]), 12) + pad(f"±{100*a[1]:.1f} 个百分点", 20) + pct(a[2]) + extra)
    print()

print("有意多抽 AI 说“支持”的个案时，要按抽中的概率还原")
sens, spec = 0.85, 0.88
naive, fixed, reals = [], [], []
for _ in range(4000):
    y = rng.random(N) < 0.16
    g = np.where(y, rng.random(N) < sens, rng.random(N) < 1 - spec)
    p = np.where(g, 100 / g.sum(), 100 / (~g).sum())
    r = rng.random(N) < p
    naive.append(y[r].mean())
    fixed.append(np.mean(g + r / p * (y.astype(float) - g)))
    reals.append(y.mean())
print(f"  实际占比 {pct(np.mean(reals))}；抽中样本的简单平均 {pct(np.mean(naive))}；按抽中概率还原 {pct(np.mean(fixed))}")
print()

print("从人的答案里总结规则：能去掉随手的错，去不掉一致的错")
print("设 12 种事实组合，规则本意各有一个正确结论。人随手判错 15%；其中 2 种组合，人一致按另一种做法判（80% 与本意相反）")
K = 12
freq = np.array([14, 13, 12, 11, 10, 9, 8, 7, 6, 4, 3, 3], dtype=float)
freq /= freq.sum()
intent = np.array([1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1])
wrong = np.full(K, 0.15)
wrong[[3, 7]] = 0.80
human = float((freq * (1 - wrong)).sum())
print(f"  人自己的答案与本意一致的比例：{pct(human)}")
for total in (60, 120, 300, 1000):
    acc, clear = [], []
    for _ in range(4000):
        cell = rng.choice(K, total, p=freq)
        ans = np.where(rng.random(total) < wrong[cell], 1 - intent[cell], intent[cell])
        yes = np.bincount(cell, weights=ans, minlength=K)
        cnt = np.bincount(cell, minlength=K)
        rule = np.where(yes * 2 > cnt, 1, 0)
        acc.append((freq * (rule == intent)).sum())
        good = np.ones(K, bool)
        good[[3, 7]] = False
        clear.append((freq * (rule == intent))[good].sum() / freq[good].sum())
    print(f"  用 {total:>4} 条人的答案总结规则：全部情形里与本意一致 {pct(np.mean(acc))}；"
          f"只看人没有一致偏差的情形 {pct(np.mean(clear))}")
print(f"  上限：{pct(1 - freq[[3, 7]].sum())}。剩下的 {pct(freq[[3, 7]].sum())} 是人一致偏离本意的情形，加多少答案也学不回来")
