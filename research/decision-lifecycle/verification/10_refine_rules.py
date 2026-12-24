"""第 10 章：用判错的个案，机械地提出“放宽哪条、收紧哪条”，再逐条核对改好几件、改坏几件。

做法来自 1984 年的 SEEK（Politakis 与 Weiss）：
  人说支持、程序没支持 → 找“只差一个条件就成立”的支持规则，记一次“该放宽这个条件”
  人说不支持、程序支持了 → 对成立的那条支持规则，记一次“该收紧”
然后只把记次数多的改法拿去整体重算，看净效果。数据是虚构的。
"""
from collections import Counter
import numpy as np
from common import binom_sf, pad, pct

rng = np.random.default_rng(7)
FACTS = ["有破损", "破损在要害处", "未使用", "期限内", "商家承认", "材料齐全"]
RULES = {
    "R1": {"有破损": 1, "破损在要害处": 1, "未使用": 1, "期限内": 1},
    "R2": {"商家承认": 1, "期限内": 1, "材料齐全": 1},
}


def intent(f):
    """规则本来的意图（程序不知道）：破损不必在要害处；商家承认时，材料不必齐全，但要有破损。"""
    return (f["有破损"] and f["未使用"] and f["期限内"]) or (f["商家承认"] and f["期限内"] and f["有破损"])


def decide(rules, f):
    return [n for n, c in rules.items() if all(f[k] == v for k, v in c.items())]


def make(n):
    prob = [0.5, 0.45, 0.7, 0.85, 0.3, 0.7]
    cases = []
    for _ in range(n):
        f = {k: int(rng.random() < p) for k, p in zip(FACTS, prob)}
        y = int(intent(f))
        if rng.random() < 0.04:           # 参照答案有 4% 标错
            y = 1 - y
        cases.append((f, y))
    return cases


def report(name, rules, cases):
    said = [bool(decide(rules, f)) for f, _ in cases]
    tp = sum(s and y for s, (_, y) in zip(said, cases))
    p = tp / max(1, sum(said))
    r = tp / sum(y for _, y in cases)
    print(f"  {pad(name, 34)} 精度 {pct(p)}  召回 {pct(r)}")
    return said


work, check = make(400), make(400)
print("一、起点")
base = report("现有规则（开发数据）", RULES, work)
votes, bad = Counter(), Counter()
for f, y in work:
    fired = decide(RULES, f)
    if y and not fired:
        gap = {n: [k for k, v in c.items() if f[k] != v] for n, c in RULES.items()}
        near = min(len(v) for v in gap.values())
        if near == 1:
            for n, miss in gap.items():
                if len(miss) == 1:
                    votes[(n, miss[0])] += 1
    if not y and fired:
        for n in fired:
            bad[n] += 1
print()
print("二、漏判里“只差一个条件”的统计（次数多的先试）")
for (n, k), c in votes.most_common():
    print(f"  放宽 {n} 的“{k}”：{c} 件")
for n, c in bad.most_common():
    print(f"  收紧 {n}：误判里有 {c} 件是它造成的")

print()
print("三、每种改法整体重算：改好几件、改坏几件")
print("  " + pad("改法", 34) + pad("改好", 8) + pad("改坏", 8) + "如果好坏本来各半，出现这个结果的概率")
trials = {}
for (n, k), _ in votes.most_common():
    r = {m: dict(c) for m, c in RULES.items()}
    del r[n][k]
    trials[f"放宽 {n} 的“{k}”"] = r
r = {m: dict(c) for m, c in RULES.items()}
r["R2"] = {**r["R2"], "有破损": 1}
trials["收紧 R2：加上“有破损”"] = r
for name, rules in trials.items():
    now = [bool(decide(rules, f)) for f, _ in work]
    good = sum((s == bool(y)) and (b != bool(y)) for s, b, (_, y) in zip(now, base, work))
    worse = sum((s != bool(y)) and (b == bool(y)) for s, b, (_, y) in zip(now, base, work))
    chance = binom_sf(good, good + worse, 0.5) if good + worse else 1.0
    print("  " + pad(name, 34) + pad(good, 8) + pad(worse, 8) + ("小于 0.0001" if chance < 1e-4 else f"{chance:.4f}"))

print()
print("四、采用两处站得住的改动，在没用过的数据上核对")
final = {"R1": {"有破损": 1, "未使用": 1, "期限内": 1}, "R2": {"商家承认": 1, "期限内": 1, "有破损": 1}}
report("现有规则（没用过的数据）", RULES, check)
report("修改后（没用过的数据）", final, check)
print("  参照答案有约 4% 标错，所以即使规则完全符合意图，量出来也到不了 100%")

print()
print("五、改好 g 件、改坏 b 件时，“其实没有进步”也会这样的概率（单侧符号检验）")
print("  " + pad("", 10) + "".join(pad(f"改坏 {b}", 10) for b in (0, 1, 2, 4, 6)))
for g in (3, 5, 8, 12, 16, 20):
    print("  " + pad(f"改好 {g}", 10) + "".join(pad(f"{binom_sf(g, g+b, 0.5):.3f}", 10) for b in (0, 1, 2, 4, 6)))
