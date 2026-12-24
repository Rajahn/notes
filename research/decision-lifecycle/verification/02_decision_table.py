"""第 2 章：把规则写成决策表后，机械地检查有没有遗漏和冲突。

例子是虚构的退款规则。条件的每一种组合都枚举一遍：
  没有任何规则管到 → 遗漏
  有两条以上规则管到且结论不同 → 冲突
"""
from itertools import product

CONDITIONS = {
    "看到损坏": ["是", "否", "看不清"],
    "像使用造成": ["是", "否", "分不清"],
    "在期限内提出": ["是", "否"],
}

RULES = [
    ("甲", {"看到损坏": "否"}, "不支持"),
    ("乙", {"在期限内提出": "否"}, "不支持"),
    ("丙", {"看到损坏": "是", "像使用造成": "否", "在期限内提出": "是"}, "支持"),
    ("丁", {"看到损坏": "是", "像使用造成": "是"}, "不支持"),
    ("戊", {"看到损坏": "是", "在期限内提出": "否"}, "转人工"),
]


def check(rules):
    names = list(CONDITIONS)
    gaps, conflicts, covered = [], [], 0
    for values in product(*CONDITIONS.values()):
        case = dict(zip(names, values))
        hit = [(n, r) for n, cond, r in rules if all(case[k] == v for k, v in cond.items())]
        results = {r for _, r in hit}
        if not hit:
            gaps.append(case)
        elif len(results) > 1:
            conflicts.append((case, hit))
        else:
            covered += 1
    return covered, gaps, conflicts


def show(title, rules):
    covered, gaps, conflicts = check(rules)
    total = covered + len(gaps) + len(conflicts)
    print(f"{title}：共 {total} 种组合，{covered} 种有唯一结论，遗漏 {len(gaps)} 种，冲突 {len(conflicts)} 种")
    for case in gaps:
        print("  遗漏：" + "，".join(f"{k}={v}" for k, v in case.items()))
    for case, hit in conflicts:
        print("  冲突：" + "，".join(f"{k}={v}" for k, v in case.items())
              + " → " + " / ".join(f"规则{n}说{r}" for n, r in hit))


show("初稿", RULES)
print()
FIXED = [
    ("甲", {"看到损坏": "否"}, "不支持"),
    ("乙", {"看到损坏": "是", "在期限内提出": "否"}, "不支持"),
    ("丙", {"看到损坏": "是", "像使用造成": "否", "在期限内提出": "是"}, "支持"),
    ("丁", {"看到损坏": "是", "像使用造成": "是", "在期限内提出": "是"}, "不支持"),
    ("己", {"看到损坏": "是", "像使用造成": "分不清", "在期限内提出": "是"}, "存疑（没规定）"),
    ("庚", {"看到损坏": "看不清"}, "存疑（补材料）"),
]
show("补全后", FIXED)
