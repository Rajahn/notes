"""收不收一次改动。

一  真正变好的版本，会不会被旧标签的门槛退回去
二  一次改动多判了 28 张有责，按几条线来收，收下的机会各多大
三  连续提 8 次改动，几种收法各走到哪里。1000 张新票里有 270 张该判有责，
    旧版判了 120 张、对 113 张（精确率 94%，召回 42%）。每次改动多抓到剩下漏判的
    7% 到 22%；好改动多判的里面约 87% 是对的，坏改动只有 45%（历次放宽实测 36% 到 50%）。
四  换假设
五  换目标：线定在目标精确率以下几个点
变化的票由 AI 先盲判，人只看 AI 说不对的，外加 AI 说对的里面随机 10 张，抽查出的错按比例放大。
"""
import sys
import numpy as np
from loop import Run, pad

RULES = [('全收', None), ('多判的里面对的 ≥ 75%', .75), ('多判的里面对的 ≥ 80%', .80),
         ('多判的里面对的 ≥ 90%', .90), ('余额法', 'balance')]


def old_labels(seeds):
    better = back = 0
    for s in range(seeds):
        r = Run(s)
        a = r.W.score(r.take, r.split)
        r.by_group(40)
        now = r.take, r.split
        b = r.W.score(*now)
        if b[0] >= .90 and b[1] >= a[1] + .05:
            better += 1
            back += r.W.score(*now, by_label=True)[0] < .90
    return better, back


def audit(rng, right, same, human, spot=10):
    """核对一批多判的票，返回估计判错几张、人看了几张。same：判错的票里 AI 也跟着说对的比例。"""
    def person(t):
        return np.where(rng.random(t.size) < human, t, ~t)
    n = right.size
    yes = np.where(right, rng.random(n) < .95, rng.random(n) < same)
    flagged = person(right[~yes])
    rest = np.flatnonzero(yes)
    pick = person(right[rng.permutation(rest)[:spot]])
    return (~flagged).sum() + ((~pick).mean() * rest.size if pick.size else 0), flagged.size + pick.size


def chance(q, runs, n=28, same=.3, human=.95):
    rng = np.random.default_rng(5)
    share = np.array([1 - audit(rng, rng.random(n) < q, same, human)[0] / n for _ in range(runs)])
    return [(share >= t).mean() for t in (.75, .80, .90)]


def walk(rng, rule, bad=.35, same=.3, human=.95, steps=8, k=9, switch=0.0):
    """switch > 0：每 3 次改动做一次里程碑，抽查 60 张有责票，精确率低于它就把线提到 90%。"""
    tp, fp, total, seen, checked = 113, 7, 270, 0, 60
    p = rng.binomial(checked, .94) / checked           # 余额法要用旧版精确率，只有一个抽查估计
    balance = 120 * (p - k * (1 - p))
    line = rule
    for s in range(steps):
        q = .45 if rng.random() < bad else rng.beta(26, 4)
        good = max(1, round((total - tp) * rng.uniform(.07, .22)))
        right = np.concatenate([np.ones(good, bool), np.zeros(round(good * (1 - q) / q), bool)])
        n = right.size
        wrong, looked = audit(rng, right, same, human)
        seen += looked
        gain = (n - wrong) - k * wrong
        ok = True if rule is None else balance + gain >= 0 if rule == 'balance' else (n - wrong) / n >= line
        if ok:
            tp, fp, balance = tp + good, fp + n - good, balance + gain
        if switch and s % 3 == 2:
            line = .90 if rng.binomial(checked, tp / (tp + fp)) / checked < switch else rule
    return tp / (tp + fp), tp / total, seen / steps


def line_of(rng, rule, runs, goal=(.90, .70), **kw):
    X = np.array([walk(rng, rule, **kw) for _ in range(runs)])
    P, R = X[:, 0], X[:, 1]
    return (f'{P.mean() * 100:.0f}/{R.mean() * 100:.0f}', f'{(P < goal[0]).mean() * 100:.0f}%',
            f'{((P >= goal[0]) & (R >= goal[1])).mean() * 100:.0f}%', f'{X[:, 2].mean():.0f} 张')


def main(seeds, runs):
    n, back = old_labels(seeds)
    print(f'一、按组裁定 40 张之后，{seeds} 次模拟里有 {n} 次真的变好（真实精确率不低于 90%，召回涨 5 个点以上）')
    print(f'    其中 {back / n * 100:.0f}% 在旧标签上精确率不到 90%，会被旧标签的门槛退回\n')
    print('二、一次改动多判 28 张，被收下的机会')
    print(pad('多判的里面真对的', 20) + pad('线 75%', 10) + pad('线 80%', 10) + '线 90%')
    for q in (.36, .45, .50, .60, .75, .87, .95):
        a = chance(q, runs)
        print(pad(f'{q:.0%}', 20) + pad(f'{a[0]:.0%}', 10) + pad(f'{a[1]:.0%}', 10) + f'{a[2]:.0%}')
    rng = np.random.default_rng(7)
    print('\n三、连续 8 次改动，其中 35% 是坏的')
    print(pad('收下的条件', 40) + pad('最后准召', 12) + pad('精确率跌破 90%', 18) + pad('达到 90/70', 14) + '每次人看')
    for name, rule, kw in [(a, b, {}) for a, b in RULES] + [('75%，里程碑不到 91% 就提到 90%', .75, dict(switch=.91))]:
        a = line_of(rng, rule, runs, **kw)
        print(pad(name, 40) + pad(a[0], 12) + pad(a[1], 18) + pad(a[2], 14) + a[3])
    print('\n四、换假设。每格：最后准召，精确率跌破 90% 的比例，达到 90/70 的比例')
    print(pad('', 30) + ''.join(pad(name, 26) for name, _ in RULES[1:4]))
    for name, kw in (('坏改动占 20%', dict(bad=.20)), ('坏改动占 50%', dict(bad=.50)),
                     ('AI 从不跟着程序错', dict(same=.05)), ('AI 有六成跟着程序错', dict(same=.60)),
                     ('人单张只有 85% 准', dict(human=.85))):
        print(pad(name, 30) + ''.join(pad(' '.join(line_of(rng, rule, runs, **kw)[:3]), 26) for _, rule in RULES[1:4]))
    print('\n五、换目标，线跟着目标精确率走。每格：最后准召，精确率跌破目标的比例，达标的比例')
    print(pad('', 14) + ''.join(pad(f'目标减 {d} 个点', 22) for d in (0, 5, 10, 15, 20)))
    for goal in ((.90, .70), (.90, .60), (.85, .75), (.80, .80), (.95, .60)):
        row = [' '.join(line_of(rng, goal[0] - d / 100, runs, goal)[:3]) for d in (0, 5, 10, 15, 20)]
        print(pad(f'{goal[0] * 100:.0f}/{goal[1] * 100:.0f}', 14) + ''.join(pad(c, 22) for c in row))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 300, int(sys.argv[2]) if len(sys.argv) > 2 else 4000)
