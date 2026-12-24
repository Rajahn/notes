"""同一批票、同样多的人力，几种用法各能把真实准召推到哪里。

人力按“人看过的票数”算。打法：
  rules    只改规则，标签照旧，不用人
  random   随机抽票请人重判，改这些票的标签
  queue    只复核程序与标签不一致的票，逐张重判
  verdict  按组问，每组看 4 张，只问“判什么”，答案推广到整组
  pair     按组问，每组看 4 张对照票，先问“这几张该判一样吗”，再问判什么
  check    pair，再加一道：裁成有责的，拿 2 张同组新票请人盲判；有一张对不上就再判 2 张，
           4 张里不到 3 张一致就算没定，留作未定
  ai       不用人，AI 给每组定口径
  mix_open 人先定最大的几组，其余由 AI 定
  mix      同上，但 AI 只能往“不是有责”定，想定成有责的留作未定
  guard    AI 先给每组提案；提“不是有责”的直接采用，提“有责”的才请人看对照票
每一步之后都重新选规则，约束是标签上的精确率不低于 90%。
"""
import sys
import numpy as np
from world import World, M, SCALE, HIDDEN, EVID


class Run:
    def __init__(self, seed, **kw):
        self.W = W = World(seed, **kw)
        self.p, self.rng = W.p, np.random.default_rng(10_000 + seed)
        g = W.kind.size
        self.y = W.y0.copy()
        self.use = np.ones(self.y.size, bool)
        self.split = np.zeros(g, bool)
        self.done = np.zeros(g, bool)
        self.old = np.zeros(self.y.size, bool)
        self.seen = 0
        self.fit()

    def fit(self):
        self.take = self.W.learn(self.y, self.use, self.split)

    def calls(self):
        k = self.W.keys(self.split)
        return np.where(k >= 0, self.take[np.maximum(k, 0)], False)

    def single(self, i):
        """人单看一张票的答案。口径没定的票，同一个人的答案也会来回变。"""
        W, p, r = self.W, self.p, self.rng.random()
        k = W.kind[W.cell[i]]
        if k == SCALE:
            t = W.ruled[W.cell[i]]
            return t if r < p['c_single'] else not t
        if k == HIDDEN:
            return W.z[i] if r < 0.95 else not W.z[i]
        if k == EVID:
            return r < 0.5
        return (k == M) if r < 0.97 else (k != M)

    def one_by_one(self, picks):
        for i in picks:
            self.y[i] = self.single(i)
        self.old[picks] = True
        self.seen += len(picks)

    def answer(self, g, who):
        """对整组的答案：'split'（不该判一样）/ True（有责）/ False / None（没定下来）。"""
        W, p, r = self.W, self.p, self.rng.random()
        k = W.kind[g]
        ids = np.flatnonzero((W.obs == g) & self.use)
        major = bool(self.y[ids].mean() >= 0.5)
        human = who != 'ai'
        see = {'verdict': 0.0, 'human': p['see_diff'], 'ai': p['see_ai']}[who]
        right = p['c_pair'] if human else p['q_ai']
        if k == HIDDEN:
            return 'split' if r < see else major
        t = bool(W.ruled[g])
        if k != SCALE:
            right = 0.97 if human else 0.92
        return t if r < right else not t

    def confirm(self, g, a):
        """只查裁成有责的：两张同组新票，人盲判；不全一致再加两张，至少 3 张一致才算定下来。"""
        W, p = self.W, self.p
        if isinstance(a, str) or not a:
            return a
        same = 0
        for need, n in ((2, 2), (3, 2)):
            t = W.rng.random(n) < W.rho[g] if W.kind[g] == HIDDEN else np.full(n, W.ruled[g])
            ok = self.rng.random(n) < p['c_after']
            same += int((np.where(ok, t, ~t) == a).sum())
            self.seen += n
            if same >= need:
                return a
        return None

    def apply(self, g, a):
        self.done[g] = True
        idx = self.W.obs == g
        if isinstance(a, str):
            self.split[g] = True
        elif a is None:
            self.use[idx] = False          # 未定：不拿来学，看板上单列
        else:
            self.y[idx] = a

    def rank(self, how='size'):
        W = self.W
        ids, nn, mm = W.groups(self.y, self.use, self.split, self.done)
        if ids.size == 0:
            return ids
        if how == 'gain':
            c = self.calls()
            v = W.expected_gain(ids, nn, mm, (c & self.y & self.use).sum(), (self.y & self.use).sum())
        elif how == 'size':
            v = nn[ids]
        else:
            v = self.rng.random(ids.size)
        return ids[np.argsort(-v, kind='stable')]

    def by_group(self, budget, who='human', cost=4, how='size', check=False):
        while self.seen + cost + 2 * check <= budget:
            ids = self.rank(how)
            if ids.size == 0:
                break
            a = self.answer(ids[0], who)
            self.seen += cost
            self.apply(ids[0], self.confirm(ids[0], a) if check else a)
            self.fit()

    def ai_rest(self, may_say_m):
        for g in self.rank():
            a = self.answer(g, 'ai')
            self.apply(g, None if (a is True and not may_say_m) else a)
        self.fit()

    def guard(self, budget):
        for g in self.rank():
            a = self.answer(g, 'ai')
            if a is True:
                if self.seen + 4 > budget:
                    a = None
                else:
                    self.seen += 4
                    a = self.answer(g, 'human')
            self.apply(g, a)
        self.fit()


def play(seed, plan, budget, evidence=False, how='size', by_label=False, **kw):
    r = Run(seed, **kw)
    if plan == 'random':
        r.one_by_one(r.rng.permutation(r.y.size)[:budget])
    elif plan == 'queue':
        while r.seen < budget:
            q = np.flatnonzero((r.calls() != r.y) & r.use & ~r.old)
            if q.size == 0:
                break
            r.one_by_one(r.rng.permutation(q)[:min(20, budget - r.seen)])
            r.fit()
    elif plan == 'verdict':
        r.by_group(budget, 'verdict', how=how)
    elif plan in ('pair', 'mix', 'mix_open'):
        r.by_group(budget, how=how)
    elif plan == 'check':
        r.by_group(budget, how=how, check=True)
    elif plan == 'guard':
        r.guard(budget)
    if plan in ('mix', 'mix_open', 'ai'):
        r.ai_rest(plan != 'mix')
    r.fit()
    P, R = r.W.score(r.take, r.split, evidence, by_label)
    dp, dr, _ = r.W.dash(r.y, r.use, r.split)
    return P, R, dp, dr, r.done.sum(), r.split.sum(), (~r.use).mean()


def sweep(plan, b, seeds, evidence=False, how='size', **kw):
    return np.array([play(s, plan, b, evidence, how, **kw) for s in range(seeds)])


def cell(X):
    P, R = X[:, 0], X[:, 1]
    hit = ((P >= .90) & (R >= .70)).mean()
    return f'{P.mean()*100:.0f}/{R.mean()*100:.0f} {hit*100:.0f}%'


NAMES = dict(rules='只改规则', random='随机抽票重判', queue='只复核不一致的票', verdict='按组只问判什么',
             pair='按组问对照票', check='对照票，再复核有责', ai='AI 自己定口径', mix_open='人定大组，AI 定其余',
             mix='人定大组，AI 只定无责', guard='AI 提案，人只核有责')


def pad(t, n):
    """按显示宽度补空格，中文算两格。"""
    return t + ' ' * max(1, n - sum(2 if ord(c) > 255 else 1 for c in t))


def main(part, seeds):
    if part in ('1', 'all'):
        B = [0, 12, 24, 40, 80, 160]
        print('一、同样的人力，真实准召到哪里')
        print('每格：精确率/召回率，后面是真实达到 90/70 的模拟占比。列 = 人看过的票数')
        print(pad('打法', 24) + ''.join(f'{b:>12}' for b in B))
        for plan in ('rules', 'random', 'queue', 'verdict', 'pair', 'check', 'mix_open', 'ai'):
            bs = B if plan not in ('rules', 'ai') else [0]
            print(pad(NAMES[plan], 24) + ''.join(f'{cell(sweep(plan, b, seeds)):>12}' for b in bs))
        print(pad('按组问对照票，加追问', 24) + ''.join(f'{cell(sweep("pair", b, seeds, True)):>12}' for b in B))
        print('\n试过、没有更好的两种安排')
        for plan in ('mix', 'guard'):
            print(pad(NAMES[plan], 24) + ''.join(f'{cell(sweep(plan, b, seeds)):>12}' for b in B))
        print('\n先问哪一组（按组问对照票）')
        for how, name in (('size', '票数最多的先问'), ('gain', '预计召回涨最多的先问'), ('any', '随便问')):
            print(pad(name, 24) + ''.join(f'{cell(sweep("pair", b, seeds, how=how)):>12}' for b in B))
        print('\n同一个程序，三把尺子量出来的准召')
        print(pad('', 24) + pad('看板：按改过的标签自评', 26) + pad('按裁定后的口径（真实）', 26) + '按没改过的旧标签')
        for plan, b in (('rules', 0), ('ai', 0), ('pair', 40)):
            m = sweep(plan, b, seeds)[:, :4].mean(0) * 100
            o = sweep(plan, b, seeds, by_label=True)[:, :2].mean(0) * 100
            print(pad(NAMES[plan], 24) + pad(f'{m[2]:.0f}/{m[3]:.0f}', 26) + pad(f'{m[0]:.0f}/{m[1]:.0f}', 26)
                  + f'{o[0]:.0f}/{o[1]:.0f}')
        f = np.array([World(s).perfect_by_label() for s in range(seeds)]).mean(0) * 100
        print(pad('完全正确的程序', 24) + pad('—', 26) + pad('100/100', 26) + f'{f[0]:.0f}/{f[1]:.0f}')
    if part in ('2', 'all'):
        print('二、逐个改假设，看结论在哪里变')
        cols = [('只改规则', 'rules', 0), ('只复核不一致 160 张', 'queue', 160), ('按组只问判什么 40 张', 'verdict', 40),
                ('对照票 40 张', 'pair', 40), ('对照票+复核 40 张', 'check', 40), ('AI 自己定', 'ai', 0),
                ('人定 24 张+AI 定其余', 'mix_open', 24)]
        print(pad('', 34) + ''.join(pad(c[0], 23) for c in cols))
        rows = [('默认', {})]
        rows += [(f'冲突组占全部票的 {v:.0%}', dict(w_c=v)) for v in (.05, .15, .35)]
        rows += [(f'冲突组里差别没读出来的占 {v:.0%}', dict(hidden=v)) for v in (0, .6, .9)]
        rows += [(f'冲突组的读数准确率 {v:.0%}', dict(a_conflict=v)) for v in (.55, .9)]
        rows += [(f'人的裁定稳定性 {v:.0%}', dict(c_pair=v)) for v in (.75, .6)]
        rows += [(f'AI 与人的裁定一致 {v:.0%}', dict(q_ai=v)) for v in (.6, .9, .97)]
        rows += [(f'最终裁成有责的组占 {v:.0%}', dict(ruled_m=v)) for v in (.2, .7)]
        for name, kw in rows:
            print(pad(name, 34) + ''.join(pad(cell(sweep(pl, b, seeds, **kw)), 23) for _, pl, b in cols))
    if part in ('3', 'all'):
        print('三、只复核不一致的票，为什么召回上不去（人单看一张也从不出错，不一致的票全看完）')
        acc = []
        for s in range(seeds):
            r = Run(s, c_single=1.0)
            W = r.W
            while True:
                q = np.flatnonzero((r.calls() != r.y) & ~r.old)
                if q.size == 0:
                    break
                r.one_by_one(q)
                r.fit()
            for g in np.flatnonzero((W.kind == SCALE) & W.ruled):
                t = W.obs == g
                non = t & ~W.y0
                if t.sum() >= 4 and non.any():
                    acc.append((W.y0[t].mean(), r.y[t].mean(), r.old[non].mean(), r.take[g]))
        m = np.array(acc, float).mean(0) * 100
        print(f'本该裁成有责的组：组内标成有责的票，复核前 {m[0]:.0f}%，复核后 {m[1]:.0f}%')
        print(f'组内标成“不是”的票，只有 {m[2]:.0f}% 被复核到；最后程序敢判有责的组只有 {m[3]:.0f}%')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'all', int(sys.argv[2]) if len(sys.argv) > 2 else 200)
