"""两批票的有责率差一倍：是票不同，还是尺子不同？不用人、不调模型的拆法。

把两批票按同一套读数归组，把有责率之差拆成两块：
  票不同    各组占比变了，组内有责率没变
  尺子不同  同样的读数，两批的有责率不一样（也可能是读数没看到的差别，要拿对照票问人）
这里造两个极端世界，看拆法认不认得出来。票数同真实两批：1182 与 384。
"""
import sys
import numpy as np
from loop import pad
from world import World, SCALE, EVID, M


def split_gap(o1, y1, o2, y2, g):
    k1, k2 = np.where(o1 < 0, g, o1), np.where(o2 < 0, g, o2)
    n1, n2 = np.bincount(k1, minlength=g + 1), np.bincount(k2, minlength=g + 1)
    m1 = np.bincount(k1, weights=y1.astype(float), minlength=g + 1)
    m2 = np.bincount(k2, weights=y2.astype(float), minlength=g + 1)
    small = (n1 < 3) | (n2 < 3)                 # 某一批太少的组并成一组
    def pool(x):
        return np.concatenate([x[~small], [x[small].sum()]])
    n1, n2, m1, m2 = map(pool, (n1, n2, m1, m2))
    w1, w2 = n1 / n1.sum(), n2 / n2.sum()
    r1, r2 = m1 / np.maximum(n1, 1), m2 / np.maximum(n2, 1)
    r1, r2 = np.where(n1 == 0, r2, r1), np.where(n2 == 0, r1, r2)
    mix = ((w2 - w1) * (r1 + r2) / 2).sum()
    rate = ((w1 + w2) / 2 * (r2 - r1)).sum()
    return mix, rate


def batch(W, n, rng, weight=None, lab=None):
    keep = W.w, W.lab, W.p, W.rng
    W.p, W.rng = dict(W.p, n_dev=n), rng
    if weight is not None:
        W.w = weight
    if lab is not None:
        W.lab = lab
    W._draw()
    out = W.obs.copy(), W.y0.copy()
    W.w, W.lab, W.p, W.rng = keep
    return out


def main(seeds=300):
    print(pad('造的世界', 16) + pad('两批有责率', 16) + pad('拆出：票不同', 16) + pad('拆出：尺子不同', 18) + '认对的比例')
    for name in ('只有票不同', '只有尺子不同', '各占一半'):
        rows = []
        for s in range(seeds):
            W = World(s, hidden=0.0)
            rng = np.random.default_rng(90_000 + s)
            soft = (W.kind == SCALE) | (W.kind == EVID)
            w1 = np.where(W.kind == M, W.w * 0.55, np.where(soft, W.w * 0.55, W.w))
            strict = np.where(soft, W.lab * 0.25, W.lab)
            if name == '只有票不同':
                a = batch(W, 1182, rng, w1 / w1.sum())
            elif name == '只有尺子不同':
                a = batch(W, 1182, rng, None, strict)
            else:
                half = np.where(soft, W.w * 0.75, np.where(W.kind == M, W.w * 0.75, W.w))
                a = batch(W, 1182, rng, half / half.sum(), np.where(soft, W.lab * 0.62, W.lab))
            b = batch(W, 384, rng)
            mix, rate = split_gap(*a, *b, W.kind.size)
            rows.append((a[1].mean(), b[1].mean(), mix, rate))
        X = np.array(rows)
        right = {'只有票不同': X[:, 2] > X[:, 3], '只有尺子不同': X[:, 3] > X[:, 2]}.get(name)
        m = X.mean(0) * 100
        print(pad(name, 16) + pad(f'{m[0]:.0f}% → {m[1]:.0f}%', 16) + pad(f'{m[2]:.1f}', 16)
              + pad(f'{m[3]:.1f}', 18) + (f'{right.mean() * 100:.0f}%' if right is not None else '—'))
    print('单位：百分点，两块之和等于有责率之差。')


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 300)
