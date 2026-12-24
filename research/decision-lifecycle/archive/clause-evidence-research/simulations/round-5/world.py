"""合成世界：一批票、几种毛病、一个只能照读数下结论的程序。

每张票属于一种“情形”。情形分四类：
  settled_m  口径清楚、该判有责
  settled_n  口径清楚、不该判有责
  conflict   读数相同、标签有的有责有的不是。病因有两种：
             scale   口径没定，标注人各按各的尺度；裁定之后整组只有一个答案
             hidden  两种票混在一起，差别没有被读出来；加一项读数才能分开
  evidence   标成有责，但照片里缺关键事实；其中一部分追问一次就能补上
“真值”指负责人看完对照票、想清楚之后会给出的答案，不是现有标签。
评估用解析期望，没有抽样误差；抽样误差只来自开发集。
"""
import numpy as np

BASE = dict(
    n_dev=700,            # 开发集票数，量级同首日 692 张
    w_m=0.16, w_c=0.25, w_e=0.06,   # 其余是 settled_n
    k_m=8, k_n=30, k_c=25, k_e=4,
    zipf_c=1.10,          # 冲突组大小的集中度：前 10 组约占四分之三
    hidden=0.30,          # 冲突组里“差别没读出来”的比例（按组）
    ruled_m=0.45,         # 口径类冲突组最终裁成有责的比例
    slip=0.03,            # 口径清楚的票标错的比例
    a_settled=0.88, a_conflict=0.80,  # 读数把票读进正确情形的概率
    lost=0.75,            # 读错时，读不出（留在存疑）的比例；其余读进别的情形
    r_new=0.85,           # 新加的那项读数读对的概率
    closable=0.39,        # 缺证据的票里，追问一项就能补上的比例（18/46）
    reply=0.60,           # 追问之后真的补来证据的比例
    c_single=0.75,        # 人单看一张口径没定的票，答案与日后裁定一致的概率
    c_pair=0.92,          # 人看完对照票再裁定，与日后想清楚的答案一致的概率
    c_after=0.90,         # 裁定写下来以后，人盲判同组新票，与日后想清楚的答案一致的概率
    see_diff=0.85,        # 差别没读出来的组，人看对照票能指出差别的概率
    q_ai=0.75,            # AI 代为裁定，与人的裁定一致的概率
    see_ai=0.60,          # AI 指出差别的概率
    target=0.90,
)

M, N, SCALE, HIDDEN, EVID = 0, 1, 2, 3, 4


def zipf(k, s):
    w = 1.0 / np.arange(1, k + 1) ** s
    return w / w.sum()


class World:
    def __init__(self, seed, **kw):
        p = dict(BASE, **kw)
        self.p = p
        rng = self.rng = np.random.default_rng(seed)
        w_n = 1 - p['w_m'] - p['w_c'] - p['w_e']
        weight = np.concatenate([
            p['w_m'] * zipf(p['k_m'], 0.8), w_n * zipf(p['k_n'], 0.8),
            p['w_c'] * zipf(p['k_c'], p['zipf_c']), p['w_e'] * zipf(p['k_e'], 0.5)])
        kind = np.concatenate([np.full(p['k_m'], M), np.full(p['k_n'], N),
                               np.full(p['k_c'], SCALE), np.full(p['k_e'], EVID)])
        c = np.flatnonzero(kind == SCALE)
        kind[c[rng.random(c.size) < p['hidden']]] = HIDDEN
        self.kind, self.w = kind, weight
        g = kind.size
        self.ruled = np.zeros(g, bool)           # 口径类组最终裁成有责吗
        s = kind == SCALE
        self.ruled[s] = rng.random(s.sum()) < p['ruled_m']
        self.ruled[kind == M] = True
        # 现有标签标成有责的概率：标注人的做法带有最终口径的线索，但不一致
        lab = np.where(kind == M, 1 - p['slip'], p['slip'])
        lab[s] = np.where(self.ruled[s], rng.beta(4, 2.6, s.sum()), rng.beta(2, 4, s.sum()))
        lab[kind == EVID] = 0.90
        self.lab = lab
        self.rho = np.where(kind == HIDDEN, rng.uniform(0.25, 0.60, g), 0.0)
        self.a = np.where((kind == SCALE) | (kind == HIDDEN), p['a_conflict'], p['a_settled'])
        self._draw()

    def _draw(self):
        p, rng = self.p, self.rng
        n, g = p['n_dev'], self.kind.size
        self.cell = rng.choice(g, n, p=self.w / self.w.sum())
        self.z = rng.random(n) < self.rho[self.cell]
        hid = self.kind[self.cell] == HIDDEN
        y = rng.random(n) < self.lab[self.cell]
        flip = rng.random(n) < p['slip']
        y[hid] = self.z[hid] ^ flip[hid]
        self.y0 = y
        own = rng.random(n) < self.a[self.cell]
        lost = rng.random(n) < p['lost']
        other = rng.choice(g, n, p=self.w / self.w.sum())
        self.obs = np.where(own, self.cell, np.where(lost, -1, other))   # -1 = 读不出
        self.zhat = np.where(rng.random(n) < p['r_new'], self.z, ~self.z)
        close = rng.random(n) < p['closable']
        ev = self.kind[self.cell] == EVID
        self.truth = np.where(hid, self.z, self.ruled[self.cell])
        self.truth[ev] = close[ev]

    # ---- 程序：从读数和标签里挑出判有责的情形，约束是精确率 ----
    def keys(self, split):
        """观察到的情形编号；split[g] 为真的组按新读数再分成两半。"""
        g = self.kind.size
        o = self.obs.copy()
        k = np.where(o < 0, -1, o)
        s = (o >= 0) & split[np.maximum(o, 0)]
        return np.where(s & self.zhat, k + g, k)

    def learn(self, y, use, split, idx=None):
        """use: 哪些票的标签可以拿来学（未定的不用）。返回 2g 个情形的判有责掩码。"""
        g = self.kind.size
        k = self.keys(split)
        ok = use & (k >= 0)
        if idx is not None:
            ok = ok & idx
        nn = np.bincount(k[ok], minlength=2 * g).astype(float)
        mm = np.bincount(k[ok], weights=y[ok].astype(float), minlength=2 * g)
        ph = (mm + 0.3) / (nn + 1.0)
        order = np.argsort(-ph, kind='stable')
        good = (nn[order] >= 3) & (ph[order] >= 0.5)
        order = order[good]
        cum = np.cumsum(ph[order] * nn[order]) / np.maximum(np.cumsum(nn[order]), 1)
        take = np.zeros(2 * g, bool)
        ok_n = np.flatnonzero(cum >= self.p['target'])
        if ok_n.size:
            take[order[:ok_n[-1] + 1]] = True
        ev = np.flatnonzero(self.kind == EVID)     # 缺关键事实，按合同不能判有责
        take[ev] = False
        return take

    def dash(self, y, use, split, folds=5):
        """看板：在开发集上按当前标签做折外准召。"""
        n = y.size
        f = np.arange(n) % folds
        call = np.zeros(n, bool)
        k = self.keys(split)
        for j in range(folds):
            t = self.learn(y, use, split, f != j)
            h = (f == j) & (k >= 0)
            call[h] = t[k[h]]
        c, d = call & use, y & use
        tp = (c & d).sum()
        return tp / max(c.sum(), 1), tp / max(d.sum(), 1), call

    # ---- 解析评估：新票上的真实准召 ----
    def score(self, take, split, evidence=False, by_label=False):
        """by_label=True 时改按现有标签量，不按裁定后的口径量。"""
        p, g = self.p, self.kind.size
        w = self.w / self.w.sum()
        # 每个真实情形（含隐藏的两半）被判有责的概率
        on0, on1 = take[:g], take[g:]
        any_ = np.where(split, 0.0, on0.astype(float))
        # 分裂的组：误入该组的票按新读数落在哪一半，各半看待
        any_ = np.where(split, (on0 * 0.5 + on1 * 0.5), any_)
        tot = (w * any_).sum()
        stray = (1 - self.a) * (1 - p['lost']) * tot
        tp = fp = pos = 0.0
        for z in (0, 1):
            share = np.where(self.kind == HIDDEN, self.rho if z else 1 - self.rho, 1.0 if z == 0 else 0.0)
            r = p['r_new']
            hit = np.where(split, (r * on1 + (1 - r) * on0) if z else (r * on0 + (1 - r) * on1), on0)
            call = self.a * hit + stray
            t = np.where(self.kind == HIDDEN, float(z), self.ruled.astype(float))
            t = np.where(self.kind == EVID, p['closable'], t)
            if by_label:
                t = np.where(self.kind == HIDDEN, z * (1 - 2 * p['slip']) + p['slip'], self.lab)
            tp += (w * share * call * t).sum()
            fp += (w * share * call * (1 - t)).sum()
            pos += (w * share * t).sum()
        if evidence:
            ev = self.kind == EVID
            tp += (w[ev] * p['closable'] * p['reply'] * p['a_settled']).sum()
        return tp / max(tp + fp, 1e-9), tp / pos

    def perfect_by_label(self):
        """一个完全照裁定后口径判、从不读错的程序，拿现有标签去考，准召各是多少。"""
        p, w = self.p, self.w / self.w.sum()
        hid = self.kind == HIDDEN
        tp = calls = marked = 0.0
        for z in (0, 1):
            share = np.where(hid, self.rho if z else 1 - self.rho, 1.0 if z == 0 else 0.0)
            t = np.where(hid, float(z), self.ruled.astype(float))
            t = np.where(self.kind == EVID, p['closable'], t)
            y = np.where(hid, z * (1 - 2 * p['slip']) + p['slip'], self.lab)
            calls += (w * share * t).sum()
            tp += (w * share * t * y).sum()
            marked += (w * share * y).sum()
        return tp / calls, tp / marked

    # ---- 归组与排序 ----
    def groups(self, y, use, split, skip):
        """混着两种标签的情形：至少 4 张票，少数那一方占一成以上。"""
        g = self.kind.size
        ok = use & (self.obs >= 0)
        nn = np.bincount(self.obs[ok], minlength=g)
        mm = np.bincount(self.obs[ok], weights=y[ok].astype(float), minlength=g)
        r = mm / np.maximum(nn, 1)
        c = (nn >= 4) & (r > 0.10) & (r < 0.90) & ~split & ~skip & (self.kind != EVID)
        return np.flatnonzero(c), nn, mm

    def expected_gain(self, ids, nn, mm, caught, marked):
        """裁一组，召回预计涨多少：裁成有责则多抓整组，裁成不是则分母变小。"""
        a = self.p['a_conflict']
        n, m = nn[ids].astype(float), mm[ids]
        pr = m / n
        up = (caught + a * n) / (marked + n - m)
        down = caught / np.maximum(marked - m, 1)
        return pr * up + (1 - pr) * down - caught / max(marked, 1)
