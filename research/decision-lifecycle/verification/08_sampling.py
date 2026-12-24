"""第 8 章：有意多抽某些个案以后，怎样还原真实比例；名额怎么分最划算。"""
import numpy as np
from common import interval, pad, pct

rng = np.random.default_rng(20261224)

print("一、10000 件申请，程序判过一遍。名额 300 件，按程序的结论分三层抽查")
layers = [("判支持", 400, 340), ("存疑", 600, 130), ("判不支持", 9000, 30)]
total_pos = sum(k for _, _, k in layers)
print("  层          总件数   其中应支持   应支持的比例")
for name, size, k in layers:
    print(f"  {pad(name, 10)} {size:>7}   {k:>8}     {pct(k/size, 2):>7}")
print(f"  实际精度 {pct(340/400)}，实际召回 {pct(340/total_pos)}")
print()


def run(alloc, weighted=True, repeats=20000):
    est = []
    hits = [rng.hypergeometric(k, size - k, n, repeats) for (_, size, k), n in zip(layers, alloc)]
    if weighted:
        totals = [h / n * size for h, n, (_, size, _) in zip(hits, alloc, layers)]
    else:
        totals = hits
    denom = sum(totals)
    est = totals[0] / np.where(denom == 0, 1, denom)
    return est.mean(), est.std()


sizes = np.array([size for _, size, _ in layers], float)
rates = np.array([k / size for _, size, k in layers])
sd = np.sqrt(rates * (1 - rates))
neyman = np.round(300 * sizes * sd / (sizes * sd).sum()).astype(int)
prop = np.round(300 * sizes / sizes.sum()).astype(int)
recall = 340 / total_pos
grad = np.array([(1 - recall), -recall, -recall]) / total_pos
aim = sizes * sd * np.abs(grad)
best = np.round(300 * aim / aim.sum()).astype(int)
print("二、三种分配名额的办法，估出来的召回（重复 20000 次）")
print("  " + pad("分配办法", 30) + pad("三层各抽", 18) + pad("平均估计", 12) + "一次估计的标准差")
for name, alloc in (("按人数比例", prop), ("平均分", np.array([100, 100, 100])),
                    ("按“人数×波动”（Neyman）", neyman), ("专为召回优化", best)):
    m, s = run(alloc)
    print("  " + pad(name, 30) + pad("/".join(map(str, alloc)), 18) + pad(pct(m), 12) + f"{100*s:.1f} 个百分点")
m, s = run(np.array([100, 100, 100]), weighted=False)
print("  " + pad("平均分，但忘了还原", 30) + pad("100/100/100", 18) + pad(pct(m), 12) + f"{100*s:.1f} 个百分点  ← 稳定地估错")
print()

print("三、权重不均匀时，300 件还相当于多少件（Kish 有效样本量）")
for name, alloc in (("按人数比例", prop), ("平均分", np.array([100, 100, 100])), ("Neyman", neyman)):
    w = np.repeat(sizes / alloc, alloc)
    print(f"  {pad(name, 12)} 每件代表 {' / '.join(f'{x:.0f}' for x in sizes/alloc)} 件 → 有效 {w.sum()**2/(w**2).sum():.0f} 件")
print()

print("四、专挑可疑的个案，能找到更多错，但不能直接拿来估错误率")
print("  1000 件里有 80 件判错；其中 100 件被标为“两个系统意见不同”，这 100 件里有 60 件判错")
rand_find = 100 * 80 / 1000
print(f"  随机看 100 件，平均找到 {rand_find:.0f} 件错，算出错误率约 8%（正确）")
print("  只看意见不同的 100 件，找到 60 件错，直接算错误率是 60%（错误）")
est = []
for _ in range(20000):
    a = rng.hypergeometric(60, 40, 50)
    b = rng.hypergeometric(20, 880, 50)
    est.append((a / 50 * 100 + b / 50 * 900) / 1000)
print(f"  两层各看 50 件再还原：平均找到 {50*0.6 + 50*20/900:.0f} 件错，错误率估计 {pct(np.mean(est))}，标准差 {100*np.std(est):.1f} 个百分点")
print()

print("五、检验数据里要有多少件“应支持”的，召回才量得清（实际召回 70% 时的 95% 区间）")
for n in (30, 50, 89, 127, 200, 400, 1000):
    lo, hi = interval(round(0.7 * n), n)
    print(f"  {n:>5} 件：{pct(lo, 0)} 到 {pct(hi, 0)}")
print()

print("六、先用程序和强 AI 富集，再验收召回：同样的把握，能少看多少件")
print("  总体 5000 件，应支持 16%；程序召回 80%、精度 90%；强 AI 平时认出 85%、认对 95%")
N, POS = 5000, 800
tp = int(POS * 0.80)
fp = round(tp / 0.90 - tp)
simple = np.sqrt(0.8 * 0.2 / 130)
print(f"  直接随机抽约 810 件（含 130 件应支持）：召回一次估计上下浮动 {100*simple:.1f} 个百分点")
for title, catch_missed in (("两者的错互不相关", 0.85), ("常常一起漏：程序漏掉的，AI 只认出 45%", 0.45)):
    cell = {}
    for prog, (k_pos, k_neg, c) in {"程序支持": (tp, fp, 0.85), "程序不支持": (POS - tp, N - POS - fp, catch_missed)}.items():
        a_pos, a_neg = round(k_pos * c), round(k_neg * 0.05)
        cell[prog + "/AI 支持"] = (a_pos + a_neg, a_pos)
        cell[prog + "/AI 不支持"] = (k_pos - a_pos + k_neg - a_neg, k_pos - a_pos)
    names = list(cell)
    size = np.array([cell[k][0] for k in names], float)
    poss = np.array([cell[k][1] for k in names], float)
    print(f"  {title}")
    print("    " + "；".join(f"{k} {cell[k][0]} 件（应支持 {cell[k][1]}）" for k in names))
    is_prog = np.array([k.startswith("程序支持") for k in names])
    rate = poss / size
    aim4 = size * np.sqrt(rate * (1 - rate)) * np.where(is_prog, 1 - 0.80, 0.80)
    for n in (150, 200, 300, 400, 600):
        alloc = np.minimum(np.maximum(np.round(n * aim4 / aim4.sum()), 10), size)
        est = np.stack([rng.hypergeometric(int(p), int(s - p), int(a), 20000) / a * s
                        for p, s, a in zip(poss, size, alloc)])
        r = est[is_prog].sum(0) / est.sum(0)
        print(f"    分四格抽 {int(alloc.sum()):>3} 件（{'/'.join(str(int(a)) for a in alloc)}）："
              f"平均 {pct(r.mean())}，上下浮动 {100*r.std():.1f} 个百分点")
