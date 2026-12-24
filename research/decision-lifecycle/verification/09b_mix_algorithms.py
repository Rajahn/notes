"""第 9 章：把几种自动定配比的算法，在一个能跑得动的小问题上各实现一遍。

小问题：三个来源的个案，用同一个逻辑回归模型来学。
  旧数据   3000 件，多，但判法和现在略有出入
  新数据    200 件，和上线后一致，但少
  专挑的难例 100 件，和上线后一致，集中在容易判错的地方
目标：上线后 80% 是新数据那样的个案，20% 是难例那样的个案，要让这个组合上的平均损失最小。

实现的算法：
  按件数比例 / 每个来源一样多 / RegMix（多训小模型再拟合） / DoReMi（按超额损失加权） / 逐格试（作为对照上限）
  温度 / 限重复次数（只按件数算、不用试训的两种办法）
"""
import numpy as np
from common import pad

D = 15
POOL = np.array([3000, 200, 100])
TARGET = np.array([0.0, 0.8, 0.2])
BUDGET = 1000          # 正式训练抽多少件（来源不够时会重复抽）
SMALL = 250            # 小规模试训抽多少件


def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


class World:
    def __init__(self, rng):
        self.rng = rng
        self.theta = rng.normal(0, 1.0, D)
        shift = rng.normal(0, 1.0, D)
        self.old = self.theta + 0.9 * shift * (rng.random(D) < 0.4)
        self.pool = [self.draw(i, n) for i, n in enumerate(POOL)]
        self.test = [self.draw(i, 4000) for i in range(3)]

    def draw(self, src, n):
        x = self.rng.normal(0, 1.0, (n, D))
        if src == 2:                      # 难例：真实把握接近一半的地方
            x -= np.outer(x @ self.theta, self.theta) / (self.theta @ self.theta) * 0.7
        w = self.old if src == 0 else self.theta
        y = (self.rng.random(n) < sigmoid(x @ w)).astype(float)
        return x, y

    def batch(self, p, n):
        c = self.rng.multinomial(n, p)
        xs, ys, gs = [], [], []
        for i, k in enumerate(c):
            idx = self.rng.integers(0, POOL[i], k)
            xs.append(self.pool[i][0][idx])
            ys.append(self.pool[i][1][idx])
            gs.append(np.full(k, i))
        return np.concatenate(xs), np.concatenate(ys), np.concatenate(gs)


def fit(x, y, reg=1.0, steps=12):
    w = np.zeros(D)
    for _ in range(steps):                # 牛顿法
        p = sigmoid(x @ w)
        g = x.T @ (p - y) + reg * w
        h = (x * (p * (1 - p))[:, None]).T @ x + reg * np.eye(D)
        w -= np.linalg.solve(h, g)
    return w


def loss(w, data):
    x, y = data
    p = np.clip(sigmoid(x @ w), 1e-9, 1 - 1e-9)
    return float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean())


def score(world, w, on=None):
    data = on or world.test
    return sum(t * loss(w, d) for t, d in zip(TARGET, data) if t)


def regmix(world, dev, trials=60):
    """RegMix：随机配比 → 小规模试训 → 拟合“配比到损失” → 在大量候选里挑预测最好的。"""
    ps = world.rng.dirichlet(np.ones(3), trials)
    ys = []
    for p in ps:
        x, y, _ = world.batch(p, SMALL)
        ys.append(score(world, fit(x, y), dev))

    def feat(p):
        a, b = p[:, 0], p[:, 1]
        return np.stack([np.ones(len(p)), a, b, a * a, b * b, a * b], 1)

    coef = np.linalg.lstsq(feat(ps), np.array(ys), rcond=None)[0]
    cand = world.rng.dirichlet(np.ones(3), 5000)
    return cand[np.argmin(feat(cand) @ coef)]


def doremi(world, rounds=200, eta=0.5, smooth=1e-3):
    """DoReMi：先训一个参考模型；再边训边把“比参考差得多”的来源权重调高；取整个过程的平均权重。"""
    x, y, _ = world.batch(np.ones(3) / 3, SMALL)
    ref = fit(x, y, reg=5.0)
    q, w, history = np.ones(3) / 3, np.zeros(D), []
    for _ in range(rounds):
        x, y, g = world.batch(np.ones(3) / 3, 90)
        excess = np.array([loss(w, (x[g == i], y[g == i])) - loss(ref, (x[g == i], y[g == i]))
                           if (g == i).any() else 0.0 for i in range(3)])
        q = q * np.exp(eta * np.clip(excess, 0, None))
        q = (1 - smooth) * q / q.sum() + smooth / 3
        grad = sum(q[i] * x[g == i].T @ (sigmoid(x[g == i] @ w) - y[g == i]) / max(1, (g == i).sum())
                   for i in range(3))
        w -= 0.5 * grad
        history.append(q)
    return np.mean(history, axis=0)


def temperature(t):
    """温度：把件数开 t 次方再归一。t=1 是按件数，t 越大越接近一样多。"""
    p = POOL ** (1 / t)
    return p / p.sum()


def capped(repeats):
    """限重复次数：尽量每个来源一样多，但每件最多重复用 repeats 次，用不完的名额让给别的来源。"""
    room, left, quota = POOL * float(repeats), float(BUDGET), np.zeros(3)
    todo = list(np.argsort(room))
    while todo:                           # 从最小的来源开始分
        i = todo.pop(0)
        quota[i] = min(room[i], left / (len(todo) + 1))
        left -= quota[i]
    return quota / quota.sum()


def grid(world, dev):
    """逐格试：每 10% 一格都按正式规模训一遍，在检验数据上挑最好的。成本最高。"""
    best = None
    for a in range(0, 11):
        for b in range(0, 11 - a):
            p = np.array([a, b, 10 - a - b]) / 10
            x, y, _ = world.batch(p, BUDGET)
            s = score(world, fit(x, y), dev)
            if best is None or s < best[0]:
                best = (s, p)
    return best[1]


rows, mixes = {}, {}
WORLDS = 60
for seed in range(WORLDS):
    world = World(np.random.default_rng(1000 + seed))
    dev = [world.draw(i, 150) for i in range(3)]        # 检验数据：每个来源 150 件，与上线后一致
    plans = {
        "只用旧数据": np.array([1.0, 0, 0]),
        "只用新数据": np.array([0, 1.0, 0]),
        "按件数比例（91/6/3）": POOL / POOL.sum(),
        "每个来源一样多（33/33/33）": np.ones(3) / 3,
        "DoReMi": doremi(world),
        "RegMix（试训 60 个小模型）": regmix(world, dev),
        "逐格试（正式规模训 66 遍）": grid(world, dev),
        "温度 2": temperature(2),
        "限每件最多用 1 次": capped(1),
        "限每件最多用 2 次": capped(2),
    }
    for name, p in plans.items():
        got = np.mean([score(world, fit(*world.batch(p, BUDGET)[:2])) for _ in range(5)])
        rows.setdefault(name, []).append(got)
        mixes.setdefault(name, []).append(p)

ideal = np.array(rows["每个来源一样多（33/33/33）"])
print(f"{WORLDS} 个随机生成的小问题，正式训练各抽 {BUDGET} 件。损失越小越好")
print(pad("定配比的办法", 32) + pad("平均配比 旧/新/难例", 24) + pad("目标组合上的损失", 20) + "比“一样多”好的次数")
for name, vals in rows.items():
    m = np.mean(mixes[name], axis=0)
    win = int((np.array(vals) < ideal - 1e-12).sum())
    note = "—" if name.startswith("每个来源") else f"{win}/{WORLDS}"
    print(pad(name, 32) + pad("/".join(f"{100*v:.0f}" for v in m), 24) + pad(f"{np.mean(vals):.4f}", 20) + note)
