"""第 16 章：大模型训练里的四个现象，在几百件个案的规模上还成不成立。

一、对着 AI 给的答案一直改规则，真实成绩先升后降；用另一批同样的 AI 答案能不能看出来
二、每次改动只请人看几件“结论变了”的个案，要多少人工
三、几个 AI 按同一份规则各判一遍，能找出多少没写清的情形
四、答对加 1 分、答错扣 k 分、存疑 0 分，各自等于要求多大把握

数据全部是虚构的：12 项“是/否”事实；规则的本意是 4 条，每条是“同时满足两三项就支持”。
AI 答案的错分两种：随手的错（每件各自碰运气）；一致的错（误以为“事实 9 和事实 10 都成立就该支持”）。
请人看的那几件，除了写明“有一成随手判错”的那一行，都假定没有判错。
"""
import itertools
import numpy as np
from common import binom_sf, pad, pct

F = 12                                    # 事实的项数
TRUE_RULES = [((0, 1), (1, 1)), ((2, 1), (3, 1), (4, 0)), ((5, 1), (6, 1)), ((7, 1), (1, 0), (8, 1))]
MISREAD = ((9, 1), (10, 1))               # AI 误以为满足这两项就该支持
PROB = np.array([.35, .50, .40, .40, .50, .35, .35, .40, .40, .41, .41, .50])
CAND = [tuple(zip(fs, vs)) for k in (2, 3) for fs in itertools.combinations(range(F), k)
        for vs in itertools.product((1, 0), repeat=k)]          # 所有两项或三项的条件组合
IDX = np.array([[2*f + v for f, v in r] + [2*F]*(3 - len(r)) for r in CAND])   # 每个组合用到哪几个条件


def cover(X, rule):
    c = np.ones(len(X), dtype=bool)
    for f, v in rule:
        c &= X[:, f] == v
    return c


def cover_all(X):
    """一次算出每个候选组合命中哪几件；结果和逐个调用 cover 相同，只是更快。"""
    L = np.column_stack([X[:, f] == v for f in range(F) for v in (0, 1)] + [np.ones(len(X), dtype=bool)]).T
    return L[IDX[:, 0]] & L[IDX[:, 1]] & L[IDX[:, 2]]


def truth(X):
    y = np.zeros(len(X), dtype=bool)
    for r in TRUE_RULES:
        y |= cover(X, r)
    return y


def ai_answers(rng, X, rand, share):
    """rand：随手判错的概率；share：遇到 MISREAD 时，按误解回答的比例。"""
    a = truth(X) ^ (rng.random(len(X)) < rand)
    return a | (cover(X, MISREAD) & (rng.random(len(X)) < share))


SETTINGS = (("错都是随手的", .10, 0.0), ("错都是一致的", 0.0, 1.0), ("各占一半", .05, 0.5))
N_TRAIN, N_TEST, STEPS, REPEAT = 400, 8000, 20, 100


def draw(rng, n):
    return (rng.random((n, F)) < PROB).astype(np.int8)


def climb(seed, rand, share):
    """对着 400 件 AI 答案，每次加一条“净增一致最多”的规则。返回每一步的各种成绩。"""
    rng = np.random.default_rng(seed)
    sets = {"改": draw(rng, N_TRAIN), "另": draw(rng, N_TRAIN), "真": draw(rng, N_TEST)}
    for n in TRUSTED:
        sets[n] = draw(rng, n)
    ref = {k: ai_answers(rng, X, rand, share) if k in ("改", "另") else truth(X) for k, X in sets.items()}
    said = {k: np.zeros(len(X), dtype=bool) for k, X in sets.items()}
    M = cover_all(sets["改"]).astype(np.float32)
    w = np.where(ref["改"], 1, -1).astype(np.float32)
    out = {k: [] for k in sets}
    for _ in range(STEPS + 1):
        for k in sets:
            out[k].append((said[k] == ref[k]).mean())
        r = CAND[int(np.argmax(M @ (w * ~said["改"])))]
        for k, X in sets.items():
            said[k] |= cover(X, r)
    return {k: np.array(v) for k, v in out.items()}, (ref["改"] == truth(sets["改"])).mean()


def gated(seed, rand, share, fixed=0, slip=0.0, look=8, need=6, floor=4, limit=25):
    """逐次检查每处改动；没有通过的，把涉及的 AI 答案作废。
    fixed=0：从结论变了的个案里抽 look 件请人看，至少 need 件对才收。
    fixed=n：事先随机请人判 n 件，在这 n 件上变对的比变错的多才收。
    slip：请人看的那几件里，人随手判错的概率。"""
    rng = np.random.default_rng(seed)
    X, T = draw(rng, N_TRAIN), draw(rng, N_TEST)
    yX, yT, aX = truth(X), truth(T), ai_answers(rng, X, rand, share)
    cX, cT = np.zeros(len(X), dtype=bool), np.zeros(len(T), dtype=bool)
    V = draw(rng, max(fixed, 1)); yV, cV = truth(V), np.zeros(len(V), dtype=bool)
    M = cover_all(X)
    Mf, w = M.astype(np.float32), np.where(aX, 1, -1).astype(np.float32)
    asked = kept = refused = 0
    for _ in range(limit):
        g = Mf @ (w * ~cX)
        j = int(np.argmax(g))
        if g[j] < floor:                  # 净增不到 4 件，不值得再改
            break
        changed = np.flatnonzero(M[j] & ~cX)
        if fixed:
            v = cover(V, CAND[j])
            hit = v & ~cV
            asked, ok = fixed, yV[hit].sum() > (~yV[hit]).sum()
        else:
            s = rng.choice(changed, min(look, len(changed)), replace=False)
            good = yX[s] ^ (rng.random(len(s)) < slip) if slip else yX[s]
            asked, ok = asked + len(s), good.sum() * look >= need * len(s)
        if ok:
            cX, cT, kept = cX | M[j], cT | cover(T, CAND[j]), kept + 1
            if fixed:
                cV |= v
        else:
            w[changed] = 0
            refused += 1
    return (cT == yT).mean(), asked, kept, refused


TRUSTED = (50, 100, 200)
print("一、对着 AI 答案一直加规则：每种错重复", REPEAT, "次，取平均")
print(f"   每次用 {N_TRAIN} 件个案的 AI 答案来改规则，另有 {N_TRAIN} 件的 AI 答案只用来看；真实正确率用 {N_TEST} 件算")
show = (0, 1, 2, 3, 4, 5, 6, 8, 12, 20)
runs = {}
for name, rand, share in SETTINGS:
    got = [climb(s, rand, share) for s in range(REPEAT)]
    c = runs[name] = {k: np.stack([g[0][k] for g in got]) for k in got[0][0]}
    print(f"   {name}（AI 答案本身的正确率 {pct(np.mean([g[1] for g in got]))}）")
    print("     " + pad("加了几条规则", 30) + "".join(pad(k, 7, True) for k in show))
    for lab, k in (("与改规则用的 AI 答案一致", "改"), ("与另一批 AI 答案一致", "另"), ("真实正确率", "真")):
        print("     " + pad(lab, 30) + "".join(pad(f"{100*c[k][:, i].mean():.1f}", 7, True) for i in show))
print()

print("二、在哪里停，要多少人工（表中是真实正确率，%）")


def stop_by(c, k):
    return f"{100*c['真'][np.arange(REPEAT), c[k].argmax(axis=1)].mean():.1f}"


rows = [("每次都停在最好的一步（做不到，只作对照）", [f"{100*runs[n]['真'].max(axis=1).mean():.1f}" for n, _, _ in SETTINGS]),
        (f"一直加到 {STEPS} 条", [f"{100*runs[n]['真'][:, -1].mean():.1f}" for n, _, _ in SETTINGS]),
        ("停在“另一批 AI 答案”最好的一步", [stop_by(runs[n], "另") for n, _, _ in SETTINGS])]
for m in TRUSTED:
    rows.append((f"停在“随机 {m} 件人工答案”最好的一步", [stop_by(runs[n], m) for n, _, _ in SETTINGS]))
for m in TRUSTED[:2]:
    rows.append((f"用随机 {m} 件人工答案逐次检查每处改动", [
        f"{100*np.mean([gated(s, r, h, fixed=m)[0] for s in range(REPEAT)]):.1f}" for _, r, h in SETTINGS]))
res = [np.array([gated(s, r, h) for s in range(REPEAT)]) for _, r, h in SETTINGS]
rows.append(("每次改动抽 8 件变了的请人看，6 件对才收", [f"{100*m[:, 0].mean():.1f}" for m in res]))
rows.append(("    平均一共请人看几件", [f"{m[:, 1].mean():.0f}" for m in res]))
rows.append(("    平均收下 / 退回几次改动", [f"{m[:, 2].mean():.1f} / {m[:, 3].mean():.1f}" for m in res]))
res = [np.array([gated(s, r, h, slip=.1) for s in range(REPEAT)]) for _, r, h in SETTINGS]
rows.append(("同样抽 8 件，但看的人有一成随手判错", [f"{100*m[:, 0].mean():.1f}" for m in res]))
rows.append(("    平均一共请人看几件", [f"{m[:, 1].mean():.0f}" for m in res]))
rows.append(("    平均收下 / 退回几次改动", [f"{m[:, 2].mean():.1f} / {m[:, 3].mean():.1f}" for m in res]))
print("   " + pad("", 42) + "".join(pad(n, 14, True) for n, _, _ in SETTINGS))
for lab, v in rows:
    print("   " + pad(lab, 42) + "".join(pad(x, 14, True) for x in v))
print("   为什么看变了的更省：改动影响 5% 的个案时，随机请人判 100 件，平均只有 5 件结论变了")
print("   新增的“支持”实际对几成时，8 件里至少 6 件对的机会：" + "，".join(
    f"{pct(p, 0)}→{pct(binom_sf(6, 8, p))}" for p in (.1, .3, .36, .5, .7, .9)))
print()

print("三、几个 AI 按同一份规则各判一遍，至少有一个不同的机会")
print("   没写清的情形，每个 AI 以概率 p 理解成其中一种；写清的情形，每个 AI 各有 2% 判错")
print("   " + pad("几个 AI", 12) + "".join(pad(f"p={p}", 10, True) for p in (.5, .7, .9)) + pad("写清的", 12, True))
for k in (2, 3, 5):
    print("   " + pad(k, 12) + "".join(pad(pct(1 - p**k - (1-p)**k), 10, True) for p in (.5, .7, .9))
          + pad(pct(1 - .98**k - .02**k), 12, True))
gap, clear = 45, 255
for k in (3, 5):
    a, b = gap * (1 - .7**k - .3**k), clear * (1 - .98**k - .02**k)
    print(f"   300 件里 45 件没写清（15%），{k} 个 AI，p=0.7：平均标出 {a+b:.0f} 件，其中 {a:.0f} 件真的没写清（{pct(a/(a+b), 0)}），漏掉 {gap-a:.0f} 件")
print(f"   随便看 43 件，平均只有 {43*gap/(gap+clear):.0f} 件是没写清的")
print(f"   如果有一半的情形里几个 AI 沿用同一种理解，3 个 AI、p=0.7 时找出的比例从 {pct(1-.7**3-.3**3)} 降到 {pct(.5*(1-.7**3-.3**3))}")
print()

print("四、答对加 1 分，答错扣 k 分，存疑 0 分：把握超过多少才值得下结论")
print("   把握 t 对应扣分 k = t/(1-t)；扣分 k 对应把握 t = k/(1+k)")
print("   " + "，".join(f"{pct(t, 0)}→扣 {t/(1-t):.1f}" for t in (.5, .75, .8, .9, .95)))
print("   " + "，".join(f"扣 {k}→{pct(k/(1+k))}" for k in (1, 2, 3, 9, 20)))
