"""第 5 章：让模型一步步照着规则推，和让程序照着规则算，差在哪里。"""
from itertools import product
from common import pct

print("一、规则有 m 个条件，模型每个条件处理对的概率是 q，全部处理对的概率是 q 的 m 次方")
print("   q      5 个条件   10 个条件   20 个条件")
for q in (0.95, 0.98, 0.99, 0.999):
    print(f"{pct(q):>6}   {pct(q**5):>8}   {pct(q**10):>8}   {pct(q**20):>8}")

print()
print("二、同一件申请跑两遍，两遍结论相同的概率（每遍判对的概率 r，两遍互不影响）")
for r in (0.80, 0.90, 0.95, 0.99):
    print(f"r = {pct(r)}：相同的概率 {pct(r*r + (1-r)*(1-r))}")

print()
print("三、三值逻辑：是、否、不知道")
T, F, U = "是", "否", "不知道"


def and_(a, b):
    if a == F or b == F:
        return F
    return T if a == b == T else U


def or_(a, b):
    if a == T or b == T:
        return T
    return F if a == b == F else U


def rule(damage, fault, waived):
    """支持 = 有损坏，并且（是质量问题，或者商家已同意）"""
    return and_(damage, or_(fault, waived))


for case in ((T, U, T), (F, U, U), (T, U, F), (U, T, F)):
    print(f"  有损坏={case[0]}，质量问题={case[1]}，商家已同意={case[2]} → {rule(*case)}")

checked = changed = 0
for case in product((T, F, U), repeat=3):
    result = rule(*case)
    if result == U:
        continue
    for full in product((T, F), repeat=3):
        if all(c in (U, f) for c, f in zip(case, full)):
            checked += 1
            changed += rule(*full) != result
print(f"  穷举：已经得出“是”或“否”的情形，把“不知道”换成任何实际值，共 {checked} 种，结论改变的有 {changed} 种")
