"""第 5 章 手算小世界：两道条件独立的三档读数（共用数字的复核 + 新增数字）。
运行：python3 -B ch05_world.py"""
from fractions import Fraction as Fr
from itertools import product, combinations

LV = ['L', 'M', 'H']
PP = dict(L=Fr(2, 10), M=Fr(3, 10), H=Fr(5, 10))   # P(读数 | 正)
PN = dict(L=Fr(6, 10), M=Fr(3, 10), H=Fr(1, 10))   # P(读数 | 负)
PI = Fr(2, 10)                                      # 基础率
CELLS = [(a, b) for a in LV for b in LV]
P1 = {c: PP[c[0]] * PP[c[1]] for c in CELLS}
P0 = {c: PN[c[0]] * PN[c[1]] for c in CELLS}
LR = {c: P1[c] / P0[c] for c in CELLS}

def f(x, d=4): return ('%.' + str(d) + 'f') % float(x)

print('== 1. 联合概率表（正 / 负）与似然比')
for a in LV:
    print('  ', a, ' 正:', ' '.join(f(P1[(a, b)], 2) for b in LV), ' | 负:', ' '.join(f(P0[(a, b)], 2) for b in LV),
          ' | LR:', ' '.join(str(LR[(a, b)]) for b in LV))
print('  单题似然比:', {a: str(PP[a] / PN[a]) for a in LV})

def rule(sel):
    return sum(P1[c] for c in sel), sum(P0[c] for c in sel)
R = {
 'AND(=H)': [('H', 'H')],
 'OR(=H)': [c for c in CELLS if 'H' in c],
 'AND(>=M)': [c for c in CELLS if 'L' not in c],
 'LR>=5': [c for c in CELLS if LR[c] >= 5],
 'LR>=5+(H,L)': [c for c in CELLS if LR[c] >= 5] + [('H', 'L')],
}
print('== 2. 五条规则 (召回, 误报率)')
for k, v in R.items():
    t, fp = rule(v); print('  %-12s %s  召回=%s 误报率=%s' % (k, sorted(v), f(t, 2), f(fp, 2)))
print('  交换: MM 正/负 =', f(P1[('M','M')],2), f(P0[('M','M')],2), '; HL 正/负 =', f(P1[('H','L')],2), f(P0[('H','L')],2))

# 2b. 所有“每题一个阈值位 + 任意布尔组合”的规则 vs 似然比规则
def thr_bits():
    # 每题一个阈值：>=L(恒真) / >=M / >=H / 恒假
    return {'>=M': lambda a: a != 'L', '=H': lambda a: a == 'H'}
rect = {}
bits = thr_bits()
for n1, b1 in bits.items():
    for n2, b2 in bits.items():
        for tt in product([0, 1], repeat=4):       # 2 位输入的任意布尔函数
            g = dict(zip([(0,0),(0,1),(1,0),(1,1)], tt))
            sel = tuple(sorted(c for c in CELLS if g[(int(b1(c[0])), int(b2(c[1])))]))
            rect[sel] = '%s/%s:%s' % (n1, n2, ''.join(map(str, tt)))
# 单题规则也算
for n1, b1 in bits.items():
    rect[tuple(sorted(c for c in CELLS if b1(c[0])))] = 'q1 ' + n1
pts = {sel: rule(sel) for sel in rect}
print('== 2b. “每题一个阈值位再做任意布尔组合”可实现的区域数:', len(pts))
# 所有 512 个格子子集的 (召回, 误报率) 前沿
allsets = []
for r in range(10):
    for s in combinations(CELLS, r):
        allsets.append((rule(s), s))
def dominated(p, others):
    return any(o[0] >= p[0] and o[1] <= p[1] and o != p for o in others)
front = sorted({p for p, s in allsets if not dominated(p, [q for q, _ in allsets])})
print('  全部 512 个判正区域的帕累托前沿点数:', len(front))
rect_pts = set(pts.values())
on_front = [p for p in front if p in rect_pts]
print('  前沿上能被“阈值位组合”实现的点:', [(f(a,2), f(b,2)) for a, b in on_front])
print('  (0.65,0.13) 是否可由阈值位组合实现:', (Fr(65,100), Fr(13,100)) in rect_pts)
# 在误报率 <= 0.16 下，两类规则各自的最大召回
best_rect = max(p[0] for p in rect_pts if p[1] <= Fr(16,100))
best_any = max(p[0] for p, s in allsets if p[1] <= Fr(16,100))
print('  误报率<=0.16 时：阈值位组合最大召回=%s；任意区域(=似然比排序)最大召回=%s' % (f(best_rect,2), f(best_any,2)))
best_rect13 = max(p[0] for p in rect_pts if p[1] <= Fr(13,100))
print('  误报率<=0.13 时：阈值位组合最大召回=%s' % f(best_rect13,2))

print('== 3. 后验（基础率 0.2）')
def post(c): return PI * P1[c] / (PI * P1[c] + (1 - PI) * P0[c])
for c in CELLS: print('  ', ''.join(c), f(post(c)))
single = {a: PI * PP[a] / (PI * PP[a] + (1 - PI) * PN[a]) for a in LV}
print('  单读数后验:', {k: f(v) for k, v in single.items()})
print('  P(格子) =', {''.join(c): f(PI*P1[c]+(1-PI)*P0[c]) for c in CELLS})

def risk(parts, wfp, wfn):
    r = 0; pos = []
    for sel in parts:
        a = PI * sum(P1[c] for c in sel); b = (1 - PI) * sum(P0[c] for c in sel)
        if wfp * b < wfn * a: pos.append(sel)
        r += min(wfp * b, wfn * a)
    return r, pos
def parts_by(fn):
    d = {}
    for c in CELLS: d.setdefault((fn(c[0]), fn(c[1])), []).append(c)
    return list(d.values())
full = [[c] for c in CELLS]
geM = parts_by(lambda a: a != 'L'); eqH = parts_by(lambda a: a == 'H')
print('== 4. 每案贝叶斯风险')
for wfp, wfn in [(2, 1), (1, 1), (4, 1), (1, 2), (1, 4), (1, 9)]:
    none = min(wfp * (1 - PI), wfn * PI)
    print('  w_FP:w_FN=%d:%d 阈值=%s 不看=%s 原始=%s >=M截=%s =H截=%s' % (
        wfp, wfn, Fr(wfp, wfp + wfn), f(none), f(risk(full, wfp, wfn)[0]), f(risk(geM, wfp, wfn)[0]), f(risk(eqH, wfp, wfn)[0])))
    print('      原始下判正格子:', [''.join(s[0]) for s in risk(full, wfp, wfn)[1]])
# ≥M 截法 2:1 下四个信号的后验
for sel in geM:
    a = PI * sum(P1[c] for c in sel); b = (1 - PI) * sum(P0[c] for c in sel)
    print('  >=M 信号', [''.join(c) for c in sel], '概率=%s 后验=%s' % (f(a + b), f(a / (a + b))))
for sel in eqH:
    a = PI * sum(P1[c] for c in sel); b = (1 - PI) * sum(P0[c] for c in sel)
    print('  =H 信号', [''.join(c) for c in sel], '概率=%s 后验=%s' % (f(a + b), f(a / (a + b))))

print('== 5. Blackwell 不可比：单题 =H 位 vs 单题 >=M 位（同一读数的两种混淆）')
def single_risk(fn, wfp, wfn):
    r = 0
    for v in (True, False):
        a = PI * sum(PP[x] for x in LV if fn(x) == v); b = (1 - PI) * sum(PN[x] for x in LV if fn(x) == v)
        r += min(wfp * b, wfn * a)
    return r
for wfp, wfn in [(2, 1), (1, 1), (1, 2), (1, 4), (1, 6), (1, 9)]:
    full1 = sum(min(wfp * (1 - PI) * PN[x], wfn * PI * PP[x]) for x in LV)
    print('  %d:%d  =H位=%s  >=M位=%s  三档原值=%s  不看=%s' % (wfp, wfn, f(single_risk(lambda x: x == 'H', wfp, wfn)),
          f(single_risk(lambda x: x != 'L', wfp, wfn)), f(full1), f(min(wfp * (1 - PI), wfn * PI))))
print('  =H位: Se=%s FPR=%s ; >=M位: Se=%s FPR=%s' % (f(PP['H'],2), f(PN['H'],2), f(PP['H']+PP['M'],2), f(PN['H']+PN['M'],2)))
# 两题都截的版本
for wfp, wfn in [(2, 1), (1, 1), (1, 4), (1, 6)]:
    print('  两题都截 %d:%d  =H=%s  >=M=%s' % (wfp, wfn, f(risk(eqH, wfp, wfn)[0]), f(risk(geM, wfp, wfn)[0])))

print('== 6. 练习 L1：每题最少保留几档才无损（对每题的所有划分暴力搜索）')
def partitions(s):
    if not s: yield []; return
    first, rest = s[0], s[1:]
    for p in partitions(rest):
        for i in range(len(p)): yield p[:i] + [[first] + p[i]] + p[i+1:]
        yield [[first]] + p
PARTS = list(partitions(LV))
for wfp, wfn in [(4, 1), (2, 1), (1, 1), (1, 2)]:
    full_r, posc = risk(full, wfp, wfn)
    best = None
    for p1 in PARTS:
        for p2 in PARTS:
            m1 = {x: i for i, g in enumerate(p1) for x in g}; m2 = {x: i for i, g in enumerate(p2) for x in g}
            d = {}
            for c in CELLS: d.setdefault((m1[c[0]], m2[c[1]]), []).append(c)
            r = risk(list(d.values()), wfp, wfn)[0]
            if r == full_r:
                key = (len(p1) + len(p2), len(p1), len(p2))
                if best is None or key < best[0]: best = (key, p1, p2)
    print('  %d:%d 后验阈值=%s 判正格子=%s 全信息风险=%s 最少档数(q1,q2)=%s 划分=%s | %s' % (
        wfp, wfn, Fr(wfp, wfp+wfn), [''.join(s[0]) for s in posc], f(full_r), best[0][1:], best[1], best[2]))
    # 恰好打平的格子
    ties = [''.join(c) for c in CELLS if post(c) == Fr(wfp, wfp + wfn)]
    if ties: print('      后验恰等于阈值的格子:', ties)

print('== 7. 512 个区域的完整帕累托前沿（召回, 误报率）及其中一个实现区域')
for p in front:
    s = min((s for q, s in allsets if q == p), key=len)
    print('  (%s, %s)' % (f(p[0], 2), f(p[1], 2)), [''.join(c) for c in s], ' 阈值位可实现' if p in rect_pts else '')

print('== 8. 去掉“条件独立”：第二道题是第一道的复读（完全相关），对数似然比照加会重复计数')
# 真实联合：两题读数恒相同，(a,a) 的概率 = 单题 P(a)
for a in LV:
    lr_true = PP[a] / PN[a]; lr_sum = (PP[a] / PN[a]) ** 2
    pt = PI * lr_true / (PI * lr_true + 1 - PI); ps = PI * lr_sum / (PI * lr_sum + 1 - PI)
    print('  读数 %s%s: 真似然比=%s 照加后=%s 真后验=%s 照加后验=%s' % (a, a, lr_true, lr_sum, f(pt), f(ps)))
# 2:1 下按“照加后验 >= 2/3”判正 vs 最优
def risk_dup(pos_levels):
    return sum((2 * (1 - PI) * PN[a]) if a in pos_levels else (PI * PP[a]) for a in LV)
print('  2:1 风险：照加规则(判正 HH)=%s ；最优(全判负)=%s' % (f(risk_dup({'H'})), f(risk_dup(set()))))

print('== 9. 审稿补充：互信息（比特）与数据处理不等式；Blackwell 序只是偏序，互信息却给出全序')
from math import log2
def H2(p):
    p = float(p)
    return 0.0 if p in (0.0, 1.0) else -p * log2(p) - (1 - p) * log2(1 - p)
def mi(parts):
    """I(y; 信号)，信号 = parts 中的一块；= H(y) - Σ P(块) h_b(后验)"""
    tot = H2(PI)
    for sel in parts:
        a = PI * sum(P1[c] for c in sel); b = (1 - PI) * sum(P0[c] for c in sel)
        if a + b > 0: tot -= float(a + b) * H2(a / (a + b))
    return tot
def mi_single(groups):
    tot = H2(PI)
    for g in groups:
        a = PI * sum(PP[x] for x in g); b = (1 - PI) * sum(PN[x] for x in g)
        tot -= float(a + b) * H2(a / (a + b))
    return tot
print('  H(y) = h_b(0.2) = %.4f' % H2(PI))
print('  两题原始读数 I = %.4f ; 两题各 =H 截 I = %.4f ; 两题各 >=M 截 I = %.4f' % (mi(full), mi(eqH), mi(geM)))
print('  单题三档 I = %.4f ; 单题 =H 位 I = %.4f ; 单题 >=M 位 I = %.4f' % (
    mi_single([['L'], ['M'], ['H']]), mi_single([['L', 'M'], ['H']]), mi_single([['L'], ['M', 'H']])))
print('  偷看真相的“加工” T=y：I(y;T) = H(y) = %.4f > 两题原始读数的 %.4f；2:1 风险 0 对 %s' % (H2(PI), mi(full), f(risk(full, 2, 1)[0])))
print('  互信息把两种截法排成全序（=H 高于 >=M），而 1:9 下 >=M 截的风险 %s 低于 =H 截的 %s' % (
    f(risk(geM, 1, 9)[0]), f(risk(eqH, 1, 9)[0])))
