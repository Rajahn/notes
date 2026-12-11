"""第 10 章数字的核对脚本（python3 -B 运行；只读 import 仓库纯函数，不写仓库）。

各节编号与正文对应：S1 工程困境 / S2 小世界 A / S3 小世界 B / S4 小世界 C /
S5 定理 1 / S6 定理 2 / S7 误报预算与内生预算 / S8 惰性守卫例 / S9 练习 2、3 /
S10 统计余量（二项下界）/ S11 余量账与留一缺口 / S12 练习补充数字 /
S13 统计余量（3.6 节的精确概率与选择效应）/
S14 二审补充：带父版的推论 1 反例、定理 4 第 4 条的量词、两种贪心、
    choose 与 combine 的边界行为、ablate 标记的可达性。
"""
import itertools
import math
import sys
import tempfile
from decimal import Decimal
from fractions import Fraction as Fr
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(__import__('pathlib').Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')) / 'cli' / 'iteration'))
import ablate            # noqa: E402
import choose            # noqa: E402
import combine           # noqa: E402
import dossier           # noqa: E402
from objective import Objective, classify  # noqa: E402

OBJ = Objective({'output': 'verdict', 'positive': ['yes'],
                 'costs': {'false_positive': 2, 'false_negative': 1}})


def h(title):
    print('\n======== %s ========' % title)


def row(cid, positive, predicted, status='resolved'):
    case = {'case': cid, 'expected': {'verdict': 'yes' if positive else 'no'}}
    pred = {'status': status, 'value': 'yes' if predicted else 'no'} if status == 'resolved' else {'status': status}
    return classify(case, pred, OBJ)


def L_of(rows):
    return sum(Decimal(r['cost']) for r in rows)


# ---------------------------------------------------------------- S1
h('S1 工程困境：dossier 默认 margin 与 choose.price')
goal = choose.parse_goal('precision>=0.8,recall>=0.8')
fp_w, fn_w = Decimal(2), Decimal(1)
margin = max(float(goal['precision']['value'] if isinstance(goal['precision'], dict) else goal['precision']),
             min(.85, float(fp_w / (fp_w + fn_w) + Decimal('.10'))))
print('  margin = max(0.8, min(0.85, 2/3+0.10=%.4f)) = %.4f' % (float(fp_w / (fp_w + fn_w) + Decimal('.10')), margin))
for name, (tp, fp, fn) in {'check P0': (18, 4, 26), 'check V8': (22, 5, 22), 'check V6': (26, 5, 18),
                           'visible P0': (38, 7, 58), 'visible V8': (41, 8, 55)}.items():
    pr = choose.price({'tp': tp, 'fp': fp, 'fn': fn, 'cost': 2 * fp + fn}, goal)
    print('  %-10s %d/%d/%d: false_positives_allowed=%s, tp_per_fp=%s, required=%s, s=0.2TP-0.8FP=%.1f'
          % (name, tp, fp, fn, pr['false_positives_allowed'], pr['true_positives_per_false_positive'],
             pr['true_positives_required'], 0.2 * tp - 0.8 * fp))


# ---------------------------------------------------------------- helpers for module worlds
def union(M, names):
    t = set().union(*[M[n][0] for n in names]) if names else set()
    f = set().union(*[M[n][1] for n in names]) if names else set()
    return t, f


def prec(tp, fp):
    return tp / (tp + fp) if tp + fp else float('nan')


# ---------------------------------------------------------------- S2
h('S2 小世界 A')
A = {'A': ({'t1', 't2', 't3', 't4'}, {'fA'}), 'B': ({'t1', 't2', 't3', 't4'}, {'fB'})}
t, f = union(A, ['A', 'B'])
print('  A 4/5=%.3f B 4/5=%.3f 并集 %d/%d=%.4f' % (0.8, 0.8, len(t), len(f), prec(len(t), len(f))))
# 真实量级：P0 visible 38/7；C1、C2 各命中 20 个正例（其中 12 个 P0 已判正，8 个新增），C1 新增 2 FP，C2 新增 3 FP
P0T = {'p%d' % i for i in range(38)}
P0F = {'q%d' % i for i in range(7)}
C1 = ({'p%d' % i for i in range(12)} | {'n%d' % i for i in range(8)}, {'g1', 'g2'})
C2 = ({'p%d' % i for i in range(12)} | {'n%d' % i for i in range(8)}, {'h1', 'h2', 'h3'})
print('  C1 单独 %d/%d=%.4f ; C2 单独 %d/%d=%.4f' % (20, 2, prec(20, 2), 20, 3, prec(20, 3)))
print('  C1 相对 P0 增量 +%d/+%d=%.4f ; C2 相对 P0 增量 +%d/+%d=%.4f' % (
    len(C1[0] - P0T), len(C1[1] - P0F), prec(len(C1[0] - P0T), len(C1[1] - P0F)),
    len(C2[0] - P0T), len(C2[1] - P0F), prec(len(C2[0] - P0T), len(C2[1] - P0F))))
for label, sets in (('P0+C1', [C1]), ('P0+C2', [C2]), ('P0+C1+C2', [C1, C2])):
    T = P0T.union(*[s[0] for s in sets]); F = P0F.union(*[s[1] for s in sets])
    print('  %s = %d/%d = %.4f' % (label, len(T), len(F), prec(len(T), len(F))))
T1 = P0T | C1[0]; F1 = P0F | C1[1]
print('  C2 相对 P0+C1 的增量 +%d/+%d' % (len(C2[0] - T1), len(C2[1] - F1)))


def dossier_classes(champ_pos, champ_fp, modules, npos, nneg, complete=None, groups=None):
    """用仓库 dossier.incremental_modules 给模块分类。modules: name -> (tp 集, fp 集)，都是冠军判负的案例。"""
    pos = ['P%d' % i for i in range(npos)]
    neg = ['N%d' % i for i in range(nneg)]
    groups = groups or {}
    baseline = {}
    for c in pos:
        baseline[c] = dict(row(c, True, c in champ_pos), group=groups.get(c, c))
    for c in neg:
        baseline[c] = dict(row(c, False, c in champ_fp), group=groups.get(c, c))
    points = [{'id': 'champion'}]
    for k, (name, (tp, fp)) in enumerate(modules.items(), 1):
        hits = tp | fp
        rows = [dict(baseline[c], predicted_positive=baseline[c]['predicted_positive'] or c in hits) for c in baseline]
        points.append({'id': name, 'name': name, '_rows': rows, 'complete': (complete or {}).get(name, True),
                       'exclusions': [], 'complexity_bytes': 100 + k, 'order': k})
    out = dossier.incremental_modules(points, baseline, (fp_w, fn_w), margin, 3)
    return {m['feature']: (m['classification'], len(m['added_tp_cases']), len(m['added_fp_cases']),
                           round(m['marginal_precision'], 4), m['added_tp_groups']) for m in out}


# 小世界 A 与 C1/C2 放进一个有 96 正 / 354 负的 visible 人口，冠军 P0 38/7
champ_pos = {'P%d' % i for i in range(38)}
champ_fp = {'N%d' % i for i in range(7)}
mods = {'A': ({'P40', 'P41', 'P42', 'P43'}, {'N100'}), 'B': ({'P40', 'P41', 'P42', 'P43'}, {'N101'}),
        'C1': ({'P%d' % i for i in range(50, 58)}, {'N110', 'N111'}),
        'C2': ({'P%d' % i for i in range(50, 58)}, {'N120', 'N121', 'N122'})}
print('  dossier 分类（相对冠军 P0，margin 0.8，min-support 3）:', dossier_classes(champ_pos, champ_fp, mods, 96, 354))


# ---------------------------------------------------------------- S3
h('S3 小世界 B')
T = lambda a, b: {'t%d' % i for i in range(a, b + 1)}
MB = {'M1': (T(1, 8), {'a'}), 'M2': (T(1, 6) | {'t9'}, {'b'}), 'M3': (T(10, 15), {'c', 'd'}),
      'M4': (T(16, 21), {'c', 'd'}), 'M5': (T(22, 24), {'e'})}
for n, (tt, ff) in MB.items():
    print('  %s 单独 %d/%d = %.4f' % (n, len(tt), len(ff), prec(len(tt), len(ff))))
order = sorted(MB, key=lambda n: -prec(len(MB[n][0]), len(MB[n][1])))
chosen, spent = [], 0
for n in order:
    if spent + len(MB[n][1]) <= 4:
        chosen.append(n); spent += len(MB[n][1])
        print('    单独口径：选 %s，花 %d，累计 %d' % (n, len(MB[n][1]), spent))
    else:
        print('    单独口径：%s 需 %d，超出预算，跳过' % (n, len(MB[n][1])))
tt, ff = union(MB, chosen)
print('  单独口径结果 %s 并集 %d/%d = %.4f' % (chosen, len(tt), len(ff), prec(len(tt), len(ff))))
chosen = []
while True:
    ct, cf = union(MB, chosen)
    best = None
    for n in MB:
        if n in chosen:
            continue
        nt, nf = union(MB, chosen + [n])
        dt, df = len(nt) - len(ct), len(nf) - len(cf)
        if len(nf) > 4 or dt == 0:
            continue
        key = (dt / df if df else float('inf'), dt)
        if best is None or key > best[0]:
            best = (key, n, dt, df)
    if best is None:
        break
    chosen.append(best[1])
    print('    增量口径：选 %s，增量 +%d/+%d，累计 FP %d' % (best[1], best[2], best[3], len(union(MB, chosen)[1])))
tt, ff = union(MB, chosen)
print('  增量口径结果 %s 并集 %d/%d = %.4f' % (chosen, len(tt), len(ff), prec(len(tt), len(ff))))
subsets = [s for r in range(1, 6) for s in itertools.combinations(MB, r)]
feas = [s for s in subsets if len(union(MB, s)[1]) <= 4]
bestTP = max(len(union(MB, s)[0]) for s in feas)
print('  穷举：非空子集 %d 个，FP<=4 的 %d 个，最优 TP=%d，最优解 %s' % (
    len(subsets), len(feas), bestTP, [s for s in feas if len(union(MB, s)[0]) == bestTP]))
for s in [('M1', 'M2', 'M3', 'M4'), ('M2', 'M3', 'M4', 'M5'), tuple(MB)]:
    a, b = union(MB, s)
    print('    %s: %d/%d' % (s, len(a), len(b)))
print('  M2 相对 M1 增量 +%d/+%d ; M4 相对 M3 增量 +%d/+%d' % (
    len(MB['M2'][0] - MB['M1'][0]), len(MB['M2'][1] - MB['M1'][1]),
    len(MB['M4'][0] - MB['M3'][0]), len(MB['M4'][1] - MB['M3'][1])))
# combine.best_union 在小世界 B 上：24 个正例 + 5 个负例
cases = sorted(T(1, 24), key=lambda c: int(c[1:])) + ['a', 'b', 'c', 'd', 'e']
idx = {c: i for i, c in enumerate(cases)}
masks = [sum(1 << idx[c] for c in MB[n][0] | MB[n][1]) for n in MB]
positives = sum(1 << idx[c] for c in T(1, 24))
scope = (1 << len(cases)) - 1
for floor in (15 / 24, 20 / 24, 23 / 24):
    pick = combine.best_union(masks, positives, scope, floor)
    a, b = union(MB, [list(MB)[i] for i in pick])
    print('  combine.best_union 召回下限 %.4f → %s : %d/%d = %.4f' % (
        floor, [list(MB)[i] for i in pick], len(a), len(b), prec(len(a), len(b))))


# ---------------------------------------------------------------- S4
h('S4 小世界 C：用仓库 ablate.difference 与 write_reports 核对留一与标记')


def ablate_world(units, positives_all, negatives_all, outdir):
    """units: name -> 命中集合；程序 = 各单元的 or。返回 ablate 行与 write_reports 的备注。"""
    hit_all = set().union(*units.values())
    base_rows = [row(c, True, c in hit_all) for c in positives_all] + [row(c, False, c in hit_all) for c in negatives_all]
    baseline = {r['case']: r for r in base_rows}
    results = []
    for name in units:
        rest = set().union(*[u for k, u in units.items() if k != name])
        after = [row(c, True, c in rest) for c in positives_all] + [row(c, False, c in rest) for c in negatives_all]
        unit = ablate.Unit(name, 'branch', name, ('x',), False)
        results.append(ablate.difference(unit, baseline, after, {}))
    results.sort(key=ablate.rank_key)
    report = {'units': results}
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    ablate.write_reports(out, report)
    md = (out / 'ablation.md').read_text(encoding='utf-8').splitlines()[2:]
    return L_of(base_rows), results, md


def shapley_perm(units, w):
    names = list(units)
    v = lambda S: sum(w(c) for c in set().union(*[units[n] for n in S])) if S else 0
    phi = {n: Fr(0) for n in names}
    perms = list(itertools.permutations(names))
    for p in perms:
        seen = []
        for n in p:
            phi[n] += Fr(v(seen + [n]) - v(seen))
            seen.append(n)
    return {n: phi[n] / len(perms) for n in names}, v(names)


def shapley_closed(units, w):
    mult = {}
    for u in units.values():
        for c in u:
            mult[c] = mult.get(c, 0) + 1
    return {n: sum(Fr(w(c), mult[c]) for c in u) for n, u in units.items()}


w = lambda c: 1 if c.startswith('t') else -2
tmp = Path(tempfile.mkdtemp(prefix='ch10_ablate_'))
ex1 = {'A': T(1, 6) | {'fA'}, 'B': T(1, 6) | {'fB'}}
L0, res, md = ablate_world(ex1, sorted(T(1, 7)), ['fA', 'fB'], tmp / 'ex1')
print('  例1 L(全)=%s' % L0)
for r in res:
    print('    %s lost_tp=%d removed_fp=%d ΔL=%s mp=%s' % (r['unit'], r['lost_tp'], r['removed_fp'], r['net_cost_delta'], r['marginal_precision']))
print('    ablation.md 备注列:', [line.split('|')[-2].strip() for line in md])
both = [row(c, True, False) for c in sorted(T(1, 7))] + [row(c, False, False) for c in ('fA', 'fB')]
print('    两个都删 L=%s' % L_of(both))
print('    Shapley 枚举', shapley_perm(ex1, w), ' 闭式', shapley_closed(ex1, w))
ex2 = {'A': {'t1', 't2', 'f1', 'f2'}, 'B': {'t3', 't4', 'f1', 'f2'}}
L0, res, md = ablate_world(ex2, ['t1', 't2', 't3', 't4'], ['f1', 'f2'], tmp / 'ex2')
print('  例2 L(全)=%s 并集 4/6=%.4f' % (L0, 4 / 6))
for r in res:
    print('    %s lost_tp=%d removed_fp=%d ΔL=%s mp=%s' % (r['unit'], r['lost_tp'], r['removed_fp'], r['net_cost_delta'], r['marginal_precision']))
print('    ablation.md 备注列:', [line.split('|')[-2].strip() for line in md])
print('    Shapley 枚举', shapley_perm(ex2, w), ' 闭式', shapley_closed(ex2, w))
# 例2 若程序里另有一个更大的分支 C（6 个私有 TP），A、B 不再是 ΔL 最大者
ex2c = dict(ex2, C=T(11, 16))
L0, res, md = ablate_world(ex2c, ['t1', 't2', 't3', 't4'] + sorted(T(11, 16)), ['f1', 'f2'], tmp / 'ex2c')
print('  例2+C 备注列:', [(line.split('|')[1].strip(), line.split('|')[-2].strip()) for line in md])
# dossier.baseline_targets 的判据（dossier.py 第 324 行）：removed_fp>=2 且 (mp<margin 或 ΔL<=0)。
# baseline_targets 本身要经执行服务重放程序；这里把同一判据用在 ablate.difference 的结果上。
for nm, ex, P_, N_ in (('例1', ex1, sorted(T(1, 7)), ['fA', 'fB']), ('例2', ex2, ['t1', 't2', 't3', 't4'], ['f1', 'f2'])):
    _, rs, _ = ablate_world(ex, P_, N_, tmp / ('purify_' + nm))
    print('  %s 进提纯清单? %s' % (nm, [(r['unit'], 'removed_fp=%d' % r['removed_fp'],
                                       r['removed_fp'] >= 2 and (r['marginal_precision'] < margin
                                                                 or Decimal(r['net_cost_delta']) <= 0)) for r in rs]))


# ---------------------------------------------------------------- S5
h('S5 定理 1：并集精确率恒等式')
tp, fp = 38, 7
for a, b in ((4, 1), (8, 2), (12, 3)):
    tp += a; fp += b
    print('  + %d/%d → %d/%d = %.4f' % (a, b, tp, fp, prec(tp, fp)))
# 加权平均形式核对
inc = [(38, 7), (4, 1), (8, 2), (12, 3)]
N = sum(a + b for a, b in inc)
avg = sum(Fr(a + b, N) * Fr(a, a + b) for a, b in inc)
print('  加权平均 Σ(n_k/N)(a_k/n_k) = %s = %.4f' % (avg, float(avg)))
# 余量 s 的可加形式：s = 0.2TP - 0.8FP；各步 Δs = 0.2a - 0.8b
s0 = Fr(2, 10) * 38 - Fr(8, 10) * 7
print('  s(P0)=%s ; 三步 Δs = %s' % (float(s0), [float(Fr(2, 10) * a - Fr(8, 10) * b) for a, b in inc[1:]]))
# L5 反例：B1、B2 各 4 私有 TP、1 私有 FP，另共享 5 个负例
UB = {'B1': {'t1', 't2', 't3', 't4', 'u1', 's1', 's2', 's3', 's4', 's5'},
      'B2': {'t5', 't6', 't7', 't8', 'u2', 's1', 's2', 's3', 's4', 's5'}}
L0, res, md = ablate_world(UB, sorted(T(1, 8)), ['u1', 'u2', 's1', 's2', 's3', 's4', 's5'], tmp / 'b1b2')
for r in res:
    print('  %s lost_tp=%d removed_fp=%d mp=%.2f ΔL=%s' % (r['unit'], r['lost_tp'], r['removed_fp'], r['marginal_precision'], r['net_cost_delta']))
print('  并集 8/7 = %.4f ; 备注 %s' % (8 / 15, [line.split('|')[-2].strip() for line in md]))
print('  B1/B2 各自单独 4+? : 各 4 TP / 6 FP = %.4f' % (4 / 10))


# ---------------------------------------------------------------- S6
h('S6 定理 2：精确率不单调、不次模、不超模')
U = {'m1': (set(), {'n1'}), 'm2': ({'p1'}, set()), 'x': ({'p2'}, set())}


def P(S):
    a, b = union(U, S)
    return Fr(len(a), len(a) + len(b)) if a or b else None


print('  prec{m2}=%s prec{m2,x}=%s prec{m1,m2}=%s prec{m1,m2,x}=%s prec{m1}=%s prec{m1,x}=%s' % (
    P(['m2']), P(['m2', 'x']), P(['m1', 'm2']), P(['m1', 'm2', 'x']), P(['m1']), P(['m1', 'x'])))
print('  x 在 {m2} 上增益 %s，在 {m1,m2} 上 %s；在 {m1} 上 %s' % (
    P(['m2', 'x']) - P(['m2']), P(['m1', 'm2', 'x']) - P(['m1', 'm2']), P(['m1', 'x']) - P(['m1'])))
# TP、FP 覆盖函数次模性：小世界 B 全部 (S⊆T, x) 检查
viol = 0; checks = 0
names = list(MB)
for r in range(0, 5):
    for S in itertools.combinations(names, r):
        for r2 in range(len(S), 5):
            for Tt in itertools.combinations(names, r2):
                if not set(S) <= set(Tt):
                    continue
                for x in names:
                    if x in Tt:
                        continue
                    for k in (0, 1):
                        gS = len(union(MB, list(S) + [x])[k]) - len(union(MB, S)[k])
                        gT = len(union(MB, list(Tt) + [x])[k]) - len(union(MB, Tt)[k])
                        checks += 1
                        viol += gS < gT
print('  小世界 B 上 TP、FP 覆盖函数次模性检查 %d 组，违例 %d' % (checks, viol))


# ---------------------------------------------------------------- S7
h('S7 误报预算下的贪心反例与内生预算')
AB = {'A': (3, 1), 'B': (10, 4)}
print('  A 3/1=%.4f B 10/4=%.4f ; 预算 4：性价比贪心先 A(3/1=3.0 vs 10/4=2.5)，剩 3 放不下 B → +3 ; 最优 B → +10' % (0.75, 10 / 14))
for base_name, (bt, bf) in (('check P0', (18, 4)), ('visible P0', (38, 7))):
    out = []
    for S in (('A',), ('B',), ('A', 'B')):
        tt = bt + sum(AB[n][0] for n in S); ff = bf + sum(AB[n][1] for n in S)
        out.append('%s→%d/%d=%.4f%s' % ('+'.join(S), tt, ff, prec(tt, ff), '' if tt >= 4 * ff else '✗'))
    print('  %s(%d/%d，allowed=%d)：%s' % (base_name, bt, bf, bt // 4 - bf, ' ; '.join(out)))
print('  2^16 = %d' % 2 ** 16)


# ---------------------------------------------------------------- S8
h('S8 惰性守卫：遮蔽上游特征后无回执（报告 02 的 3.2 节的结构；手工构造遮蔽后的逐案结果，交给仓库 ablate.difference 计数）')
pos = ['P%d' % i for i in range(96)]
neg = ['N%d' % i for i in range(354)]
p0_tp = set(pos[:38]); p0_fp = set(neg[:7])
base_rows = [row(c, True, c in p0_tp) for c in pos] + [row(c, False, c in p0_fp) for c in neg]
baseline = {r['case']: r for r in base_rows}
after = [row(c, True, False, 'incomplete') if c in p0_tp else row(c, True, False) for c in pos] + \
        [row(c, False, False, 'incomplete') if c in p0_fp else row(c, False, False) for c in neg]
d = ablate.difference(ablate.Unit('features.p0', 'feature', 'p0', ('x',), False), baseline, after, {})
print('  lost_tp=%d removed_fp=%d mp=%s technical_delta=%d ΔL=%s' % (
    d['lost_tp'], d['removed_fp'], d['marginal_precision'], d['technical_delta'], d['net_cost_delta']))
# 真实的遮蔽反事实取决于这 45 案上从未读过的 Tier-1 读数：正例上 Tier-1 不中才丢，负例上 Tier-1 不中才去掉误报
print('  真实 ΔL 的可能范围 [%d, %d]：Tier-1 在 38 个正例上全中、7 个负例上全不中时取下端，反之取上端；'
      'Tier-1 全不中时为 %d（纯 or 下定理 4 第 1 条给出的值）' % (0 - 2 * 7, 38 - 0, 38 - 2 * 7))


# ---------------------------------------------------------------- S9
h('S9 练习 L2、L3 复核')


def loo_and_shapley(M, title):
    names = list(M)
    units = {n: M[n][0] | M[n][1] for n in names}
    phi = shapley_closed(units, lambda c: 1 if c.startswith('t') else -2)
    phi_p, vall = shapley_perm(units, lambda c: 1 if c.startswith('t') else -2)
    loo = {}
    for n in names:
        rest = [m for m in names if m != n]
        vr = sum(1 if c.startswith('t') else -2 for c in set().union(*[units[m] for m in rest]))
        loo[n] = vall - vr
    print('  %s: v(全)=%d 留一=%s(合计 %d) Shapley=%s(合计 %s) 枚举一致=%s' % (
        title, vall, loo, sum(loo.values()), {k: str(v) for k, v in phi.items()}, sum(phi.values()), phi == phi_p))


L2 = {'N1': (T(1, 6), {'f1'}), 'N2': (T(4, 9), {'f2'}), 'N3': (T(10, 13), {'f1'}), 'N4': (T(14, 16), {'f3'})}
loo_and_shapley(L2, 'L2')
L3 = {'G1': (T(1, 9), {'fa'}), 'G2': (T(4, 9) | T(10, 11), {'fb'}), 'G3': (T(12, 16), {'fa'}), 'G4': (T(17, 20), {'fd'})}
loo_and_shapley(L3, 'L3')
# L2 中 N2 相对 N1 的增量与 N3 相对 N1
print('  L2: N2 相对 N1 +%d/+%d ; N3 相对 N1 +%d/+%d' % (
    len(L2['N2'][0] - L2['N1'][0]), len(L2['N2'][1] - L2['N1'][1]), len(L2['N3'][0] - L2['N1'][0]), len(L2['N3'][1] - L2['N1'][1])))
# L2 预算 1/2/3 的精确最优（全部解）
for B in (1, 2, 3):
    sols = [s for r in range(0, 5) for s in itertools.combinations(L2, r) if len(union(L2, s)[1]) <= B]
    best = max(len(union(L2, s)[0]) for s in sols)
    print('  L2 预算 %d: 最优 TP=%d 解=%s' % (B, best, [s for s in sols if len(union(L2, s)[0]) == best]))
# L3：用仓库 dossier.incremental_modules 分类（V8 visible 41/8，96 正/354 负）
champ_pos = {'P%d' % i for i in range(41)}
champ_fp = {'N%d' % i for i in range(8)}
mapP = lambda S: {'P%d' % (40 + int(c[1:])) for c in S}           # t1 → P41 …
mods = {'G1': (mapP(T(1, 9)), {'N100'}), 'G2': (mapP(T(4, 9) | T(10, 11)), {'N101'}),
        'G3': (mapP(T(12, 16)), {'N100'}), 'G4': (mapP(T(17, 20)), {'N103'}),
        'G5': (mapP(T(21, 22)), set()), 'G6': (mapP(T(23, 28)), {'N104', 'N105', 'N106'})}
print('  L3 dossier 分类（G5 不完整）:', dossier_classes(champ_pos, champ_fp, mods, 96, 354, complete={'G5': False}))
print('  L3 dossier 分类（G5 闭环后完整、仍 2 组）:', dossier_classes(champ_pos, champ_fp, {'G5': mods['G5']}, 96, 354))
# L3：合并后冠军 V8+G1..G4 的留一标记（用仓库 write_reports）
pos = ['P%d' % i for i in range(96)]
neg = ['N%d' % i for i in range(354)]
units = {'v8': champ_pos | champ_fp}
units.update({k: mods[k][0] | mods[k][1] for k in ('G1', 'G2', 'G3', 'G4')})
L0, res, md = ablate_world(units, pos, neg, tmp / 'l3')
print('  合并冠军 L=%s' % L0)
for line in md:
    cells = [c.strip() for c in line.split('|')]
    print('    %s ΔL=%s lost_tp=%s removed_fp=%s mp=%s 备注=%s' % (cells[1], cells[3], cells[4], cells[5], cells[6], cells[10]))
# 冠军内部的单元若只剩 G1..G4（v8 单元除外）谁标“高贡献”：v8 自己 ΔL 最大
# L3：combine.best_union，把 V8 自己的判正当作一条整体分支（教学假设）


def combine_l3(pool_names, floors):
    allc = pos + neg
    idx = {c: i for i, c in enumerate(allc)}
    pool = {'V8': champ_pos | champ_fp}
    pool.update({k: (pm[k][0] | pm[k][1]) for k in pool_names})
    masks = [sum(1 << idx[c] for c in pool[k]) for k in pool]
    positives = sum(1 << idx[c] for c in pos)
    scope = (1 << len(allc)) - 1
    names = list(pool)
    for floor in floors:
        pick = combine.best_union(masks, positives, scope, floor, own=(0,))
        U_ = set().union(*[pool[names[i]] for i in pick])
        tp_ = len([c for c in U_ if c in set(pos)]); fp_ = len(U_) - tp_
        print('    召回下限 %.6f → %s : %d/%d 精确率 %.4f 召回 %.6f L=%d' % (
            floor, [names[i] for i in pick], tp_, fp_, prec(tp_, fp_), tp_ / 96, 2 * fp_ + 96 - tp_))


pm = dict(mods)
pm['G6p'] = (mapP(T(23, 28)), {'N104'})
print('  combine（池 = V8 + G1..G4）:')
combine_l3(['G1', 'G2', 'G3', 'G4'], (41 / 96, 59 / 96, 61 / 96))
print('  combine（池 = V8 + G1..G4 + G5(已闭环) + G6 原样）:')
combine_l3(['G1', 'G2', 'G3', 'G4', 'G5', 'G6'], (41 / 96, 61 / 96, 67 / 96))
print('  combine（池 = V8 + G1..G4 + G5(已闭环) + G6 提纯后 6/1）:')
combine_l3(['G1', 'G2', 'G3', 'G4', 'G5', 'G6p'], (41 / 96, 61 / 96, 67 / 96))


# ---------------------------------------------------------------- S10
h('S10 统计余量：单侧 95% Clopper–Pearson 下界')
from scipy import stats  # noqa: E402


def cp_lower(k, n, alpha=0.05):
    return 0.0 if k == 0 else stats.beta.ppf(alpha, k, n - k + 1)


for k, n in ((4, 5), (8, 10), (9, 10), (6, 7), (5, 6), (16, 20), (20, 23), (36, 45), (72, 90)):
    print('  %d/%d = %.4f → 95%% 下界 %.4f' % (k, n, k / n, cp_lower(k, n)))
for fpn in (0, 1, 2, 3):
    k = 1
    while cp_lower(k, k + fpn) < 0.8:
        k += 1
    print('  含 %d 个 FP 时，下界 ≥ 0.8 至少要 %d 个 TP（%d/%d = %.4f，下界 %.4f）' % (fpn, k, k, k + fpn, k / (k + fpn), cp_lower(k, k + fpn)))
print('  0.8^13=%.4f 0.8^14=%.4f' % (0.8 ** 13, 0.8 ** 14))
# 一个 4/5 的模块，若真实精确率 π，visible 上量到 ≥ 4/5 的概率（命中数固定 5）
for pi in (0.6, 0.7, 0.8):
    print('  真实 π=%.1f 的 5 命中模块，量到 ≥4/5 的概率 %.4f' % (pi, 1 - stats.binom.cdf(3, 5, pi)))


# ---------------------------------------------------------------- S11 补充：余量账与“留一合计 = v(全) − 多重命中权重和”
h('S11 余量账与留一缺口')
s = lambda tp, fp: Fr(2, 10) * tp - Fr(8, 10) * fp
for label, (tp_, fp_) in (('P0', (38, 7)), ('P0+C1', (46, 9)), ('P0+C2', (46, 10)), ('P0+C1+C2', (46, 12)),
                          ('V8', (41, 8)), ('V8+G1..G4', (61, 11)), ('V8+G1,G3,G4', (59, 10)),
                          ('+G5', (61, 10)), ('+G6 原样', (67, 13)), ('+G6 提纯', (67, 11))):
    print('  s(%s %d/%d) = %s' % (label, tp_, fp_, float(s(tp_, fp_))))
print('  C1 相对 P0: Δs=%s ; C2 相对 P0+C1: Δs=%s' % (float(s(8, 2)), float(s(0, 3))))


def gap(units):
    mult = {}
    for u in units.values():
        for c in u:
            mult[c] = mult.get(c, 0) + 1
    return sum((1 if c.startswith('t') else -2) for c, m in mult.items() if m >= 2)


for nm, M in (('例1', ex1), ('例2', ex2), ('B1B2', UB)):
    print('  %s 多重命中权重和 = %d' % (nm, gap(M)))
for nm, M in (('L2', L2), ('L3', L3)):
    print('  %s 多重命中权重和 = %d' % (nm, gap({k: v[0] | v[1] for k, v in M.items()})))


# ---------------------------------------------------------------- S12 练习补充数字
h('S12 练习 L1 / L2 / L3 补充')
# L1：a=4 个 TP、b=1 个 FP
tpov = {'A': {'t1', 't2', 't3', 't4', 'fA'}, 'B': {'t1', 't2', 't3', 't4', 'fB'}}
fpov = {'A': {'t1', 't2', 't3', 't4', 'f'}, 'B': {'t5', 't6', 't7', 't8', 'f'}}
for nm, M, P_, N_ in (('TP 重叠', tpov, ['t1', 't2', 't3', 't4'], ['fA', 'fB']),
                      ('FP 重叠', fpov, ['t%d' % i for i in range(1, 9)], ['f'])):
    L0, res, md = ablate_world(M, P_, N_, tmp / ('l1' + nm))
    allc = set().union(*M.values())
    tp_ = len([c for c in allc if c.startswith('t')]); fp_ = len(allc) - tp_
    print('  %s: 各自 4/5=0.8 ; 并集 %d/%d=%.4f ; 留一 %s ; 标记 %s ; Shapley %s' % (
        nm, tp_, fp_, prec(tp_, fp_), [(r['unit'], r['lost_tp'], r['removed_fp'], r['marginal_precision'], r['net_cost_delta']) for r in res],
        [line.split('|')[-2].strip() for line in md], {k: str(v) for k, v in shapley_closed(M, w).items()}))
    a_, b_ = M['A'], M['B'] - M['A']
    print('    依次加入 A→B：A +%d/+%d，B +%d/+%d' % (len([c for c in a_ if c.startswith('t')]), len([c for c in a_ if not c.startswith('t')]),
                                               len([c for c in b_ if c.startswith('t')]), len([c for c in b_ if not c.startswith('t')])))
# L2 全选后的计分
tp_, fp_ = 38 + 16, 7 + 3
print('  L2 全选: %d/%d/%d 精确率 %.4f 召回 %.4f L=%d（P0 L=%d）' % (tp_, fp_, 96 - tp_, prec(tp_, fp_), tp_ / 96, 2 * fp_ + 96 - tp_, 2 * 7 + 58))
for B in (1, 2, 3):
    order = sorted(L2, key=lambda n: -prec(len(L2[n][0]), len(L2[n][1])))
    ch, sp = [], 0
    for n in order:
        if sp + len(L2[n][1]) <= B:
            ch.append(n); sp += len(L2[n][1])
    a, b = union(L2, ch)
    print('  L2 单独口径 预算 %d: %s 记账花费 %d，真实并集 %d/%d' % (B, ch, sp, len(a), len(b)))
for k, n in ((18, 20), (26, 29), (20, 23), (6, 7)):
    print('  CP 95%% 下界 %d/%d = %.4f' % (k, n, cp_lower(k, n)))
print('  L3 visible 67/11: 召回 %.4f，达召回 0.8 需 TP≥%d，此时允许 FP≤%d' % (67 / 96, math.ceil(0.8 * 96), math.ceil(0.8 * 96) // 4))
print('  L3 G2 不并时 combine why: 加入 G2 精确率 %.4f → %.4f' % (prec(59, 10), prec(61, 11)))
vB = lambda S: len(union(MB, S)[0]) - 2 * len(union(MB, S)[1])
print('  v 非次模：v({M4})-v(∅)=%d ; v({M3,M4})-v({M3})=%d' % (vB(['M4']) - 0, vB(['M3', 'M4']) - vB(['M3'])))
print('  v 非超模：v({M2})-v(∅)=%d ; v({M1,M2})-v({M1})=%d' % (vB(['M2']) - 0, vB(['M1', 'M2']) - vB(['M1'])))
print('  M2 单独 +%d TP，M1 之后 +%d ; M4 单独 +%d FP，M3 之后 +%d' % (
    len(MB['M2'][0]), len(union(MB, ['M1', 'M2'])[0]) - len(union(MB, ['M1'])[0]),
    len(MB['M4'][1]), len(union(MB, ['M3', 'M4'])[1]) - len(union(MB, ['M3'])[1])))
print('  例1 删两个分支：按留一相加预测 L=%d，实际 L=7' % (5 - 2 - 2))
print('  L2 余量序列:', [float(s(tp_, fp_)) for tp_, fp_ in ((38, 7), (44, 8), (47, 9), (51, 9), (54, 10))])
print('  L1 平摊: TP 重叠 4*(1/2)-2=%s ; FP 重叠 4*1+(-2)/2=%s' % (Fr(4, 2) - 2, 4 + Fr(-2, 2)))



# ---------------------------------------------------------------- S13 统计余量（3.6 节）：精确概率
h('S13 统计余量（3.6 节）：泊松稀疏化下的精确概率与选择效应')
import numpy as np                 # noqa: E402
from scipy import signal           # noqa: E402


def pois_pmf(lam, kmax=200):
    p = [math.exp(-lam)]
    for k in range(1, kmax + 1):
        p.append(p[-1] * lam / k)
    return p


def merged_prob(lam_tp, lam_fp, base=(18, 4), npos=44, need=36):
    """新增 TP ~ Poisson(lam_tp)、新增 FP ~ Poisson(lam_fp)，相互独立；TP 封顶 npos。
    返回 (P(精确率 ≥ 0.8), P(召回 ≥ 0.8), P(双 80%))。精确率 ≥ 0.8 ⇔ TP ≥ 4·FP。"""
    px, cy = pois_pmf(lam_tp), list(itertools.accumulate(pois_pmf(lam_fp)))
    p_prec = p_rec = p_both = 0.0
    for x, a in enumerate(px):
        tp_ = min(base[0] + x, npos)
        ymax = tp_ // 4 - base[1]
        c = cy[ymax] if ymax >= 0 else 0.0
        p_prec += a * c
        if tp_ >= need:
            p_rec += a
            p_both += a * c
    return p_prec, p_rec, p_both


print('  父版：检查集上的 P0（18/4），并入 5 个互不重叠的模块；每模块期望新增 TP 为 e、真实精确率为 π。')
print('  泊松稀疏化：新增 TP ~ Poisson(5e)，新增 FP ~ Poisson(5e(1-π)/π)，二者独立；TP 封顶 44，召回过线要 TP ≥ 36。')
for e in (3.6, 4.5):
    for pi in (0.75, 0.80, 0.85, 0.90, 0.95):
        a, b, c = merged_prob(5 * e, 5 * e * (1 - pi) / pi)
        print('  e=%.1f π=%.2f: P(精确率)=%.5f P(召回)=%.5f P(双 80%%)=%.5f （前两列相乘 %.5f）' % (e, pi, a, b, c, a * b))
print('  报告 02 的 3.3 节口径（每模块检查集命中数均值 4.5，与 π 无关）：新增 TP ~ Poisson(22.5π)，FP ~ Poisson(22.5(1-π))')
for pi in (0.75, 0.80, 0.85, 0.90, 0.95):
    a, b, c = merged_prob(22.5 * pi, 22.5 * (1 - pi))
    print('  π=%.2f: P(精确率)=%.5f P(召回)=%.5f P(双 80%%)=%.5f' % (pi, a, b, c))
print('  π=0.80、每模块 e=3.6：并入模块数 k 与精确率一侧（每个模块对余量的期望贡献为 0，方差逐个累加）')
for k in range(1, 7):
    print('    k=%d: P(精确率)=%.5f' % (k, merged_prob(3.6 * k, 0.9 * k)[0]))
for pi in (0.85, 0.90):
    e = 3.6
    while merged_prob(5 * e, 5 * e * (1 - pi) / pi)[2] < 0.80 and e < 9:
        e = round(e + 0.01, 2)
    print('  π=%.2f：P(双 80%%) 首次 ≥ 0.80 时 e=%.2f，比恰好补齐多留 %.2f 个期望 TP（P=%.5f）' % (
        pi, e, 5 * e - 18, merged_prob(5 * e, 5 * e * (1 - pi) / pi)[2]))
print('  父版换成检查集上的 V8（22/5，余量同为 0.4；补齐只差 14 个 TP）：')
for e in (2.8, 3.6):
    for pi in (0.80, 0.90):
        a, b, c = merged_prob(5 * e, 5 * e * (1 - pi) / pi, base=(22, 5))
        print('    e=%.1f π=%.2f: P(精确率)=%.5f P(召回)=%.5f P(双 80%%)=%.5f' % (e, pi, a, b, c))


def true_level(lv, npos=44, nneg=180, need=36):
    """整个程序的真实精确率与真实召回都恰为 lv：TP ~ Bin(44, lv)，FP ~ Bin(180, f)，f = 44(1-lv)/180。"""
    f = npos * (1 - lv) / nneg
    pt = [math.comb(npos, k) * lv ** k * (1 - lv) ** (npos - k) for k in range(npos + 1)]
    cf = list(itertools.accumulate(math.comb(nneg, k) * f ** k * (1 - f) ** (nneg - k) for k in range(nneg + 1)))
    rec = prc = both = 0.0
    for tp_, a in enumerate(pt):
        if tp_ == 0:
            continue                                   # 精确率无定义，不计达标
        c = cf[tp_ // 4]
        prc += a * c
        if tp_ >= need:
            rec += a
            both += a * c
    return rec, prc, both


for lv in (0.80, 0.85, 0.88, 0.90):
    print('  真值恰为 %.2f/%.2f 的整个程序：P(召回)=%.5f P(精确率)=%.5f P(两项)=%.5f' % ((lv, lv) + true_level(lv)))


def selection_exact(prior_mean, tv, k=10, lam_v=9.0, lam_b=4.5, base=(18, 4), nsel=5, hmax=60, amax=40, nodes=200):
    """报告 02 的 3.3 节的选择效应（sim/a3/e2_union_precision.py 的 Scenario B），按求积精确计算。
    候选 π ~ Beta(m·k, (1-m)·k)；可见集命中 h ~ Poisson(9)，其中正例 ~ Binomial(h, π)；
    入选当且仅当 正例 ≥ 3、正例 ≥ tv·h、正例 − 2·误报 > 0；取 5 个入选模块，检查集上各自命中 ~ Poisson(4.5)。"""
    x, wq = np.polynomial.legendre.leggauss(nodes)
    pi = 0.5 * (x + 1)
    wq = 0.5 * wq
    sel = np.zeros_like(pi)
    for hh in range(hmax + 1):
        ph = stats.poisson.pmf(hh, lam_v)
        for tp_ in range(hh + 1):
            if tp_ >= 3 and tp_ >= tv * hh and tp_ - 2 * (hh - tp_) > 0:
                sel += ph * stats.binom.pmf(tp_, hh, pi)
    g = stats.beta.pdf(pi, prior_mean * k, (1 - prior_mean) * k) * sel * wq
    g = g / g.sum()                                     # 入选者真实精确率的分布（求积权重已乘入）
    A = np.arange(amax + 1)[:, None]
    q = (stats.poisson.pmf(A, lam_b * pi[None, :]) * g[None, :]) @ stats.poisson.pmf(A, lam_b * (1 - pi[None, :])).T
    qn = q
    for _ in range(nsel - 1):
        qn = signal.convolve2d(qn, q)
    tpt = np.minimum(base[0] + np.arange(qn.shape[0])[:, None], 44)
    fpt = base[1] + np.arange(qn.shape[1])[None, :]
    ok = tpt >= 4 * fpt
    return float((g * pi).sum()), float(qn[ok].sum()), float(qn[ok & (tpt >= 36)].sum()), float(qn.sum())


print('  选择效应（先在可见集上按门槛挑、再到检查集上验；sim/a3/e2.out 的蒙特卡洛在括号里）：')
mc = {(0.6, 0.8): (0.729, 0.339, 0.201), (0.6, 1.0): (0.760, 0.451, 0.285),
      (0.7, 0.8): (0.791, 0.578, 0.379), (0.7, 1.0): (0.826, 0.718, 0.487)}
for (m_, tv_), (m1, m2, m3) in mc.items():
    mp_, pp_, pd_, mass = selection_exact(m_, Fr(tv_).limit_denominator(100))
    print('    先验均值 %.1f、可见集门槛 %.2f：入选者平均真实精确率 %.5f（%.3f）；P(精确率)=%.5f（%.3f）；'
          'P(双 80%%)=%.5f（%.3f）；概率质量 %.6f' % (m_, tv_, mp_, m1, pp_, m2, pd_, m3, mass))


# ---------------------------------------------------------------- S14 二审补充
h('S14 二审补充：带父版的推论 1 反例、定理 4 第 4 条的量词、两种贪心、choose/combine/ablate 的边界行为')
# (a) 推论 1 要有父版。A、B 相对冠军都是 +4/+1、共享 4 个正例；父版取检查集上的 P0（18/4，44 正 / 180 负）
cpos = {'P%d' % i for i in range(18)}
cfp = {'N%d' % i for i in range(4)}
modsA = {'A': ({'P20', 'P21', 'P22', 'P23'}, {'N100'}), 'B': ({'P20', 'P21', 'P22', 'P23'}, {'N101'})}
print('  (a) 检查集 P0（18/4）上 A、B 的 dossier 分类:', dossier_classes(cpos, cfp, modsA, 44, 180))
print('      合并后 22/6 = %.4f，余量 s = %s' % (prec(22, 6), float(s(22, 6))))
vpos = {'P%d' % i for i in range(38)}
vfp = {'N%d' % i for i in range(7)}
new12 = {'P%d' % i for i in range(50, 62)}
modsC = {"C1'": (new12, {'N110', 'N111', 'N112'}), "C2'": (new12, {'N120', 'N121', 'N122'})}
print("      可见集 P0（38/7）上 C1'、C2'（相对冠军各 +12/+3，新增正例相同）的 dossier 分类:",
      dossier_classes(vpos, vfp, modsC, 96, 354))
print('      合并后 50/13 = %.4f，余量 s = %s；只并一个 50/10 = %.4f' % (prec(50, 13), float(s(50, 13)), prec(50, 10)))
UBp = dict(UB, P0=T(101, 118) | {'q1', 'q2', 'q3', 'q4'})
L0, res, md = ablate_world(UBp, sorted(T(1, 8) | T(101, 118)),
                           ['u1', 'u2', 's1', 's2', 's3', 's4', 's5', 'q1', 'q2', 'q3', 'q4'], tmp / 'b1b2p0')
for r in res:
    print('      %s lost_tp=%d removed_fp=%d mp=%.4f ΔL=%s' % (r['unit'], r['lost_tp'], r['removed_fp'],
                                                          r['marginal_precision'], r['net_cost_delta']))
print('      B1、B2 并进检查集 P0：并集 26/11 = %.4f；备注 %s' % (prec(26, 11), [(line.split('|')[1].strip(), line.split('|')[-2].strip()) for line in md]))

# (b) 定理 4 第 4 条：固定 2:1 时，有重叠也可以逐分支相等；换成 1:1 就不相等
exq = {'A': {'t1', 't2', 't3', 'f1'}, 'B': {'t1', 't2', 't4', 'f1'}}
for wfp in (2, 1):
    wq_ = (lambda c, wfp=wfp: 1 if c.startswith('t') else -wfp)
    vN = sum(wq_(c) for c in set().union(*exq.values()))
    loo = {n: vN - sum(wq_(c) for c in set().union(*[u for k_, u in exq.items() if k_ != n])) for n in exq}
    phi_c = shapley_closed(exq, wq_)
    phi_p, _ = shapley_perm(exq, wq_)
    print('  (b) 权重 1:%d：留一 %s，Shapley %s（排列枚举一致 %s），v(N)=%s' % (
        wfp, loo, {k_: str(v_) for k_, v_ in phi_c.items()}, phi_c == phi_p, vN))

# (c) 两种自然的贪心在误报预算下各有反例（模块互不重叠，预算 4）
def greedy(items, budget, key):
    chosen, spent = [], 0
    for n in sorted(items, key=key, reverse=True):
        if spent + items[n][1] <= budget:
            chosen.append(n)
            spent += items[n][1]
    return chosen, sum(items[n][0] for n in chosen)


def best_exact(items, budget):
    sols = [S for r_ in range(len(items) + 1) for S in itertools.combinations(items, r_)
            if sum(items[n][1] for n in S) <= budget]
    return max(sols, key=lambda S: sum(items[n][0] for n in S))


for title, items in (('A 3/1、B 10/4', {'A': (3, 1), 'B': (10, 4)}),
                     ('X 5/4、Y1–Y4 各 4/1', {'X': (5, 4), 'Y1': (4, 1), 'Y2': (4, 1), 'Y3': (4, 1), 'Y4': (4, 1)})):
    g1 = greedy(items, 4, key=lambda n: Fr(items[n][0], items[n][1]))
    g2 = greedy(items, 4, key=lambda n: items[n][0])
    opt = best_exact(items, 4)
    print('  (c) %s：按性价比贪心 %s；按绝对增益贪心 %s；最优 %s → %d' % (
        title, g1, g2, list(opt), sum(items[n][0] for n in opt)))

# (d) 个数限制下 1-(1-1/k)^k 在 k=2 时可以取到
NW = {'G': {'b', 'c'}, 'S1': {'a', 'b'}, 'S2': {'c', 'd'}}
print('  (d) k=2：第一步增益 %s（并列）；先拿 G 后第二步增益 %s → 贪心 3，最优 |S1∪S2| = %d；3/4 = 1-(1-1/2)^2 = %s' % (
    {n: len(u) for n, u in NW.items()}, {n: len(NW[n] - NW['G']) for n in ('S1', 'S2')},
    len(NW['S1'] | NW['S2']), 1 - (1 - Fr(1, 2)) ** 2))


# (e) choose.select：ΔL ≥ 0 的模块若能把候选带进可行池，会被选中
def pt_(name, order, tp_, fp_, npos, k_):
    return {'id': name, 'eligible': True, 'order': order, 'tp': tp_, 'fp': fp_, 'fn': npos - tp_,
            '_cost': Decimal(2 * fp_ + npos - tp_), 'complexity_bytes': k_}


sel_ = choose.select([pt_('父版 76/10', 0, 76, 10, 96, 100), pt_('并进 +1/+1 的 77/11', 1, 77, 11, 96, 110)], goal)
print('  (e) 父版 76/10（L=40，召回 %.4f）对 并进 +1/+1 的 77/11（L=41）：status=%s，chosen=%s' % (
    76 / 96, sel_['status'], sel_['chosen']['id']))
sel_ = choose.select([pt_('V8+G1,G2,G3,G4', 0, 61, 11, 96, 200), pt_('V8+G1,G3,G4', 1, 59, 10, 96, 150)], goal)
print('      练习 3：status=%s，窗口 %s，chosen=%s' % (sel_['status'], [p_['id'] for p_ in sel_['window']], sel_['chosen']['id']))

# (f) combine 的召回下限：59/96 = 0.614583，写成 0.6146 反而高于它
print('  (f) 59/96 = %.6f；0.6146 > 59/96：%s；65/96 = %.6f；67/96 = %.6f' % (59 / 96, 0.6146 > 59 / 96, 65 / 96, 67 / 96))
combine_l3(['G1', 'G2', 'G3', 'G4'], (0.6145, 0.6146))
print('      池 = V8 + G1..G4 + 提纯后的 G6（G5 未进 MERGE）：')
combine_l3(['G1', 'G2', 'G3', 'G4', 'G6p'], (0.6770,))
print('      池 = V8 + G1..G4 + G5 + 提纯后的 G6：')
combine_l3(['G1', 'G2', 'G3', 'G4', 'G5', 'G6p'], (0.6979,))
posset = set(pos)
v8hits = champ_pos | champ_fp


def table_(extra):
    rows = []
    for c in pos + neg:
        cells = {'features.v8': c in v8hits}
        hit = c in v8hits
        if extra:
            mk = mods[extra][0] | mods[extra][1]
            cells['features.' + extra.lower()] = c in mk
            hit = hit or c in mk
        rows.append({'case': c, 'group': c, 'expected': 'yes' if c in posset else 'no', 'status': 'resolved',
                     'actual': 'yes' if hit else 'no', 'cells': cells})
    return rows, {k_: {'kind': 'features', 'type': 'bool', 'rule_reference': True} for k_ in rows[0]['cells']}


tabs_ = [table_(p_) for p_ in (None, 'G1', 'G2', 'G3', 'G4')]
for floor in (None, 0.6146, 0.6145):
    report = combine.recombine([t_[0] for t_ in tabs_], [t_[1] for t_ in tabs_],
                               ['v8.json', 'g1.json', 'g2.json', 'g3.json', 'g4.json'], OBJ,
                               floor=floor, folds=5, seed=0, resamples=0)[0]
    g2b = next(b_ for b_ in report['branches'] if b_['definition'] == 'features.g2')
    print('      recombine 下限 %s：保留 %s；G2 kept=%s，why=%r' % (
        floor, sorted(b_['definition'] for b_ in report['branches'] if b_['kept']), g2b['kept'], g2b['why']))

# (g) ablate 的“低精确率高误报”在 2:1 下对纯 or 分支单元不可达：边际精确率 < 0.65 < 2/3 ⇒ ΔL < 0，先被“净有害”截走
grid = [(l_, r_) for l_ in range(0, 201) for r_ in range(3, 201)]
print('  (g) removed≥3、边际精确率<0.65 且 ΔL≥0 的 (lost, removed)：2:1 下 %d 组；1:1 下 %d 组，例如 %s' % (
    sum(1 for l_, r_ in grid if l_ / (l_ + r_) < 0.65 and l_ - 2 * r_ >= 0),
    sum(1 for l_, r_ in grid if l_ / (l_ + r_) < 0.65 and l_ - r_ >= 0),
    [(l_, r_) for l_, r_ in grid if l_ / (l_ + r_) < 0.65 and l_ - r_ >= 0][:3]))
L0, res, md = ablate_world({'U': T(1, 4) | {'f1', 'f2', 'f3'}, 'V': T(11, 20)}, sorted(T(1, 4) | T(11, 20)),
                           ['f1', 'f2', 'f3'], tmp / 'flag')
print('      仓库 write_reports：%s' % [(line.split('|')[1].strip(), line.split('|')[3].strip(), line.split('|')[6].strip(),
                                       line.split('|')[-2].strip()) for line in md])

# (h) 第 k 个新增误报需要多少个新 TP（choose.price 的 false_positives_allowed 回到 ≥ 0）
for name, (tp0, fp0, fn0) in (('检查集 P0', (18, 4, 26)), ('检查集 V8', (22, 5, 22)), ('检查集 V6', (26, 5, 18))):
    need_ = []
    for k_ in (1, 2, 3):
        a_ = 0
        while choose.price({'tp': tp0 + a_, 'fp': fp0 + k_, 'fn': fn0 - a_, 'cost': 0}, goal)['false_positives_allowed'] < 0:
            a_ += 1
        need_.append(a_)
    print('  (h) %s %d/%d（s=%s）：再进 1、2、3 个误报，至少要新增 TP %s' % (name, tp0, fp0, float(s(tp0, fp0)), need_))

# (i) 精确率的三条性质同时失败，两个案例就够（模块 c 同时命中两个案例）
U2 = {'a': ({'p1'}, set()), 'b': (set(), {'n1'}), 'c': ({'p1'}, {'n1'})}


def P2(S):
    a_, b_ = union(U2, S)
    return Fr(len(a_), len(a_) + len(b_)) if a_ or b_ else None


print('  (i) prec{a}=%s prec{a,b}=%s；b 的增益：在 {a} 上 %s，在 {a,c} 上 %s；a 的增益：在 {b} 上 %s，在 {b,c} 上 %s' % (
    P2(['a']), P2(['a', 'b']), P2(['a', 'b']) - P2(['a']), P2(['a', 'b', 'c']) - P2(['a', 'c']),
    P2(['a', 'b']) - P2(['b']), P2(['a', 'b', 'c']) - P2(['b', 'c'])))

# (j) 互不相交的模块并进精确率更低的父版：并集落在父版与模块之间
print('  (j) 父版 18/4 = %.4f，模块 9/1 = %.4f，合并 27/5 = %.4f' % (prec(18, 4), prec(9, 1), prec(27, 5)))

# (k) G5 若找不到第 3 个独立组：计划终点与下界
print('  (k) 不含 G5：V8+G1,G3,G4+G6 提纯后 = 65/11，L=%d，s=%s；新增 +24/+3 的 95%% 下界 %.4f；含 G5 的 +26/+3 是 %.4f' % (
    2 * 11 + 96 - 65, float(s(65, 11)), cp_lower(24, 27), cp_lower(26, 29)))
