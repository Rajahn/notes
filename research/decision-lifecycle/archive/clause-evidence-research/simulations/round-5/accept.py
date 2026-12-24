"""验收和放权各要多少张人工票。

1  新旧两版在 1000 张新票上各跑一遍：结论变了几张，其中几张要给人看
2  AI 先写下预测、人再盲判：连中几次，才能说 AI 的命中率至少是多少
3  同一个人隔几天重判一遍：几张里有几张一致，才能说这把尺子稳
"""
import sys
from math import comb
import numpy as np
from loop import Run, pad


def fresh(W, n, rng):
    """同一个世界里再抽 n 张新票，借用 World 的读数过程。"""
    names = ('cell', 'z', 'y0', 'obs', 'zhat', 'truth', 'rng', 'p')
    keep = {k: getattr(W, k) for k in names}
    W.rng, W.p = rng, dict(W.p, n_dev=n)
    W._draw()
    out = W.obs, W.zhat, W.truth
    for k, v in keep.items():
        setattr(W, k, v)
    return out


def call(W, obs, zhat, take, split):
    g = W.kind.size
    s = (obs >= 0) & split[np.maximum(obs, 0)]
    k = np.where(s & zhat, obs + g, obs)
    return np.where(obs >= 0, take[np.maximum(k, 0)], False)


def one(seed, groups, n=1000, ai=0.95, spot=10):
    r = Run(seed)
    W, rng = r.W, np.random.default_rng(50_000 + seed)
    old = r.take.copy(), r.split.copy()
    r.by_group(4 * groups)
    o, z, t = fresh(W, n, rng)
    a, b = call(W, o, z, *old), call(W, o, z, r.take, r.split)
    d = np.flatnonzero(a != b)
    say = np.where(rng.random(d.size) < ai, t[d], ~t[d])     # AI 按写好的条款盲判
    differ = (say != b[d]).sum()
    add = b[d] & ~a[d]
    R = [W.score(*x)[1] for x in (old, (r.take, r.split))]
    return d.size, differ + min(spot, d.size - differ), add.sum(), (add & t[d]).sum(), R[1] - R[0]


def at_least(n, k, p):
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def main(seeds):
    print('一、新旧两版各跑 1000 张新票（只花机器）。AI 先按写好的条款盲判变化的票，')
    print('    人只看两种：AI 与新版不同的，外加 AI 与新版相同的里面随机 10 张')
    print(pad('这一版比上一版多裁', 22) + pad('结论变了', 12) + pad('给人看', 10) + pad('新增有责里对的', 18) + '真实召回涨')
    for g in (1, 3, 6, 10):
        X = np.array([one(s, g) for s in range(seeds)], float)
        m, tot = X.mean(0), X.sum(0)
        print(pad(f'{g} 组', 22) + pad(f'{m[0]:.0f} 张', 12) + pad(f'{m[1]:.0f} 张', 10)
              + pad(f'{tot[3] / tot[2] * 100:.0f}%', 18) + f'{m[4] * 100:.0f} 个点')
    print('\n二、AI 先写下预测，人再盲判。全部猜中时，九成五把握下 AI 的命中率至少是')
    print('    ' + '   '.join(f'{k} 次→{0.05 ** (1 / k) * 100:.0f}%' for k in (5, 10, 12, 20, 29)))
    print('\n三、同一个人隔几天把口径类的票重判一遍。c = 单次答案与他想清楚后的答案一致的概率')
    print(pad('', 26) + pad('稳 c=92%', 14) + pad('一般 c=75%', 14) + 'c=60%')
    for n, k in ((10, 8), (20, 15), (30, 23)):
        row = [at_least(n, k, c * c + (1 - c) ** 2) * 100 for c in (.92, .75, .60)]
        print(pad(f'{n} 张里至少 {k} 张一致', 26) + pad(f'{row[0]:.0f}%', 14) + pad(f'{row[1]:.0f}%', 14) + f'{row[2]:.0f}%')


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 300)
