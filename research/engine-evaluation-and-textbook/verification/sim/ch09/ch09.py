#!/usr/bin/env python3
"""第 9 章全部数字的核对脚本。运行：python3 -B ch09.py > ch09.out

只读导入仓库 cli/iteration/choose.py 的纯函数 price / corrections_to_goal / feasible_counts，
不写仓库任何文件（-B 关闭字节码缓存）。
"""
import sys
from fractions import Fraction as Fr
from itertools import combinations

sys.dont_write_bytecode = True
sys.path.insert(0, str(__import__('pathlib').Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')) / 'cli' / 'iteration'))
import choose  # noqa: E402

GOAL = {'precision': Fr(4, 5), 'recall': Fr(4, 5)}


def f4(x):
    return f'{float(x):.4f}'


def prec(tp, fp):
    return Fr(tp, tp + fp) if tp + fp else None


def rec(tp, fn):
    return Fr(tp, tp + fn)


def f1(tp, fp, fn):
    return Fr(2 * tp, 2 * tp + fp + fn)


def L(tp, fp, fn, wfp=2, wfn=1):
    return wfp * fp + wfn * fn


def ctg(tp, fp, fn, goal=GOAL):
    return choose.corrections_to_goal(tp, fp, fn, goal)


def slack(tp, fp, p0=Fr(4, 5)):
    return (1 - p0) * tp - p0 * fp


def upper_hull(points):
    """(FP,TP) 点集的上凸包（左到右），points: list of (name, fp, tp)."""
    pts = sorted(points, key=lambda t: (t[1], -t[2]))
    # 每个 FP 只留 TP 最大者
    best = {}
    for n, x, y in pts:
        if x not in best or y > best[x][2]:
            best[x] = (n, x, y)
    pts = [best[x] for x in sorted(best)]
    hull = []
    for p in pts:
        while len(hull) >= 2:
            (n1, x1, y1), (n2, x2, y2) = hull[-2], hull[-1]
            # 去掉不在上凸包上的中间点（叉积 >= 0 表示非严格右转）
            if (x2 - x1) * (p[2] - y1) - (y2 - y1) * (p[1] - x1) >= 0:
                hull.pop()
            else:
                break
        hull.append(p)
    # 上凸包只保留 TP 单调不降的部分（往右 TP 下降的部分不是“上-左”前沿）
    out = [hull[0]]
    for p in hull[1:]:
        if p[2] >= out[-1][2]:
            out.append(p)
    return out


def hull_tp_at(hull, fp):
    for (n1, x1, y1), (n2, x2, y2) in zip(hull, hull[1:]):
        if x1 <= fp <= x2:
            return Fr(y1) + Fr(fp - x1, x2 - x1) * (y2 - y1), (n1, n2, Fr(fp - x1, x2 - x1))
    return None, None


def weighted_winners(progs, ws):
    """progs: dict name->(tp,fp,fn); 返回每个 w 的 argmin w*FP+FN（并列全列）."""
    res = []
    for w in ws:
        vals = {n: w * fp + fn for n, (tp, fp, fn) in progs.items()}
        m = min(vals.values())
        res.append((w, sorted(n for n, v in vals.items() if v == m), vals))
    return res


def dual_fp_budget(progs, phi):
    """min FN s.t. FP<=phi 的原问题 p*，以及 max_{lam>=0} min_h FN+lam(FP-phi) 的 d*（精确：在断点上取）."""
    feas = [fn for (tp, fp, fn) in progs.values() if fp <= phi]
    pstar = min(feas)
    # D(lam) 是分段线性凹函数，最大值在断点处：两两程序 L 相等的 lam，或 lam=0
    cands = {Fr(0)}
    items = list(progs.values())
    for (a, b) in combinations(items, 2):
        if a[1] != b[1]:
            lam = Fr(b[2] - a[2], a[1] - b[1])  # FN_a+lam FP_a = FN_b + lam FP_b
            if lam >= 0:
                cands.add(lam)
    best = None
    for lam in cands:
        D = min(fn + lam * (fp - phi) for (tp, fp, fn) in items)
        if best is None or D > best[1]:
            best = (lam, D)
    return pstar, best


print('=' * 72)
print('§1 工程困境：V7 污渍分支 15 TP / 6 FP')
a, b = 15, 6
print(f'  边际精确率 = {a}/{a+b} = {f4(Fr(a, a+b))}; ΔL(2:1) = 2*{b} - {a} = {2*b-a}; '
      f'Δs = 0.2*{a} - 0.8*{b} = {f4(slack(a, b))}')
for name, (tp, fp, fn) in {'P0 vis': (38, 7, 58), 'V8 vis': (41, 8, 55), 'V6 vis': (49, 7, 47),
                           'P0 chk': (18, 4, 26), 'V8 chk': (22, 5, 22), 'V6 chk': (26, 5, 18)}.items():
    print(f'  {name}: TP/FP/FN={tp}/{fp}/{fn} P={f4(prec(tp,fp))} R={f4(rec(tp,fn))} L={L(tp,fp,fn)} '
          f'F1={f4(f1(tp,fp,fn))} 可行={choose.feasible_counts(tp,fp,fn,GOAL)}')

print('=' * 72)
print('§2 小世界：10 个正例，A/B/C')
small = {'A': (7, 0, 3), 'B': (8, 2, 2), 'C': (10, 3, 0)}
for n, (tp, fp, fn) in small.items():
    print(f'  {n}: P={prec(tp,fp)}={f4(prec(tp,fp))} R={f4(rec(tp,fn))} L={L(tp,fp,fn)} F1={f1(tp,fp,fn)}={f4(f1(tp,fp,fn))} '
          f'可行={choose.feasible_counts(tp,fp,fn,GOAL)} 改正数={ctg(tp,fp,fn)["total"]}')
hull = upper_hull([(n, fp, tp) for n, (tp, fp, fn) in small.items()])
print('  上凸包顶点 (FP,TP):', [(n, x, y) for n, x, y in hull])
h, info = hull_tp_at(hull, 2)
print(f'  线段 AC 在 FP=2 处 TP = {h} = 7 + (2/3)*3 ; B 的 TP=8 → 低 {h-8}')
print('  加权和 w*FP+FN：A=3, B=2w+2, C=3w')
for w, win, vals in weighted_winners(small, [Fr(1, 4), Fr(1, 2), Fr(9, 10), Fr(1), Fr(11, 10), Fr(3, 2), Fr(2), Fr(4), Fr(9)]):
    print(f'    w={w}: ' + ', '.join(f'{n}={v}' for n, v in vals.items()) + f' → 选 {win}')
# 精确扫：B 是否可能被选中（含并列）
ws = [Fr(k, 1000) for k in range(1, 20001)]
ever = set()
for w, win, _ in weighted_winners(small, ws):
    ever.update(win)
print('  w∈(0,20] 步长 0.001 扫描，出现过的最小者（含并列）:', sorted(ever))
best_f1 = max(small, key=lambda n: f1(*small[n]))
print(f'  F1 最大者 = {best_f1}')
pstar, (lam, d) = dual_fp_budget(small, 2)
print(f'  min FN s.t. FP<=2: p* = {pstar}; d* = max_λ D(λ) = {d} at λ = {lam}; 间隙 = {pstar - d}')
for lam_ in [Fr(0), Fr(1, 2), Fr(1), Fr(3, 2), Fr(2)]:
    terms = {n: fn + lam_ * (fp - 2) for n, (tp, fp, fn) in small.items()}
    print(f'    λ={lam_}: ' + ', '.join(f'{n}={v}' for n, v in terms.items()) + f' → D={min(terms.values())}')
th = Fr(2, 3)
print(f'  随机混合：以 {th} 概率用 C、{1-th} 用 A：期望 FP={th*3}, TP={7+th*3}, FN={th*0+(1-th)*3}')

print('=' * 72)
print('§2 规模例（合成；96 正 / 354 负）')
scale = {'P0': (38, 7, 58), 'A': (60, 0, 36), 'E': (74, 12, 22), 'X': (78, 19, 18), 'B': (96, 25, 0), 'D': (88, 50, 8)}
trivial = {'全判负': (0, 0, 96), '全判正': (96, 354, 0)}
for n, (tp, fp, fn) in scale.items():
    c = ctg(tp, fp, fn)
    print(f'  {n}: P={f4(prec(tp,fp))} R={f4(rec(tp,fn))} F1={f4(f1(tp,fp,fn))} L={L(tp,fp,fn)} '
          f'L(4:1)={L(tp,fp,fn,4,1)} 改正数={c["total"]} (+TP {c["true_positives_to_add"]}, −FP {c["false_positives_to_remove"]}) '
          f'可行={choose.feasible_counts(tp,fp,fn,GOAL)} min(P/.8,R/.8)={f4(min(prec(tp,fp),rec(tp,fn))/Fr(4,5))}')
allp = dict(scale, **trivial)
hull = upper_hull([(n, fp, tp) for n, (tp, fp, fn) in allp.items()])
print('  上凸包顶点 (FP,TP):', [(n, x, y) for n, x, y in hull])
h, info = hull_tp_at(hull, 19)
print(f'  凸包在 FP=19 处 TP = {h} = {float(h):.2f}（{info[0]}、{info[1]} 混合，B 的权重 {info[2]}）；X 低 {float(h-78):.2f}')
# 帕累托与受支撑
def dominates(p, q):
    return p[0] >= q[0] and p[1] <= q[1] and (p[0] > q[0] or p[1] < q[1])
pareto = [n for n in allp if not any(dominates(allp[m], allp[n]) for m in allp if m != n)]
print('  帕累托点:', pareto)
# 加权和断点
ws = sorted({Fr(k, 100) for k in range(1, 1001)} | {Fr(36, 25)})
regions = []
for w, win, _ in weighted_winners(allp, ws):
    if not regions or regions[-1][1] != win:
        regions.append((w, win))
print('  加权和 w*FP+FN 最小者随 w 的变化（w 从 0.01 到 10，含 36/25）:', [(float(w), win) for w, win in regions])
print(f'  断点 w = 36/25 = {float(Fr(36,25))}：A = {Fr(36,25)*0+36}，B = {Fr(36,25)*25+0}')
ever = set()
for w, win, _ in weighted_winners(allp, [Fr(k, 1000) for k in range(1, 50001)]):
    ever.update(win)
print('  w∈(0,50] 步长 0.001 扫描出现过的最小者:', sorted(ever))
best_f1 = max(scale, key=lambda n: f1(*scale[n]))
print(f'  F1 最大者 = {best_f1} ({f4(f1(*scale[best_f1]))})')
# ε-约束
ranges = {}
for c in range(0, 97):
    feas = [(fp, -tp, n) for n, (tp, fp, fn) in allp.items() if tp >= c]
    fp, ntp, n = min(feas)
    ranges.setdefault(n, []).append(c)
print('  ε-约束（TP>=c 时 FP 最少，并列取 TP 大）:', {n: (min(v), max(v)) for n, v in ranges.items()})
# 去掉 X
nox = {n: v for n, v in scale.items() if n != 'X'}
order_L = sorted(nox, key=lambda n: L(*nox[n]))
order_c = sorted(nox, key=lambda n: ctg(*nox[n])['total'])
print('  去掉 X：按 L 排序', [(n, L(*nox[n])) for n in order_L])
print('           按改正数排序', [(n, ctg(*nox[n])['total']) for n in order_c])
print('  4:1 重算 L:', {n: L(*v, 4, 1) for n, v in scale.items()})
print('  min(P/p0,R/r0) 最大者:', max(scale, key=lambda n: min(prec(*scale[n][:2]), rec(scale[n][0], scale[n][2]))))
print('  去掉 X 后 min(P,R) 最大者:', max(nox, key=lambda n: min(prec(*nox[n][:2]), rec(nox[n][0], nox[n][2]))))
# 混合点的 F1
mt = Fr(19, 25)
mtp = 60 + mt * 36
print(f'  混合点 (FP=19, TP={float(mtp):.2f}) 的 F1 = {f4(Fr(2)*mtp/(mtp+19+96))}; A F1={f4(f1(*scale["A"]))}, B F1={f4(f1(*scale["B"]))}')
# 对偶：min FN s.t. FP <= 19
pstar, (lam, d) = dual_fp_budget(allp, 19)
print(f'  min FN s.t. FP<=19: p* = {pstar}; d* = {d} = {float(d):.2f} at λ* = {lam} = {float(lam)}; 间隙 = {float(pstar-d):.2f}')
# 双门槛同时价格化：min L s.t. TP-4FP>=0, TP>=77 ；凸化后 LP 值（枚举至多 3 点混合）
def lp_double(progs):
    items = list(progs.items())
    best = None
    names = [n for n, _ in items]
    vecs = [v for _, v in items]
    # 枚举 1、2、3 点支撑，在约束边界上解混合权重（精确有理数）
    import itertools
    for k in (1, 2, 3):
        for idx in itertools.combinations(range(len(vecs)), k):
            # 在 k 点单纯形上，目标线性，约束两条线性；最优在顶点：变量 θ (k 个) 满足 Σθ=1，
            # 再加 k-1 个取等号的约束（从 {TP-4FP=0, TP=77} 选）
            cons = [lambda v: v[0] - 4 * v[1], lambda v: v[0] - 77]
            for eqs in itertools.combinations(range(2), k - 1):
                # 解线性方程组
                rows = [[Fr(1)] * k + [Fr(1)]]
                for e in eqs:
                    g = cons[e]
                    rows.append([Fr(g(vecs[i])) for i in idx] + [Fr(0)])
                # 高斯消元
                m = [r[:] for r in rows]
                n_ = k
                ok = True
                for col in range(n_):
                    piv = next((r for r in range(col, n_) if m[r][col] != 0), None)
                    if piv is None:
                        ok = False
                        break
                    m[col], m[piv] = m[piv], m[col]
                    for r in range(n_):
                        if r != col and m[r][col] != 0:
                            fct = m[r][col] / m[col][col]
                            m[r] = [x - fct * y for x, y in zip(m[r], m[col])]
                if not ok:
                    continue
                th = [m[r][n_] / m[r][r] for r in range(n_)]
                if any(t < 0 for t in th):
                    continue
                tp = sum(t * vecs[i][0] for t, i in zip(th, idx))
                fp = sum(t * vecs[i][1] for t, i in zip(th, idx))
                fn = sum(t * vecs[i][2] for t, i in zip(th, idx))
                if tp - 4 * fp >= 0 and tp >= 77:
                    val = 2 * fp + fn
                    if best is None or val < best[0]:
                        best = (val, [(names[i], t) for t, i in zip(th, idx)], (tp, fp, fn))
    return best
best = lp_double(allp)
print(f'  双门槛凸化（允许随机混合）后 min L = {best[0]} = {float(best[0]):.2f}，混合 {[(n, str(t)) for n,t in best[1]]}，'
      f'期望 TP/FP/FN = {[float(x) for x in best[2]]}；确定性最优 L(X) = {L(*scale["X"])}；间隙 {float(L(*scale["X"])-best[0]):.2f}')
# 用对偶函数网格核对：D(μ,ν)=min_h 2FP+FN - μ(TP-4FP) - ν(TP-77)
bestD = None
for mu in [Fr(k, 100) for k in range(0, 201)]:
    for nu in [Fr(k, 100) for k in range(0, 301)]:
        D = min(2 * fp + fn - mu * (tp - 4 * fp) - nu * (tp - 77) for (tp, fp, fn) in allp.values())
        if bestD is None or D > bestD[0]:
            bestD = (D, mu, nu)
print(f'  网格（μ∈[0,2]、ν∈[0,3] 步长 0.01）上 max D(μ,ν) = {float(bestD[0]):.4f} at μ={float(bestD[1])}, ν={float(bestD[2])}')

print('=' * 72)
print('§3 门槛的线性形式与 price()')
pts = {'P0 vis': (38, 7, 58), 'V8 vis': (41, 8, 55), 'V6 vis': (49, 7, 47),
       'P0 chk': (18, 4, 26), 'V8 chk': (22, 5, 22), 'V6 chk': (26, 5, 18)}
for n, (tp, fp, fn) in pts.items():
    pr = choose.price({'cost': L(tp, fp, fn), 'tp': tp, 'fp': fp, 'fn': fn}, GOAL)
    s = slack(tp, fp)
    print(f'  {n}: s={s}={float(s)} ⌊s/0.8⌋={ (s / Fr(4,5)).__floor__() } price: required={pr["true_positives_required"]} '
          f'missing={pr["true_positives_missing"]} fp_allowed={pr["false_positives_allowed"]} '
          f'tp_per_fp={pr["true_positives_per_false_positive"]} corrections={pr["corrections_to_goal"]["total"]}')
print('  check 上：Prec>=0.8 ⇔ TP>=4FP ⇔ 44-FN>=4FP ⇔ 4FP+FN<=44；Rec>=0.8 ⇔ TP>=ceil(35.2)=36 ⇔ FN<=8')
print('  visible：TP>=ceil(76.8)=77，FP<=floor(TP/4)')

print('=' * 72)
print('§3 失配带：只加边际精确率 q 的分支，最多吸收 a <= s q/(0.8-q)')
for n, (tp, fp, fn) in pts.items():
    s = slack(tp, fp)
    npos = tp + fn
    row = []
    for q in (Fr(3, 4), Fr(7, 10), Fr(2, 3)):
        a = s * q / (Fr(4, 5) - q)
        cap = min(a, fn)
        row.append(f'q={q}: a<={a}={float(a):.2f}{"(超过 FN，召回到 100%)" if a >= fn else ""} 召回<={f4(Fr(tp)/npos + cap/npos)}')
    print(f'  {n} s={float(s)}: ' + ' | '.join(row))
print('  Δs = a(q-0.8)/q 验证：q=3/4, a=3 →', slack(3, 1), '=', Fr(3) * (Fr(3, 4) - Fr(4, 5)) / Fr(3, 4))
print('  整数走一遍：visible P0 连加「3 TP / 1 FP」分支')
tp, fp, fn = 38, 7, 58
for k in range(0, 16):
    t, f, n = tp + 3 * k, fp + k, fn - 3 * k
    print(f'    k={k:2d}: {t}/{f}/{n} L={L(t,f,n)} P={prec(t,f)}={f4(prec(t,f))} R={f4(rec(t,n))} s={float(slack(t,f)):.1f} '
          f'可行精确率={prec(t,f) >= Fr(4,5)}')

print('=' * 72)
print('§3 缺口算术：只加分支、不去旧误报（TP_final = 最少所需时）')
for n, (tp, fp, fn) in pts.items():
    npos = tp + fn
    req = -(-4 * npos // 5)
    add = req - tp
    fpmax = req // 4 - fp
    print(f'  {n}: 需 TP>={req}: +TP {add}, +FP <= {fpmax}, 平均边际精确率 >= {Fr(add, add+fpmax)} = {f4(Fr(add, add+fpmax))}; '
          f'fp_allowed(现在)={tp//4 - fp}')
    # 全局最低（允许超过最少所需 TP）
    best = min((Fr(t - tp, (t - tp) + (t // 4 - fp)), t) for t in range(req, npos + 1))
    print(f'      细节：允许 TP_final 超过 {req} 时，平均下限的最小值为 {best[0]}={f4(best[0])}（TP_final={best[1]}）')
    for k in (1, 2, 4):
        print(f'      先去掉 {k} 个旧 FP：平均下限 = {Fr(add, add+fpmax+k)} = {f4(Fr(add, add+fpmax+k))}')

print('=' * 72)
print('§3 ITERATION.md:75-79 / ITERATION_DESIGN §4.1 第二表（1000 例 200 正，目标 0.9/0.7）')
g97 = {'precision': Fr(9, 10), 'recall': Fr(7, 10)}
for n, (tp, fp, fn) in {'父版': (110, 15, 90), 'X': (40, 4, 160), 'Y': (130, 20, 70)}.items():
    c = ctg(tp, fp, fn, g97)
    print(f'  {n}: P={f4(prec(tp,fp))} R={f4(rec(tp,fn))} L1:1={L(tp,fp,fn,1,1)} L2:1={L(tp,fp,fn)} L9:1={L(tp,fp,fn,9,1)} '
          f'改正数={c["total"]} (+TP {c["true_positives_to_add"]}, −FP {c["false_positives_to_remove"]}) min(P/.9,R/.7)={f4(min(prec(tp,fp)/Fr(9,10), rec(tp,fn)/Fr(7,10)))}')
print('  2:1 保本边际精确率 = 2/3；p0/(1-p0) = 4；4:1 保本 = 4/5；9:1 保本 = 9/10')

print('=' * 72)
print('§6 练习 L1：加 D = (TP 9, FP 1, FN 1)')
s4 = dict(small, D=(9, 1, 1))
for n, (tp, fp, fn) in s4.items():
    print(f'  {n}: P={f4(prec(tp,fp))} R={f4(rec(tp,fn))} L={L(tp,fp,fn)} 可行={choose.feasible_counts(tp,fp,fn,GOAL)}')
hull = upper_hull([(n, fp, tp) for n, (tp, fp, fn) in s4.items()])
print('  上凸包顶点:', [(n, x, y) for n, x, y in hull])
pareto = [n for n in s4 if not any(dominates(s4[m], s4[n]) for m in s4 if m != n)]
print('  帕累托点:', pareto)
regions = []
for w, win, _ in weighted_winners(s4, [Fr(k, 100) for k in range(1, 1001)]):
    if not regions or regions[-1][1] != win:
        regions.append((w, win))
print('  w*FP+FN 最小者随 w:', [(str(w), win) for w, win in regions])
for w in (Fr(1, 2), Fr(1), Fr(2)):
    print(f'    w={w}:', {n: w * fp + fn for n, (tp, fp, fn) in s4.items()})
hd, _ = hull_tp_at(hull, 2)
print(f'  凸包在 FP=2 处 TP = {hd}；B 低 {hd-8}')

print('=' * 72)
print('§6 练习 L2：V8')
for n, (tp, fp, fn) in {'V8 vis': (41, 8, 55), 'V8 chk': (22, 5, 22)}.items():
    pr = choose.price({'cost': L(tp, fp, fn), 'tp': tp, 'fp': fp, 'fn': fn}, GOAL)
    print(f'  {n}: price={ {k: pr[k] for k in ("true_positives_required","true_positives_missing","false_positives_allowed","true_positives_per_false_positive")} } '
          f'corrections={pr["corrections_to_goal"]}')

print('=' * 72)
print('§6 练习 L3：V8 visible 41/8/55 上的 X1/X2/X3')
base = (41, 8, 55)
moves = {'X1': (6, 3), 'X2': (3, 0), 'X3': (-1, -2)}
def apply(state, dtp, dfp):
    tp, fp, fn = state
    return (tp + dtp, fp + dfp, fn - dtp)
def show(tag, st):
    c = ctg(*st)
    print(f'  {tag}: {st[0]}/{st[1]}/{st[2]} L={L(*st)} s={float(slack(st[0], st[1])):.1f} P={f4(prec(st[0],st[1]))} R={f4(rec(st[0],st[2]))} '
          f'改正数={c["total"]} (+TP {c["true_positives_to_add"]}, −FP {c["false_positives_to_remove"]}) '
          f'fp_allowed={st[0]//4 - st[1]} L(4:1)={L(*st,4,1)}')
show('父版 V8', base)
for k, (dtp, dfp) in moves.items():
    show(k, apply(base, dtp, dfp))
allm = base
for k, (dtp, dfp) in moves.items():
    allm = apply(allm, dtp, dfp)
show('三者全上', allm)
print('  X1 命中 9 例（6 TP / 3 FP）：边际精确率 6/9 =', f4(Fr(6, 9)), '；ΔL = 2*3-6 =', 2 * 3 - 6)
for (t, f) in [(6, 3), (6, 2), (6, 1), (6, 0), (5, 1), (5, 2)]:
    print(f'    提纯后 {t} TP / {f} FP：mp={Fr(t,t+f)}={f4(Fr(t,t+f))} ΔL={2*f-t} Δs={float(slack(t,f)):.1f}')
print('  建议顺序：X3 → X2 → 提纯后的 X1')
st = base
for tag, (dtp, dfp) in [('X3', (-1, -2)), ('X2', (3, 0)), ("X1'(6/1)", (6, 1))]:
    st = apply(st, dtp, dfp)
    show('  之后 ' + tag, st)
st2 = apply(apply(apply(base, -1, -2), 3, 0), 5, 1)
show("  若 X1' 只剩 5/1", st2)
# 若反过来先上未提纯的 X1
st3 = apply(base, 6, 3)
show('  先上 X1（未提纯）', st3)
print('  4:1 下各单独改动 ΔL:', {k: 4 * dfp - dtp for k, (dtp, dfp) in moves.items()}, '父版 L(4:1) =', L(*base, 4, 1))

print('=' * 72)
print('补充核对')
# 双门槛对偶的精确最优乘子
nu = Fr(7, 18)
Dex = min(2 * fp + fn - nu * (tp - 77) for (tp, fp, fn) in allp.values())
print(f'  μ=0, ν=7/18: D = {Dex} = {float(Dex):.4f}（与凸化 LP 值 767/18 相同 → 强对偶在凸化问题上成立）')
mixA, mixB = Fr(19, 36), Fr(17, 36)
mtp = mixA * 60 + mixB * 96
mfp = mixA * 0 + mixB * 25
print(f'  该混合的期望精确率 = {float(mtp/(mtp+mfp)):.4f}，召回 = {float(mtp/96):.4f}（精确率约束不紧 → 其乘子 μ*=0）')
# (P,R) 支配下的前沿（choose.frontier 的口径）
def pr_dom(a, b):
    pa, ra = prec(a[0], a[1]), rec(a[0], a[2])
    pb, rb = prec(b[0], b[1]), rec(b[0], b[2])
    return pa >= pb and ra >= rb and (pa > pb or ra > rb)
for nm, S in (('小世界', small), ('规模例', scale), ('小世界+D', s4)):
    fr = [n for n in S if not any(pr_dom(S[m], S[n]) for m in S if m != n)]
    print(f'  {nm}: (P,R) 非支配 = {fr}')
# 反例：(FP,TP) 帕累托但 (P,R) 被支配
u, v = (10, 1, 90), (100, 5, 0)
print(f'  口径差异例（n+=100）：u=TP10/FP1 P={f4(prec(10,1))} R={f4(rec(10,90))}；v=TP100/FP5 P={f4(prec(100,5))} R={f4(rec(100,0))}：'
      f'(P,R) 下 v 支配 u={pr_dom(v,u)}；(FP,TP) 下 v 支配 u={dominates(v,u)}')
# X3 之后的缺口
for tag, st in (('V8', (41, 8, 55)), ('V8+X3', (40, 6, 56)), ('V8+X3+X2', (43, 6, 53))):
    tp, fp, fn = st
    add, fpm = 77 - tp, 77 // 4 - fp
    print(f'  {tag}: 到 77 TP 需 +{add} TP，新增 FP ≤ {fpm}，平均边际精确率 ≥ {Fr(add, add+fpm)} = {f4(Fr(add, add+fpm))}')
# NP 引理边界随机化（3.2 节的三点观测例）
p0v, p1v = (Fr(1, 10), Fr(1, 10), Fr(8, 10)), (Fr(5, 10), Fr(4, 10), Fr(1, 10))
print(f'  NP 例：拒 a → 水平 {p0v[0]} 功效 {p1v[0]}；拒 b → 水平 {p0v[1]} 功效 {p1v[1]}；拒 {{a,b}} → 水平 {p0v[0]+p0v[1]}（超过 0.15）；'
      f'拒 a 且以 1/2 拒 b → 水平 {p0v[0]+p0v[1]/2} 功效 {p1v[0]+p1v[1]/2}')
# 第 1 节用到的余量直观数
print(f'  P0 check 再多 1 个误报：18/23 = {f4(Fr(18,23))}；P0 visible 再多 2 个误报：38/47 = {f4(Fr(38,47))}，再多 3 个：38/48 = {f4(Fr(38,48))}')
# 同一组分支在 2:1 与 4:1 下的命运（V8 visible 起点）
print('  四个分支 9/3、9/3、9/3、9/2 依次加到 V8 visible 41/8/55：')
st = (41, 8, 55)
for i, (a_, b_) in enumerate([(9, 3), (9, 3), (9, 3), (9, 2)], 1):
    nst = apply(st, a_, b_)
    print(f'    第 {i} 个 +{a_}/+{b_}：q={f4(Fr(a_,a_+b_))} ΔL(2:1)={2*b_-a_} ΔL(4:1)={4*b_-a_} → {nst[0]}/{nst[1]}/{nst[2]} '
          f'L={L(*nst)} s={float(slack(nst[0], nst[1])):.1f} P={f4(prec(nst[0],nst[1]))} R={f4(rec(nst[0],nst[2]))} '
          f'双80%={choose.feasible_counts(*nst, GOAL)}')
    st = nst
only41 = apply((41, 8, 55), 9, 2)
print(f'    4:1 下只有第 4 个被接受 → {only41[0]}/{only41[1]}/{only41[2]} P={f4(prec(only41[0],only41[1]))} R={f4(rec(only41[0],only41[2]))} '
      f'改正数={ctg(*only41)["total"]}')
# dossier.py:488-490 的默认 margin 随代价比变化
for wfp, wfn in ((1, 1), (2, 1), (3, 1), (4, 1), (9, 1)):
    m = max(0.8, min(0.85, wfp / (wfp + wfn) + 0.10))
    print(f'  dossier 默认 margin（目标精确率 0.8，代价 {wfp}:{wfn}）= max(0.8, min(0.85, {wfp}/{wfp+wfn}+0.10)) = {m:.4f}')
print(f'  提纯后 X1：6/7={f4(Fr(6,7))}，5/6={f4(Fr(5,6))}')
# 规模例：E 也不受支撑；X、E 想赢需要的 w 区间互相矛盾
hullS = upper_hull([(n, fp, tp) for n, (tp, fp, fn) in allp.items()])
hE, _ = hull_tp_at(hullS, 12)
print(f'  凸包在 FP=12 处 TP = {hE} = {float(hE):.2f}；E 低 {float(hE-74):.2f}')
print(f'  X<A ⇔ 19w+18<36 ⇔ w<{Fr(18,19)}≈{float(Fr(18,19)):.4f}；X<B ⇔ 19w+18<25w ⇔ w>{Fr(18,6)}')
print(f'  E<A ⇔ 12w+22<36 ⇔ w<{Fr(14,12)}≈{float(Fr(14,12)):.4f}；E<B ⇔ 12w+22<25w ⇔ w>{Fr(22,13)}≈{float(Fr(22,13)):.4f}')
print(f'  小世界：B<A ⇔ w<1/2；B<C ⇔ w>2')
# 练习 L3 的备选顺序（X3 因支持数被排除时）
st = base
for tag, (dtp, dfp) in [('X2', (3, 0)), ("X1'(6/1)", (6, 1))]:
    st = apply(st, dtp, dfp)
    show('  备选：之后 ' + tag, st)
st = apply(st, -1, -2)
show('  备选：最后补上 X3', st)
# 练习 2(b) 的越线例、小世界的 G 值、X3 的 Δs
print(f'  check V8 22/5 + 9TP/3FP：31/39 = {f4(Fr(31,39))}；+6TP/2FP：28/35 = {f4(Fr(28,35))}')
for n, (tp, fp, fn) in small.items():
    print(f'  小世界 G({n}) = min(P/0.8, R/0.8) = {f4(min(prec(tp,fp), rec(tp,fn)) / Fr(4,5))}')
print(f'  X3 的 Δs = 0.2*(-1) - 0.8*(-2) = {slack(-1,-2)}（= {slack(-1,-2)/Fr(1,5)} 个 TP 的空间）')
print(f'  ⌊77/4⌋-⌊41/4⌋ = {77//4 - 41//4}；⌊36/4⌋-⌊22/4⌋ = {36//4 - 22//4}')
print(f'  F1(精确率 1.0, 召回 0.1) = {f4(Fr(2)*1*Fr(1,10)/(1+Fr(1,10)))}')
q=Fr(2,3); print(f'  check V8 s=0.4 下 q=2/3 分支最多吸收 a = {Fr(2,5)*q/(Fr(4,5)-q)} TP；每 1 FP（连同 2 TP）Δs = {slack(2,1)}')


# ======================================================================
# 以下各节为正文修订时补充的数字与穷举核对。
# ======================================================================
import math
import random
from itertools import product

print('=' * 72)
print('R1 定理 1 的反例：去掉“线性”（把加号换成取大）、去掉“权重不全为 0”、去掉“漏判权重非负”')
cheb = {n: max(fp, fn) for n, (tp, fp, fn) in small.items()}
print('  小世界 max(FP, FN)：', cheb, '→ 唯一最小者', [n for n, v in cheb.items() if v == min(cheb.values())])
cheb_s = {n: max(Fr(18, 19) * fp, Fr(fn)) for n, (tp, fp, fn) in allp.items()}
print('  规模例 max(18/19·FP, FN)：', {n: round(float(v), 2) for n, v in cheb_s.items()},
      '→ 唯一最小者', [n for n, v in cheb_s.items() if v == min(cheb_s.values())])
neg = {n: -3 * fp - 2 * fn for n, (tp, fp, fn) in small.items()}
print('  小世界 w_FP=-3, w_FN=-2：', neg, '→ 唯一最小者', [n for n, v in neg.items() if v == min(neg.values())])
print('  小世界 w_FP=w_FN=0：J 恒为 0，三者并列，B 也是最小值点')
small_n = dict(small)
small_n['全判负'] = (0, 0, 10)
negfn = {n: 1 * fp - 1 * fn for n, (tp, fp, fn) in small_n.items()}
print('  小世界加全判负 (0,0)，w_FP=1, w_FN=-1：', negfn, '→ 唯一最小者', [n for n, v in negfn.items() if v == min(negfn.values())],
      '；FP=0 处的上凸包顶点是 A（TP 7）')


def envelope(pts):
    """(FP,TP) 点集的上凹包络顶点（含右侧下降段），从左到右。"""
    best = {}
    for x, y in pts:
        if x not in best or y > best[x]:
            best[x] = y
    seq = sorted(best.items())
    hull = []
    for p in seq:
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) >= 0:
                hull.pop()
            else:
                break
        hull.append(p)
    return hull


def env_at(hull, f):
    """包络在 FP=f 处的高度（f 在 [minFP, maxFP] 内）。"""
    for (x1, y1), (x2, y2) in zip(hull, hull[1:]):
        if x1 <= f <= x2:
            return Fr(y1) + Fr(f - x1, x2 - x1) * (y2 - y1)
    if len(hull) == 1 and hull[0][0] == f:
        return Fr(hull[0][1])
    return None


def dom(p, q):
    """p 支配 q；点为 (FP, TP)。"""
    return p[1] >= q[1] and p[0] <= q[0] and (p[1] > q[1] or p[0] < q[0])


def frontier_of(pts):
    return {p for p in pts if not any(dom(z, p) for z in pts)}


def weights_to_try(pts):
    """足以覆盖全部非负权重情形的有限权重表：全部两两并列的斜率、相邻斜率之间各取一点、两端与只计一侧。"""
    crit = {Fr(0)}
    for p, q in combinations(pts, 2):
        if p[0] != q[0]:
            r = Fr(q[1] - p[1], q[0] - p[0])
            if r > 0:
                crit.add(r)
    crit = sorted(crit)
    ws = set(crit)
    for u, v in zip(crit, crit[1:]):
        ws.add((u + v) / 2)
    ws.add(crit[-1] + 1)
    return [(w, Fr(1)) for w in sorted(ws)] + [(Fr(1), Fr(0))]


NEG_WFP = [(Fr(a), Fr(b)) for a in (-5, -3, -2, -1, Fr(-1, 2), Fr(-1, 3)) for b in (0, Fr(1, 3), Fr(1, 2), 1, 2, 3, 5)]


def check_set(pts, npos):
    """对一个点集核对定理 1、推论 1、定理 2、定理 3、以及“池内 L 最小者在前沿上”。返回各项违例数。"""
    bad = [0, 0, 0, 0, 0, 0, 0]
    hull = envelope(pts)
    verts = set(hull)
    front = frontier_of(pts)
    unsupported = {p for p in front if env_at(hull, p[0]) > p[1]}
    # 定理 1
    for wfp, wfn in weights_to_try(pts):
        vals = {p: wfp * p[0] + wfn * (npos - p[1]) for p in pts}
        m = min(vals.values())
        argmin = {p for p, v in vals.items() if v == m}
        if not (argmin & verts):
            bad[0] += 1
        if argmin & unsupported:
            bad[1] += 1
    # 定理 1 的陈述里 w_FP>=0 这一条在证明中没有用到：w_FP<0、w_FN>=0 时两条结论照样成立
    for wfp, wfn in NEG_WFP:
        vals = {p: wfp * p[0] + wfn * (npos - p[1]) for p in pts}
        m = min(vals.values())
        argmin = {p for p, v in vals.items() if v == m}
        if not (argmin & verts) or (argmin & unsupported):
            bad[6] += 1
    # 推论 1
    f1v = {p: Fr(2 * p[1], p[1] + p[0] + npos) for p in pts}
    m = max(f1v.values())
    argmax = {p for p, v in f1v.items() if v == m}
    if not (argmax & verts) or (argmax & unsupported):
        bad[2] += 1
    # 定理 2
    sols = set()
    for c in range(0, npos + 1):
        feas = [p for p in pts if p[1] >= c]
        if feas:
            sols.add(min(feas, key=lambda p: (p[0], -p[1])))
    if sols != front:
        bad[3] += 1
    # 定理 3：d* 等于凸化问题的值，也等于 n_+ - max_{f<=phi} 包络高度
    lo, hi = hull[0][0], hull[-1][0]
    progs = {i: (p[1], p[0], npos - p[1]) for i, p in enumerate(pts)}
    for phi2 in range(2 * lo, 2 * 6 + 1):          # phi 取 lo, lo+0.5, ..., 6
        phi = Fr(phi2, 2)
        pstar, (lam, d) = dual_fp_budget(progs, phi) if any(p[0] <= phi for p in pts) else (None, (None, None))
        # 凸化值：单点或两点混合
        conv = min(npos - p[1] for p in pts if p[0] <= phi)
        for p, q in combinations(pts, 2):
            a, b = (p, q) if p[0] < q[0] else (q, p)
            if a[0] < phi < b[0]:
                t = Fr(phi - a[0], b[0] - a[0])
                conv = min(conv, (npos - a[1]) + t * (a[1] - b[1]))
        top = max(env_at(hull, Fr(f2, 2)) for f2 in range(2 * lo, int(2 * min(phi, hi)) + 1))
        # 包络是折线，最大值在顶点或右端点 min(phi, hi) 处；半整数网格含全部顶点与该端点
        if d != conv or d != npos - top:
            bad[4] += 1
    # 门槛定池后池内 L 最小者都在前沿上（门槛取 TP>=3 与 TP>=2FP，代价 2:1）
    pool = [p for p in pts if p[1] >= 3 and p[1] >= 2 * p[0]]
    if pool:
        cost = {p: 2 * p[0] + (npos - p[1]) for p in pool}
        m = min(cost.values())
        if any(p not in front for p in pool if cost[p] == m):
            bad[5] += 1
    return bad


GRID = [(x, y) for x in range(0, 6) for y in range(0, 6)]
tot = [0] * 7
n_sets = 0
for k in (2, 3):
    for pts in combinations(GRID, k):
        res = check_set(list(pts), 5)
        tot = [u + v for u, v in zip(tot, res)]
        n_sets += 1
rng = random.Random(20260901)
for k in (4, 5, 6, 7):
    for _ in range(1500):
        pts = rng.sample(GRID, k)
        res = check_set(pts, 5 if k % 2 == 0 else 8)
        tot = [u + v for u, v in zip(tot, res)]
        n_sets += 1
print('R2 穷举与抽样核对（格点 FP,TP ∈ {0..5}；全部 2 点、3 点子集，另随机抽 4–7 点子集各 1500 个）')
print(f'  点集总数 {n_sets}；违例数：定理 1 第 1 条 {tot[0]}，定理 1 第 2 条 {tot[1]}，推论 1 {tot[2]}，'
      f'定理 2 {tot[3]}，定理 3（两种写法）{tot[4]}，池内 L 最小者在前沿上 {tot[5]}')
print(f'  定理 1 在 w_FP<0、w_FN>=0 的 {len(NEG_WFP)} 组权重下（两条结论合计）：违例 {tot[6]}')

print('=' * 72)
print('R3 定理 3 第二式的前提：包络在 [minFP, phi] 上不减')
pqr = {'P': (7, 0, 3), 'Q': (10, 3, 0), 'R': (6, 5, 4)}
pstar, (lam, d) = dual_fp_budget(pqr, 5)
hull3 = envelope([(fp, tp) for tp, fp, fn in pqr.values()])
print(f'  P(0,7) Q(3,10) R(5,6)，n_+=10，phi=5：p*={pstar}，d*={d}（λ={lam}）；包络顶点 {hull3}，'
      f'包络在 5 处高 {env_at(hull3, 5)}，10-6={10 - env_at(hull3, 5)} ≠ d*；10 - max_(f<=5) 包络 = {10 - max(env_at(hull3, f) for f in (0, 3, 5))}')

print('=' * 72)
print('R4 `choose` 的窗口：ε_w>0 时按 K 取，可能取到被支配的程序')


def pt(name, order, tp, fp, k):
    fn = 96 - tp
    return {'id': name, 'order': order, 'eligible': True, 'tp': tp, 'fp': fp, 'fn': fn,
            '_cost': 2 * fp + fn, 'complexity_bytes': k}


from decimal import Decimal
cands = [pt('U', 0, 82, 20, 5000), pt('Z', 1, 81, 20, 4900)]
for eps in (0, 1):
    sel = choose.select(cands, GOAL, Decimal(eps))
    print(f'  U=82/20（L={cands[0]["_cost"]}，K=5000）、Z=81/20（L={cands[1]["_cost"]}，K=4900），ε_w={eps}：状态 {sel["status"]}，'
          f'窗口 {[c["id"] for c in sel["window"]]}，选中 {sel["chosen"]["id"]}')
print('  Z 被 U 支配（TP 少 1，FP 相同），两者都满足双 80%：', choose.feasible_counts(82, 20, 14, GOAL), choose.feasible_counts(81, 20, 15, GOAL))

print('=' * 72)
print('R5 三种“价格”：门槛汇率、最优乘子、准入汇率')
print('  门槛汇率 p0/(1-p0) =', Fr(4, 5) / Fr(1, 5))
print('  最优乘子（凸化问题）：误报预算例 λ* = 36/25；双门槛例 μ* = 0，ν* = 7/18（见上文两节）')
STATES = {'可见集 P0': (38, 7, 96), '可见集 V8': (41, 8, 96), '可见集 V6': (49, 7, 96),
          '检查集 P0': (18, 4, 44), '检查集 V8': (22, 5, 44), '检查集 V6': (26, 5, 44)}
for name, (tp, fp, npos) in STATES.items():
    need = math.ceil(Fr(4, 5) * npos)
    m, F = need - tp, need // 4 - fp
    print(f'  {name} {tp}/{fp}：还差 m={m}，终点还容 F={F}；准入线 m/(m+F)={Fr(m, m + F)}={float(Fr(m, m + F)):.4f}；'
          f'准入汇率 m/F={Fr(m, F)}={float(Fr(m, F)):.3f}')

print('=' * 72)
print('R6 准入线随采用而变：采用 (a,b) 后准入线升高 当且仅当 a/(a+b) < m/(m+F)')
viol = cnt = 0
for m, F in product(range(1, 41), range(0, 21)):
    for a, b in product(range(0, m + 1), range(0, F + 1)):
        if a + b == 0 or (m - a) + (F - b) == 0:
            continue
        cnt += 1
        lam0, lam1 = Fr(m, m + F), Fr(m - a, (m - a) + (F - b))
        if (lam1 > lam0) != (Fr(a, a + b) < lam0):
            viol += 1
print(f'  穷举 m≤40、F≤20、0≤a≤m、0≤b≤F 共 {cnt} 组：违例 {viol}')
st = (41, 8)
for i, (a_, b_) in enumerate([(9, 3), (9, 3), (9, 3), (9, 2)], 1):
    m, F = 77 - st[0], 19 - st[1]
    print(f'  第 {i} 个分支前：{st[0]}/{st[1]}，m={m}，F={F}，准入线 {Fr(m, m + F)}={float(Fr(m, m + F)):.4f}；'
          f'分支 q={Fr(a_, a_ + b_)}={float(Fr(a_, a_ + b_)):.4f}')
    st = (st[0] + a_, st[1] + b_)
print('  检查集 V8 22/5 采用 6/2 后：28/7，m=8，F=2，准入线', Fr(8, 10))

print('=' * 72)
print('R7 3.7 节整数例：跌破之后靠边际精确率高于 0.8 的增量可以回到可行域')
for (tp, fp), add in (((77, 20), 3), ((83, 22), 5)):
    ntp = tp + add
    print(f'  {tp}/{fp} 再补 {add} 个不带误报的真正例 → {ntp}/{fp}：精确率 {Fr(ntp, ntp + fp)}={float(Fr(ntp, ntp + fp)):.4f}，'
          f'召回 {float(Fr(ntp, 96)):.4f}，双 80% = {choose.feasible_counts(ntp, fp, 96 - ntp, GOAL)}')
print('  77/20 只补 2 个：', float(Fr(79, 99)), '；83/22 只补 4 个：', float(Fr(87, 109)))

print('=' * 72)
print('R8 零散数字')
print('  G(A) = 0.625/0.8 =', Fr(5, 8) / Fr(4, 5), '=', float(Fr(5, 8) / Fr(4, 5)))
print(f'  检查集 V8 先去 k 个旧误报后的准入线：k=0 {float(Fr(14, 18)):.4f}，k=1 {float(Fr(14, 19)):.4f}，k=2 {float(Fr(14, 20)):.4f}；'
      f'两步各降 {100 * float(Fr(14, 18) - Fr(14, 19)):.2f}、{100 * float(Fr(14, 19) - Fr(14, 20)):.2f} 个百分点')
mix = Fr(17, 36)
print(f'  双门槛凸化解：B 的权重 {mix}，期望 TP {60 + 36 * mix}，期望 FP {float(25 * mix):.2f}，'
      f'按期望计数算的精确率 {float((60 + 36 * mix) / (60 + 36 * mix + 25 * mix)):.4f}')

print('=' * 72)
print('R9 盲测代价门在不同计价下的通过率（精确二项；检查集父版 P0：FN 26、TN 176；候选期望 +4 TP）')


def binom_pmf(n, p, k):
    return math.comb(n, k) * p ** k * (1 - p) ** (n - k)


def pass_rate(w, precision, fn=26, tn=176, etp=4.0):
    a = etp / fn
    b = etp * (1 - precision) / precision / tn
    tail = [sum(binom_pmf(fn, a, t) for t in range(k, fn + 1)) for k in range(fn + 2)]
    total = 0.0
    for f in range(tn + 1):
        need = math.ceil(w * f - 1e-12)
        total += binom_pmf(tn, b, f) * (tail[need] if need <= fn else 0.0)
    return total


for precision in (0.80, 0.90):
    print(f'  真实边际精确率 {precision:.2f}：' + '，'.join(
        f'{label} {pass_rate(w, precision):.3f}' for label, w in (('2:1', 2), ('3.6:1', 3.6), ('4:1', 4))))
print('  误报为 1、2、3 个时要求的真正例数：3.6:1 →', [math.ceil(3.6 * f) for f in (1, 2, 3)], '；4:1 →', [4 * f for f in (1, 2, 3)])

print('=' * 72)
print('R10 分数 G=min(精确率/0.8, 召回/0.8)：固定 FP 时随 TP 严格上升（规模例网格 FP 0..354，TP 0..96；TP=0 时记 G=0）')


def G_score(fp, tp, npos=96):
    if tp == 0:
        return Fr(0)
    return min(Fr(tp, tp + fp), Fr(tp, npos)) / Fr(4, 5)


bad_g = sum(1 for fp in range(0, 355) for tp in range(0, 96) if not G_score(fp, tp + 1) > G_score(fp, tp))
print('  违例数：', bad_g)

print('=' * 72)
print('R11 3.7 节整数例的改正数轨迹：可见集 P0（38/7/58）连加「3 TP / 1 FP」分支，直接调用 choose.corrections_to_goal')
walk = []
for k in range(0, 20):
    st = (38 + 3 * k, 7 + k, 58 - 3 * k)
    c = ctg(*st)
    walk.append((k, st, L(*st), c))
    print(f'  k={k:2d} {st[0]}/{st[1]}/{st[2]:2d} L={L(*st)} P={f4(prec(st[0], st[1]))} R={f4(rec(st[0], st[2]))} '
          f's={float(slack(st[0], st[1])):+.1f} 改正数={c["total"]}（+TP {c["true_positives_to_add"]}，-FP {c["false_positives_to_remove"]}）'
          f' 双80%={choose.feasible_counts(*st, GOAL)}')
ls = [w[2] for w in walk]
cs = [w[3]['total'] for w in walk]
print('  L 逐步严格下降：', all(a > b for a, b in zip(ls, ls[1:])), '；L 序列首尾', ls[0], ls[13], ls[-1])
print('  改正数序列：', cs)
print('  改正数最小值', min(cs), '出现在 k =', [k for k, c in enumerate(cs) if c == min(cs)],
      '；k<=13 时逐步不增：', all(a >= b for a, b in zip(cs[:14], cs[1:14])),
      '；k>=13 时逐步不减：', all(a <= b for a, b in zip(cs[13:], cs[14:])))
print('  全程是否进入过可行域：', any(choose.feasible_counts(*w[1], GOAL) for w in walk))

print('=' * 72)
print('R12 间隙为正 与 权重选不到约束最优 是两件事（3.5 节读法）')
ac = {'A': (7, 0, 3), 'C': (10, 3, 0)}
pstar, (lam, d) = dual_fp_budget(ac, 2)
print(f'  小世界去掉 B：A(0,7)、C(3,10)，n_+=10，phi=2：p*={pstar}，d*={d}（λ*={lam}），间隙 {pstar - d}；'
      f'J=w·FP+FN：A={3}，C=3w → w>1 时 A 唯一最小（w=2：A=3，C=6）')
# 穷举：FP、TP 各取 0..3 的 16 个格点的全部 65535 个非空子集，n_+=3，预算 phi 取 minFP..3 的整数
G4 = [(x, y) for x in range(4) for y in range(4)]
NP4 = 3
NMASK = 1 << 16
LOWIDX = {1 << i: i for i in range(16)}
CRIT12 = [0, 4, 6, 8, 12, 18, 24, 36]              # 12×{0,1/3,1/2,2/3,1,3/2,2,3}：格点两两连线的全部非负斜率
W12 = sorted(set(CRIT12) | {2, 5, 7, 10, 15, 21, 30, 48})   # 另加相邻斜率之间各一点与一个大权重


def subset_min(vals):
    """out[mask] = mask 所含格点上 vals 的最小值（None 视为不可行）。"""
    out = [None] * NMASK
    for mask in range(1, NMASK):
        low = mask & -mask
        v = vals[LOWIDX[low]]
        rest = mask ^ low
        if rest:
            r = out[rest]
            v = r if v is None else (v if r is None else min(v, r))
        out[mask] = v
    return out


jmin = {w: subset_min([12 * (NP4 - y) + w * x for x, y in G4]) for w in W12}
jmin_fp = subset_min([x for x, y in G4])            # 只计误报的权重 (1, 0)
hulls = [None] * NMASK
for mask in range(1, NMASK):
    hulls[mask] = envelope([G4[i] for i in range(16) if mask >> i & 1])


def selectable(mask, p):
    """p 是否是某组非负权重下加权和在该子集上的最小值点（并列也算）。"""
    x, y = p
    if x == jmin_fp[mask]:
        return True
    return any(12 * (NP4 - y) + w * x == jmin[w][mask] for w in W12)


cnt = dict(pairs=0, gap=0, gap_sel=0, bind=0, bind_unsup=0, bad_equiv=0, slack_gap_sup=0)
for phi in range(4):
    best = subset_min([((NP4 - y), x) if x <= phi else None for x, y in G4])   # (FN, FP) 字典序最小：并列取 FP 小者
    dmax = [None] * NMASK
    for lam12 in CRIT12:
        dl = subset_min([12 * (NP4 - y) + lam12 * (x - phi) for x, y in G4])
        for mask in range(1, NMASK):
            if dmax[mask] is None or dl[mask] > dmax[mask]:
                dmax[mask] = dl[mask]
    for mask in range(1, NMASK):
        if best[mask] is None:
            continue
        fn, fp = best[mask]
        hstar = (fp, NP4 - fn)
        gap = 12 * fn - dmax[mask]
        assert gap >= 0
        sup = env_at(hulls[mask], fp) == hstar[1]
        sel = selectable(mask, hstar)
        cnt['pairs'] += 1
        if gap > 0:
            cnt['gap'] += 1
            cnt['gap_sel'] += sel
        if fp == phi:
            cnt['bind'] += 1
            cnt['bind_unsup'] += (not sup)
            if (gap > 0) != (not sup):
                cnt['bad_equiv'] += 1
        elif gap > 0 and sup:
            cnt['slack_gap_sup'] += 1
print(f'  穷举（格点 FP,TP∈{{0..3}} 的全部 {NMASK - 1} 个候选集 × 整数预算）：(S,phi) 共 {cnt["pairs"]} 组；间隙为正 {cnt["gap"]} 组，'
      f'其中约束最优 h* 仍被某组非负权重选中的 {cnt["gap_sel"]} 组')
print(f'  h* 恰用满预算的 {cnt["bind"]} 组，其中 h* 不受支撑 {cnt["bind_unsup"]} 组；'
      f'「用满预算时 间隙为正 ⇔ h* 不受支撑」违例 {cnt["bad_equiv"]}；预算有富余、间隙为正而 h* 受支撑的 {cnt["slack_gap_sup"]} 组')

print('=' * 72)
print('R13 定理 1 的逆命题：受支撑的帕累托点总是某组非负权重下的最小值点（同一批 65535 个候选集的全部帕累托点）')
n_par = n_sup = bad_conv = bad_fwd = 0
for mask in range(1, NMASK):
    pts = [G4[i] for i in range(16) if mask >> i & 1]
    hull = hulls[mask]
    for p in frontier_of(pts):
        n_par += 1
        sup = env_at(hull, p[0]) == p[1]
        sel = selectable(mask, p)
        n_sup += sup
        if sup and not sel:
            bad_conv += 1
        if sel and not sup:
            bad_fwd += 1
print(f'  帕累托点 {n_par} 个，其中受支撑 {n_sup} 个；受支撑而选不中 {bad_conv}，选得中而不受支撑 {bad_fwd}')
# 逆命题证明里的权重：w_FN=1，w_FP 取该点左侧那段凸包的斜率（最左顶点取右侧斜率与 0 的较大者）
bad_slope = n_chk = 0
rng2 = random.Random(20260902)
for _ in range(4000):
    pts = rng2.sample(GRID, rng2.choice((3, 4, 5, 6, 7)))
    hull = envelope(pts)
    for p in frontier_of(pts):
        if env_at(hull, p[0]) != p[1]:
            continue
        left = [v for v in hull if v[0] < p[0]]
        right = [v for v in hull if v[0] > p[0]]
        if left:
            u = left[-1]
            sigma = Fr(p[1] - u[1], p[0] - u[0])
        elif right:
            v = right[0]
            sigma = max(Fr(0), Fr(v[1] - p[1], v[0] - p[0]))
        else:
            sigma = Fr(0)
        vals = {z: sigma * z[0] + (8 - z[1]) for z in pts}
        n_chk += 1
        if sigma < 0 or vals[p] != min(vals.values()):
            bad_slope += 1
print(f'  按证明构造权重（格点 0..5，随机 4000 个候选集的 {n_chk} 个受支撑帕累托点）：斜率为负或该点不是最小值点 {bad_slope} 例')

print('=' * 72)
print('R14 3.2 节的检验例：全部 8 个确定性检验，水平预算 0.15')
h0 = {'a': Fr(1, 10), 'b': Fr(1, 10), 'c': Fr(8, 10)}
h1 = {'a': Fr(5, 10), 'b': Fr(4, 10), 'c': Fr(1, 10)}
tests = {}
for r in range(4):
    for region in combinations('abc', r):
        tests[''.join(region) or '不拒绝'] = (sum(h0[o] for o in region), sum(h1[o] for o in region))
alpha = Fr(15, 100)
print('  （水平, 功效）：', {k: (str(v[0]), str(v[1])) for k, v in tests.items()})
feas_t = {k: v for k, v in tests.items() if v[0] <= alpha}
print('  水平不超过 0.15 的确定性检验：', {k: (str(v[0]), str(v[1])) for k, v in feas_t.items()})
p_np = min(1 - v[1] for v in feas_t.values())
lams = {Fr(0)}
for (la, pa), (lb, pb) in combinations(tests.values(), 2):
    if la != lb:
        r = Fr(pa - pb, la - lb)
        if r >= 0:
            lams.add(r)
d_np, lam_np = max((min((1 - pw) + lam * (lv - alpha) for lv, pw in tests.values()), lam) for lam in lams)
print(f'  最小化 1-功效：p*={p_np}（拒 a），d*={d_np}（λ*={lam_np}），间隙 {p_np - d_np}；随机化检验（拒 a、以 1/2 拒 b）'
      f'水平 {h0["a"] + h0["b"] / 2} 功效 {h1["a"] + h1["b"] / 2}，是「拒 a」与「拒 ab」的中点：'
      f'{(tests["a"][0] + tests["ab"][0]) / 2} / {(tests["a"][1] + tests["ab"][1]) / 2}')
cand_l = sorted(lams | {Fr(9, 2), Fr(7, 2), Fr(11, 2)})
sel_a = [lam for lam in cand_l
         if min((1 - pw) + lam * lv for lv, pw in tests.values()) == (1 - tests['a'][1]) + lam * tests['a'][0]]
print('  「拒 a」是 (1-功效)+λ·水平 的最小值点的 λ：候选', [str(x) for x in cand_l], '中选中的是', [str(x) for x in sel_a], '→ 区间 [4, 5]')
hull_np = envelope([(lv * 10, pw * 10) for lv, pw in tests.values()])
print('  （水平,功效）上凸包顶点（×10）：', [(int(x), int(y)) for x, y in hull_np])

print('=' * 72)
print('R15 一例也不判正时：TP>=4FP 形式上成立，引擎按门槛未达标处理（choose.py:125）')
print('  meets(0,0,96) =', choose.meets(0, 0, 96, GOAL), '；feasible_counts =', choose.feasible_counts(0, 0, 96, GOAL),
      '；0>=4*0 →', 0 >= 4 * 0, '；s =', slack(0, 0))

print('=' * 72)
print('R16 准入线何时高于 0.8：m-4F = (T mod 4) - 5s，其中 T=ceil(0.8 n_+)')
bad_id = n_id = 0
for npos in range(5, 121):
    T = -(-4 * npos // 5)
    for tp in range(0, T + 1):
        for fp in range(0, T // 4 + 1):
            m_, F_ = T - tp, T // 4 - fp
            if m_ + F_ == 0:
                continue
            n_id += 1
            five_s = tp - 4 * fp
            if m_ - 4 * F_ != T % 4 - five_s or (Fr(m_, m_ + F_) > Fr(4, 5)) != (five_s < T % 4):
                bad_id += 1
print(f'  n_+ 取 5..120 的全部状态 {n_id} 个：恒等式或「准入线>0.8 ⇔ 5s < T mod 4」违例 {bad_id}')
for name, (tp, fp, npos) in {'可见集 68/17': (68, 17, 96), '检查集 V8 22/5': (22, 5, 44), '检查集 28/7': (28, 7, 44)}.items():
    T = -(-4 * npos // 5)
    m_, F_ = T - tp, T // 4 - fp
    print(f'  {name}：T={T}（T mod 4 = {T % 4}），s={float(slack(tp, fp)):.1f}，m={m_}，F={F_}，准入线 {m_}/{m_ + F_} = {f4(Fr(m_, m_ + F_))}')
