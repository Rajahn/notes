"""第 9 章：几个来源的数据怎样按比例合用。"""
import numpy as np
from common import pad, pct

rng = np.random.default_rng(20261224)

print("一、旧数据再多，最多顶得上多少件新数据")
print("  要估的是新数据里的一个比例。旧数据里同一个比例差了 b（偏差）。")
print("  最优权重 α = (σ²/旧件数 + b²) / (σ²/新件数 + σ²/旧件数 + b²)；")
print("  合用以后相当于的新数据件数 = 新件数 + 1/(1/旧件数 + b²/σ²)，后一项最多到 σ²/b²（旧数据最多顶这么多）")
rate = 0.30
var = rate * (1 - rate)
print(f"  设这个比例约 {pct(rate, 0)}（σ² = {var:.2f}），新数据 50 件")
print("  偏差 b     旧数据件数   新数据的权重 α   合用后相当于   旧数据最多顶")
for b in (0.0, 0.02, 0.05, 0.10, 0.20):
    for old in (300, 1500, 100000):
        alpha = (var / old + b * b) / (var / 50 + var / old + b * b)
        eff = 50 + 1 / (1 / old + b * b / var)
        cap = "没有上限" if b == 0 else f"{var/b/b:.0f} 件"
        print(f"  {100*b:>4.0f} 点   {old:>9}   {alpha:>12.2f}   {eff:>10.0f} 件   {cap}")
print()

print("二、Ben-David 等人的界给出的两个转折点")
print("  D = √d / A（d 是规则的复杂度，A 是新旧两批的差距）；新数据达到 D² 件，旧数据就一点都不该用")
for d, a in ((1601, 0.715), (20, 0.30), (20, 0.10), (20, 0.05)):
    print(f"  d = {d:>4}，A = {a:.3f} → D² = {d/a/a:,.0f} 件")


def alpha_star(mt, ms, d, a):
    D2 = d / a / a
    if mt >= D2:
        return 1.0
    inside = D2 * (ms + mt) - ms * mt
    v = mt / (mt + ms) * (1 + ms / np.sqrt(inside))
    return min(1.0, v)


print("  例：d = 20，A = 0.10（D² = 2000）")
for mt, ms in ((50, 300), (50, 1500), (200, 1500), (700, 1500), (2000, 1500)):
    print(f"    新 {mt:>4} 件、旧 {ms} 件 → 新数据的权重 α* = {alpha_star(mt, ms, 20, 0.10):.2f}"
          f"（按件数算本来是 {mt/(mt+ms):.2f}）")
print()

print("三、同一套规则，几种用数据的办法（合成数据，重复 400 次）")
print("  40 种情形。旧数据 1500 件，新数据若干件；每种情形按多数人的结论定规则")
K = 40


def world(share_changed):
    new_p = rng.beta(0.6, 1.1, K)
    old_p = new_p.copy()
    changed = rng.random(K) < share_changed
    old_p[changed] = np.clip(1 - new_p[changed], 0.02, 0.98)
    new_f = rng.dirichlet(np.full(K, 0.8))
    old_f = 0.5 * new_f + 0.5 * rng.dirichlet(np.full(K, 0.8))
    return new_p, old_p, new_f, old_f, changed


def quality(prob, new_p, new_f):
    """最好的规则能判对的比例，减去这套规则在新个案上判对的比例（单位：百分点）。"""
    yes = prob > 0.5
    got = (new_f * np.where(yes, new_p, 1 - new_p)).sum()
    top = (new_f * np.maximum(new_p, 1 - new_p)).sum()
    return 100 * (top - got)


def fit(new_yes, new_n, old_yes, old_n, w):
    """w 是一件旧数据的分量：1 表示和新数据一样算，0 表示不用；可以每种情形不同。"""
    return (new_yes + w * old_yes + 0.5) / (new_n + w * old_n + 1.0)


methods = ["只用新数据", "只用旧数据", "全部合起来，一件算一件", "旧数据统一打折，折扣在检验数据上挑",
           "逐个情形用统计检验决定合不合用", "有修订记录：改过规则的情形不用旧数据"]
for title, share in (("甲：做法没变，只是个案的构成变了", 0.0), ("乙：四分之一的情形，新旧做法相反", 0.25)):
    print(f"  {title}")
    print("    " + pad("与最好的规则相差几个百分点", 42) + "".join(pad(f"新 {m} 件", 12) for m in (50, 100, 200, 400)))
    table = {m: [] for m in methods}
    for mt in (50, 100, 200, 400):
        rows = {m: [] for m in methods}
        for _ in range(400):
            new_p, old_p, new_f, old_f, changed = world(share)
            train, dev = mt * 7 // 10, mt - mt * 7 // 10

            def draw(n, p, f):
                c = rng.multinomial(n, f)
                return rng.binomial(c, p), c

            ny, nn = draw(train, new_p, new_f)
            dy, dn = draw(dev, new_p, new_f)
            oy, on = draw(1500, old_p, old_f)
            ay, an = ny + dy, nn + dn
            best_w, best_s = 0.0, -1.0
            for w in (0.0, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0):
                pr = fit(ny, nn, oy, on, w) > 0.5
                s = np.where(pr, dy, dn - dy).sum() / max(1, dn.sum())
                if s > best_s + 1e-12:
                    best_w, best_s = w, s
            old_rate = (oy + 0.5) / (on + 1.0)
            z = np.abs(ay - an * old_rate) / np.sqrt(np.maximum(an * old_rate * (1 - old_rate), 1e-9))
            same = (an == 0) | (z < 1.6)
            plans = [fit(ay, an, 0 * oy, 0 * on, 0), fit(0 * ay, 0 * an, oy, on, 1), fit(ay, an, oy, on, 1),
                     fit(ay, an, oy, on, best_w), fit(ay, an, oy, on, np.where(same, 0.2, 0.0)),
                     fit(ay, an, oy, on, np.where(changed, 0.0, 1.0))]
            for m, plan in zip(methods, plans):
                rows[m].append(quality(plan, new_p, new_f))
        for m in methods:
            table[m].append(np.mean(rows[m]))
    for m in methods:
        print("    " + pad(m, 42) + "".join(pad(f"{v:.1f}", 12) for v in table[m]))
print()

print("四、挑配比本身也会挑出运气：20 种配比实际一样好，在检验数据上挑最好的一种")
for n in (30, 89, 200, 1000):
    hits = rng.binomial(n, 0.60, size=(20000, 20)) / n
    print(f"  检验数据里 {n:>4} 件应支持：挑出来的那种看上去召回 {pct(hits.max(axis=1).mean())}，实际 60.0%")
print()

print("五、训练时改了正负比例，模型说的把握要换算回来")
print("  换算：实际把握 = p·a / (p·a + (1-p)·b)，a = 实际占比/训练占比，b = (1-实际占比)/(1-训练占比)")
for p in (0.5, 0.8, 0.9, 0.95, 0.99):
    out = []
    for real in (0.16, 0.05):
        a, b = real / 0.5, (1 - real) / 0.5
        out.append(p * a / (p * a + (1 - p) * b))
    print(f"  训练时正负各半，模型说 {pct(p, 0)} → 实际占比 16% 时应为 {pct(out[0])}，实际占比 5% 时应为 {pct(out[1])}")
print()

print("六、再加数据还有没有用：用三个点估学习曲线")
e1, e2, e3 = 30.0, 26.0, 23.2
ratio = (e1 - e2) / (e2 - e3)
c = np.log2(ratio)
bn = (e1 - e2) / (1 - 2 ** -c)
floor = e1 - bn
print(f"  100 件时错 {e1}%，200 件时错 {e2}%，400 件时错 {e3}% → 错误率 ≈ {floor:.1f}% + {bn:.1f}% × (件数/100)^(-{c:.2f})")
for n in (800, 1600, 6400, 25600):
    print(f"  {n:>6} 件时预计错 {floor + bn * (n/100) ** -c:.1f}%")
print(f"  件数再多也降不到 {floor:.1f}% 以下：要再往下，得换看得更清楚的事实，或补上没写的规则")
print()

print("七、把正负比例调成各半，等于把判“支持”的门槛悄悄降低")
print("  300 种情形，每种情形里应支持的比例各不相同，合计应支持约 16%；每种情形按训练数据里的多数定结论")
world_rng = np.random.default_rng(77)
p_sit = world_rng.beta(0.28, 1.45, 300)
f_sit = world_rng.dirichlet(np.full(300, 2.0))
base = (f_sit * p_sit).sum()
print(f"  实际占比 {pct(base)}")
print("  " + pad("训练数据里应支持的占比", 26) + pad("相当于门槛", 14) + pad("精度", 10) + "召回")


def at(threshold):
    pick = p_sit > threshold
    tp = (f_sit * p_sit)[pick].sum()
    return tp / f_sit[pick].sum(), tp / base


for share in (base, 0.30, 0.50, 0.70):
    k = (share / (1 - share)) / (base / (1 - base))      # 应支持的每件相当于重复 k 遍
    cut = 1 / (1 + k)
    pr, rc = at(cut)
    label = f"{pct(share, 0)}" + ("（真实占比）" if share == base else "")
    print("  " + pad(label, 26) + pad(pct(cut), 14) + pad(pct(pr), 10) + pct(rc))


def best_at_precision(p, f, need=0.90):
    order = np.argsort(-p)
    tp, every = np.cumsum((f * p)[order]), np.cumsum(f[order])
    ok = np.where(tp / every >= need)[0].max()
    return p[order][ok], tp[ok] / every[ok], tp[ok] / (f * p).sum()


cut, pr, rc = best_at_precision(p_sit, f_sit)
print(f"  直接按“精度不低于 90%”定门槛：门槛 {pct(cut)}，精度 {pct(pr)}，召回 {pct(rc)}")
k = (1 - cut) / cut
print(f"  （要让多数规则自动得到这个门槛，训练数据里应支持的占比反而要降到 {pct(k*base/(k*base+1-base))}）")
vague = np.where((p_sit > 0.05) & (p_sit < 0.95))[0]
fixed = world_rng.choice(vague, len(vague) // 2, replace=False)
keep = np.setdiff1d(np.arange(300), fixed)
p2 = np.concatenate([p_sit[keep], np.full(len(fixed), 0.97), np.full(len(fixed), 0.03)])
f2 = np.concatenate([f_sit[keep], f_sit[fixed] * p_sit[fixed], f_sit[fixed] * (1 - p_sit[fixed])])
cut, pr, rc = best_at_precision(p2, f2)
print(f"  如果补上事实或裁定，让一半的含糊情形分得清（各自变成 97% 或 3%）：同样要求精度 90%，召回升到 {pct(rc)}")
print()

print("八、一种情形要有几件，按多数定的结论才可靠")
from common import binom_sf
print("  " + pad("这种情形里多数一方的真实占比", 32) + "".join(pad(f"{n} 件", 10) for n in (5, 11, 21, 51, 101)))
for share in (0.60, 0.70, 0.80, 0.90):
    print("  " + pad(pct(share, 0), 32) + "".join(pad(pct(binom_sf(n // 2 + 1, n, share)), 10) for n in (5, 11, 21, 51, 101)))
print()

print("九、AI 的答案不校正、直接混进来，最多顶几件人工答案")
for true, bias in ((0.16, 0.075), (0.16, 0.03), (0.16, 0.01)):
    v = true * (1 - true)
    print(f"  应支持约 {pct(true, 0)}，AI 平均偏 {100*bias:g} 个百分点：再多的 AI 答案最多顶 {v/bias**2:.0f} 件人工")
