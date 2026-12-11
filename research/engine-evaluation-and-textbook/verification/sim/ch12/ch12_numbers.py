"""第 12 章全部数字的核对脚本。运行：python3 -B ch12_numbers.py > ch12_numbers.out

正文里的数字都在这里重算一遍；其中一部分在 sim/main/toys_ch12_ex.out 里也算过，
只在本脚本里算出的数字标 [新]。
"""
import itertools
import math
from fractions import Fraction as Fr
from math import comb

from scipy.stats import beta


def hr(title):
    print('=' * 72)
    print(title)


# ---------------------------------------------------------------------------
hr('1. 小世界 A：两处改动（题、规）的 2x2 与三种记账')


def two_factor(q00, q10, q01, q11, name1='题', name2='规'):
    """q_ab：a=因素一（题）是否改，b=因素二（规）是否改；值是 L（越小越好）。"""
    inter = (q11 - q01) - (q10 - q00)
    phi1 = Fr((q10 - q00) + (q11 - q01), 2)
    phi2 = Fr((q01 - q00) + (q11 - q10), 2)
    # 按排列枚举核对 Shapley
    players = [1, 2]
    val = {(): q00, (1,): q10, (2,): q01, (1, 2): q11}
    enum = {1: Fr(0), 2: Fr(0)}
    for order in itertools.permutations(players):
        have = ()
        for p in order:
            new = tuple(sorted(have + (p,)))
            enum[p] += Fr(val[new] - val[have], 2)
            have = new
    loo1, loo2 = q01 - q11, q10 - q11  # 终版上去掉因素一 / 因素二时 L 的上升
    total = q11 - q00
    print(f'  L: 旧{name1}旧{name2}={q00} 新{name1}旧{name2}={q10} 旧{name1}新{name2}={q01} 新{name1}新{name2}={q11}')
    print(f'  单独效应: {name1} {q10 - q00:+d}，{name2} {q01 - q00:+d}；联用时的边际: {name1} {q11 - q01:+d}，{name2} {q11 - q10:+d}')
    print(f'  交互 I = (q11-q01)-(q10-q00) = {inter}')
    print(f'  先{name1}后{name2}: ({q10 - q00:+d}, {q11 - q10:+d})；先{name2}后{name1}: ({q01 - q00:+d}, {q11 - q01:+d})')
    print(f'  Shapley: {name1} {phi1} ({float(phi1)})，{name2} {phi2} ({float(phi2)})；排列枚举 {enum[1]}, {enum[2]}；合计 {phi1 + phi2} = 总改进 {total}')
    print(f'  终版留一: 去掉{name2} {q11}->{q10} ({loo2:+d})，去掉{name1} {q11}->{q01} ({loo1:+d})；留一合计 {loo1 + loo2}')
    print(f'  命题 2 核对: (q11-q01)+(q11-q10) = {(q11 - q01) + (q11 - q10)} = 总改进 {total} + 交互 {inter} = {total + inter}')
    # 逐个对原父版试
    acc = [n for n, q in ((name1, q10), (name2, q01)) if q < q00]
    rej = [n for n, q in ((name1, q10), (name2, q01)) if q >= q00]
    print(f'  逐个对原父版 {q00} 试: 收 {acc}，拒 {rej}')
    return inter, phi1, phi2


two_factor(30, 29, 31, 24)
print('  -- 练习 L2 --')
two_factor(34, 33, 36, 28)

# ---------------------------------------------------------------------------
hr('2. 覆盖博弈：留一、Shapley（闭式与排列枚举）')


def cover_game(hits, weight):
    """hits: 分支 -> 命中的案例集合；weight: 案例 -> 正例 +1 / 负例 -2（v = 减少的 L）。"""
    players = sorted(hits)

    def v(S):
        covered = set().union(*(hits[i] for i in S)) if S else set()
        return sum(weight[c] for c in covered)

    full = v(players)
    mult = {c: sum(c in hits[i] for i in players) for c in weight}
    loo = {i: full - v([j for j in players if j != i]) for i in players}
    closed = {i: sum(Fr(weight[c], mult[c]) for c in hits[i]) for i in players}
    enum = {i: Fr(0) for i in players}
    perms = list(itertools.permutations(players))
    for order in perms:
        have = []
        for p in order:
            enum[p] += Fr(v(have + [p]) - v(have), len(perms))
            have.append(p)
    print(f'  v(全) = {full}')
    for i in players:
        print(f'   {i}: 留一 {loo[i]:+d}  Shapley 闭式 {closed[i]}  排列枚举 {enum[i]}')
    print(f'  留一合计 {sum(loo.values())}；Shapley 合计 {sum(closed.values())}')
    return loo, closed


print(' 小世界 B（过度决定）：正例 p 被 A、B 同时命中')
cover_game({'A': {'p'}, 'B': {'p'}}, {'p': 1})
print(' 练习 L1：正例 p 被 X、Y、Z 命中；负例 n 只被 X 命中')
cover_game({'X': {'p', 'n'}, 'Y': {'p'}, 'Z': {'p'}}, {'p': 1, 'n': -2})
print(' 练习 L1(c) 对照：去掉重叠后（X 命中 p 与 n，Y、Z 各自命中私有正例）')
cover_game({'X': {'p', 'n'}, 'Y': {'p2'}, 'Z': {'p3'}}, {'p': 1, 'n': -2, 'p2': 1, 'p3': 1})

# ---------------------------------------------------------------------------
hr('3. 小世界 C：四态下给 A 追加 and 守卫，A 命中集之外的翻转（按 semantics.md 运算表）')
T, F, U, A, E = 'T', 'F', 'U', 'A', 'E'   # A = absent
RANK = {A: 1, U: 2, E: 3}


def heaviest(*xs):
    return max((x for x in xs if x not in (T, F)), key=lambda x: RANK[x])


def AND(*xs):
    if F in xs:
        return F
    if all(x == T for x in xs):
        return T
    return heaviest(*xs)


def OR(*xs):
    if T in xs:
        return T
    if all(x == F for x in xs):
        return F
    return heaviest(*xs)


def DEFAULT(x, if_unknown=None, if_absent=None):
    if x == A and if_absent is not None:
        x = if_absent
    if x == U and if_unknown is not None:
        return if_unknown
    return x


states = [T, F, U, A, E]
flips = []
for a, b, g in itertools.product(states, repeat=3):
    before = DEFAULT(OR(a, b), if_unknown=T)
    after = DEFAULT(OR(AND(a, g), b), if_unknown=T)
    if before != after and a != T:
        flips.append((a, b, g, before, after))
print(f'  出口 $default(A or B, if_unknown: true)，守卫后 $default((A and G) or B, if_unknown: true)')
print(f'  A 不是已知 true（不在 A 的命中集）却翻转的组合数: {len(flips)}')
for row in flips:
    print('   A=%s B=%s G=%s : %s -> %s' % row)
small_c = DEFAULT(OR(U, F), if_unknown=T), DEFAULT(OR(AND(U, F), F), if_unknown=T)
print(f'  小世界 C 那一例 A=U,B=F,G=F：{small_c[0]} -> {small_c[1]}')
plain = [(a, b, g) for a, b, g in itertools.product([T, F], repeat=3)
         if OR(a, b) != OR(AND(a, g), b) and a != T]
print(f'  全 known（两值）时命中集之外的翻转: {plain}')
inside = [(a, b, g, OR(a, b), OR(AND(a, g), b)) for a, b, g in itertools.product([T, F], repeat=3)
          if OR(a, b) != OR(AND(a, g), b)]
print(f'  全 known 时所有翻转（应只在 A=T 且 B=F）: {inside}')
# 不带 $default 的纯析取，命中集之外的翻转（状态上的变化也算）
no_default = [(a, b, g, OR(a, b), OR(AND(a, g), b)) for a, b, g in itertools.product(states, repeat=3)
              if OR(a, b) != OR(AND(a, g), b) and a != T]
print(f'  [新] 不带 $default 的纯析取，A 不是已知 true 而出口状态改变的组合数: {len(no_default)}')
for row in no_default:
    print('   A=%s B=%s G=%s : %s -> %s' % row)

# ---------------------------------------------------------------------------
hr('4. [新] 守卫读不出的另一方向：surfaceResidue 量级的数字例')
# 分支 B1 原样命中 5 TP + 3 FP，其余分支在这 8 例上都是 false。
# 守卫 G：3 个 FP 上 1 个 false、1 个 true、1 个 unknown；5 个 TP 上 4 个 true、1 个 unknown。
# 出口是不带 $default 的纯析取：G 为 unknown 的两例出口为 unknown（未决）。
w_fp, w_fn = 2, 1
cases = [(True, g) for g in (T, T, T, T, U)] + [(False, g) for g in (F, T, U)]   # (是否正例, G)


def tally(outs):
    d = dict(tp=0, fp=0, fn=0, unres_pos=0, unres_neg=0, tn=0)
    for (pos, _), o in zip(cases, outs):
        if o == T:
            d['tp' if pos else 'fp'] += 1
        elif o == F:
            d['fn' if pos else 'tn'] += 1
        else:
            d['unres_pos' if pos else 'unres_neg'] += 1
    return d


# 出口 B1 or 其余分支（其余全为 false）；守卫后 (B1 and G) or 其余分支
before = tally([OR(T, F) for _, g in cases])
after = tally([OR(AND(T, g), F) for _, g in cases])
assert before == dict(tp=5, fp=3, fn=0, unres_pos=0, unres_neg=0, tn=0)
assert after == dict(tp=4, fp=1, fn=0, unres_pos=1, unres_neg=1, tn=1)


def cost(d):
    # 引擎口径（objective.py:115-119）：未决正例按 FN 计，未决负例按 FP 的代价计
    return w_fp * (d['fp'] + d['unres_neg']) + w_fn * (d['fn'] + d['unres_pos'])


def prec(d):
    return Fr(d['tp'], d['tp'] + d['fp'])


print(f'  加守卫前（这 8 例上）: TP {before["tp"]} FP {before["fp"]} 代价 {cost(before)} 精确率 {float(prec(before)):.4f}')
print(f'  加守卫后: TP {after["tp"]} FP {after["fp"]} 未决正例 {after["unres_pos"]} 未决负例 {after["unres_neg"]} TN {after["tn"]}'
      f' 代价 {cost(after)} 计数精确率 {float(prec(after)):.4f}；未决数 0 -> {after["unres_pos"] + after["unres_neg"]} => NEW_UNRESOLVED')
ideal = tally([OR(AND(T, F if g == U else g), F) for _, g in cases])
assert ideal == dict(tp=4, fp=1, fn=1, unres_pos=0, unres_neg=0, tn=2)
print(f'  对照：若两个读不出的案例都被读成 known（正例 G=false、负例 G=false）: 代价 {cost(ideal)}')

# ---------------------------------------------------------------------------
hr('5. 命题 3：假设成功率 p 的并集界 t >= ceil(ln(n/delta)/(-ln(1-p)))')
for n, p, delta in ((5, 0.3, 0.1), (5, 0.5, 0.1), (3, 0.3, 0.1)):
    t = math.ceil(math.log(n / delta) / (-math.log(1 - p)))
    fail_bound = n * (1 - p) ** t
    print(f'  n={n} p={p} delta={delta}: 每个机制 t={t}，共 {n * t} 次；并集界 n(1-p)^t = {fail_bound:.4f}')
# [新] 12 次提问、留 1 次交付，平均分给 5 个机制：每个 2 次（p 恰为给定值、机制之间独立）
for n, p, t in ((5, 0.3, 2), (5, 0.5, 2)):
    print(f'  [新] n={n} p={p} 每个只试 t={t} 次：全部解决的概率 (1-(1-p)^t)^n = {(1 - (1 - p) ** t) ** n:.4f}')
print(f'  [新] 11 次可用提问 / 5 个机制 = 每个 {11 // 5} 次（余 {11 % 5}）')
# [新] 去掉“各次尝试独立”：确定性提案器对同一机制每次给同一个修改，t 次要么全成要么全败
p, n, t = 0.3, 5, 11
print(f'  [新] 确定性提案器 p={p}：一个机制 t={t} 次仍未解决的概率 = {1 - p:.1f}（与 t 无关）；'
      f'{n} 个机制相互独立时全部解决的概率 = p^n = {p ** n:.5f}，命题给出的下界是 {1 - 0.1:.1f}')
# [新] 去掉“不回退”：前提（一）照旧，每次尝试独立地以 p 解决当前机制，失败的尝试不被接受、程序不变；
#      只改一处：每个被接受的修改，对此前已解决的每个机制各以 r 的概率改坏（相互独立）。
#      按机制顺序逐个处理，每个最多试 t 次，解决即转下一个，不回头复查。
p, n, t, r = 0.3, 5, 11, 0.2
all_within = (1 - (1 - p) ** t) ** n
chances = sum(range(n))          # 第 k 个修改被接受时，前 k-1 个机制都可能被改坏：0+1+2+3+4
intact = (1 - r) ** chances


def final_all_solved(p, n, t, r):
    """逐状态精确递推（状态 = 当前已解决的机制集合），不依赖上面的乘积论证。"""
    q = 1 - (1 - p) ** t
    dist = {frozenset(): 1.0}
    for k in range(n):
        new = {}
        for solved, pr in dist.items():
            new[solved] = new.get(solved, 0.0) + pr * (1 - q)          # t 次都没解决：没有被接受的修改
            ordered = sorted(solved)
            for m in range(len(ordered) + 1):                         # 解决了：此前已解决的 m 个被改坏
                for broken in itertools.combinations(ordered, m):
                    keep = (solved - frozenset(broken)) | {k}
                    w = pr * q * r ** m * (1 - r) ** (len(ordered) - m)
                    new[keep] = new.get(keep, 0.0) + w
        dist = new
    return dist.get(frozenset(range(n)), 0.0)


exact = final_all_solved(p, n, t, r)
assert abs(exact - all_within * intact) < 1e-12
print(f'  [新] 去掉不回退（r={r}）：五个都在 t={t} 次内解决的概率 (1-(1-p)^t)^n = {all_within:.4f}；'
      f'改坏机会 0+1+2+3+4 = {chances} 次，一次都不发生 (1-r)^{chances} = {intact:.4f}；'
      f'最后全部解决 = {all_within * intact:.4f}（逐状态精确递推 {exact:.4f}），命题给出的下界是 0.9')

# ---------------------------------------------------------------------------
hr('6. 踏脚石经济学：eta >= 1 - sigma*q0/(4(1-q0))')
for q0 in (0.40, 0.50, 0.625, 0.70):
    row = [1 - s * q0 / (4 * (1 - q0)) for s in (1.0, 0.9, 0.8)]
    print(f'  q0={q0:.3f}: ' + '  '.join(f'{x:.3f}' for x in row))
print(f'  q0=15/21={15 / 21:.4f} sigma=1: eta >= {1 - 1 * (15 / 21) / (4 * (6 / 21)):.4f}')
print(f'  q0=0.55 sigma=0.9（练习 L2）: eta >= {1 - 0.9 * 0.55 / (4 * 0.45):.4f}')


def integer_account(tp0, fp0, keeps):
    for keep in keeps:
        fpmax = keep // 4
        removed = fp0 - fpmax
        print(f'   保住 {keep} TP: FP <= {fpmax}，至少剔 {removed}/{fp0}（eta >= {removed / fp0:.3f}），'
              f'精确率 {keep / (keep + fpmax):.4f}，并入 dL = 2*{fpmax}-{keep} = {2 * fpmax - keep}')


print('  surfaceResidue 5 TP / 3 FP：原样并入 dL = 2*3-5 =', 2 * 3 - 5, '; 精确率', 5 / 8)
integer_account(5, 3, (5, 4, 3))
print('  练习 L2 半成品 11 TP / 9 FP：原样并入 dL =', 2 * 9 - 11, '; q0 =', 11 / 20)
integer_account(11, 9, (11, 10, 9))
print(f'  sigma=0.9 时期望保住 {0.9 * 11:.1f} TP，连续版允许 FP = {0.9 * 11 / 4:.3f}，对应 eta = {1 - 0.9 * 11 / 4 / 9:.4f}')
print('  污渍分支 15 TP / 6 FP：原样并入 dL =', 2 * 6 - 15, '; 到 80% 需 FP <=', 15 // 4,
      '; 丢 1 TP 时 FP <=', 14 // 4)
integer_account(15, 6, (15, 14, 13, 12))
# 每次调用的期望收益
for q0, s, e in ((0.4, 0.9, 0.85), (0.625, 0.9, 0.8)):
    g = s * q0 - 2 * (1 - e) * (1 - q0)
    p_after = s * q0 / (s * q0 + (1 - e) * (1 - q0))
    print(f'  每次调用期望收益 q0={q0} sigma={s} eta={e}: {g:.4f}；提纯后精确率 {p_after:.4f}')
# [新] eta=0.85 时 3 个 FP 至少剔掉 2 个的概率
e = 0.85
print(f'  eta=0.85 时 3 个 FP 里至少剔掉 2 个的概率 = {3 * e ** 2 * (1 - e) + e ** 3:.4f}')


def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return lo, hi


print('  6/15 的 95%% Clopper-Pearson 区间: [%.3f, %.3f]' % cp(6, 15))
print('  5/8 (surfaceResidue) 的 95%% Clopper-Pearson 区间: [%.3f, %.3f]' % cp(5, 8))
print('  15/21 (污渍分支) 的 95%% Clopper-Pearson 区间: [%.3f, %.3f]' % cp(15, 21))
print('  2:1 保本点 2/3 =', round(2 / 3, 4), '; 失配带 (0.6667, 0.80)')

# ---------------------------------------------------------------------------
hr('7. V8 到底学到了什么（check 224 例 / 44 正）')


def wilson(k, n, z=1.959963984540054):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


rows = {'P0': (18, 4, 26, 815), 'V8': (22, 5, 22, 2240), 'V6': (26, 5, 18, 2618)}
for name, (tp, fp, fn, calls) in rows.items():
    lo, hi = wilson(tp, tp + fn)
    print(f'  {name}: TP/FP/FN {tp}/{fp}/{fn}  召回 {tp / (tp + fn):.4f} Wilson95 [{lo:.3f}, {hi:.3f}]'
          f'  精确率 {tp / (tp + fp):.4f}  L={2 * fp + fn}  调用 {calls}')
print(f'  召回步长 1/44 = {1 / 44:.4f}；+4 TP = {4 / 44:.4f}')


def sign_two_sided(k, n):
    tail = sum(comb(n, j) for j in range(k, n + 1)) / 2 ** n
    return tail, min(1.0, 2 * tail)


for label, k, n in (('只比 44 个正例', 4, 4), ('全部 224 例', 4, 5)):
    one, two = sign_two_sided(k, n)
    print(f'  符号检验（{label}，最乐观）{n} 个不一致对中 {k} 个有利: 单侧 {one:.4f} 双侧 {two:.4f}')
print(f'  每千次新增调用的 check L 降幅: V8 {2 / 1425 * 1000:.2f}  V6 {6 / 1803 * 1000:.2f}')
print(f'  每千次新增调用的 visible L 降幅: V8 {1 / 1425 * 1000:.2f}  V6 {11 / 1803 * 1000:.2f}')
print(f'  新增调用: V8 {2240 - 815}  V6 {2618 - 815}')
# [新] 两种口径：2,240 / 2,618 是否包含 P0 的 815 次（复盘没有写明）
for label, c8, c6 in (('包含（新增 = 总数 - 815）', 2240 - 815, 2618 - 815), ('不包含（新增 = 总数）', 2240, 2618)):
    ck8, ck6, vi8, vi6 = 2 / c8 * 1000, 6 / c6 * 1000, 1 / c8 * 1000, 11 / c6 * 1000
    print(f'  [新] {label}: check V8 {ck8:.2f} V6 {ck6:.2f}（{ck6 / ck8:.2f} 倍）；'
          f'visible V8 {vi8:.2f} V6 {vi6:.2f}（{vi6 / vi8:.2f} 倍）')
# [新] V8 相对 P0 的增量（复盘 4.1 表）
print(f'  [新] V8 相对 P0：visible +{41 - 38} TP / +{8 - 7} FP，增量精确率 {3 / 4:.4f}，L {2 * 7 + 58} -> {2 * 8 + 55}；'
      f'check +{22 - 18} TP / +{5 - 4} FP，增量精确率 {4 / 5:.4f}，L {2 * 4 + 26} -> {2 * 5 + 22}')
print(f'  [新] 若 visible 的 +3/+1 全部来自 verifiedSurfaceResidue（初测 +5/+3）：sigma = 3/5 = {3 / 5:.2f}，eta = 2/3 = {2 / 3:.4f}')
print(f'  [新] 两侧合并：(3+4)/(96+44) = {7 / 140:.4f}，即召回增量约 +5 个百分点（check 单侧读数 {4 / 44:.4f}）')
# visible L
for name, (tp, fp, fn) in {'P0': (38, 7, 58), 'V8': (41, 8, 55), 'V6': (49, 7, 47)}.items():
    print(f'  visible {name}: L = {2 * fp + fn}')
# [新] 36 例整案复读 0 翻转的单侧 95% 上界
print(f'  [新] 36 例复读 0 翻转：整案翻转率单侧 95% 上界 1-0.05^(1/36) = {1 - 0.05 ** (1 / 36):.4f}（三法则 3/36 = {3 / 36:.4f}）')

# ---------------------------------------------------------------------------
hr('8. 练习 L3 用到的账')
for role, (tp, fp, pos) in {'check V8': (22, 5, 44), 'visible V8': (41, 8, 96)}.items():
    need_tp = math.ceil(0.8 * pos)
    fp_max = need_tp // 4
    print(f'  {role}: 需 TP >= {need_tp}（+{need_tp - tp}），届时 FP <= {fp_max}（新增至多 +{fp_max - fp}），'
          f'新增部分平均边际精确率 >= {(need_tp - tp) / (need_tp - tp + fp_max - fp):.4f}')
print(f'  剩余调用 4000-2240 = {4000 - 2240}（按 2,240 包含 P0 的 815 次）；不包含时 4000-815-2240 = {4000 - 815 - 2240}')
print(f'  [新] 从 P0 的冻结回执出发重跑一轮：包含口径下新增约 2240-815 = {2240 - 815} 次，3 次独立运行 {3 * (2240 - 815)} 次；'
      f'不包含口径下每轮 2240 次，3 次 {3 * 2240} 次')
print(f'  [新] 一轮之后的余量（包含口径）: 1760-1425 = {1760 - 1425}')
print(f'  [新] 报告 04 的 4.7 节：两臂 x 5 对配对 x 每次 4000 = {2 * 5 * 4000}；只按 V8 实际用量从 P0 出发: 2 x 5 x 1425 = {2 * 5 * 1425}')
print(f'  [新] 富集抽检 15 例 0 命中：漏召回率单侧 95% 上界 1-0.05^(1/15) = {1 - 0.05 ** (1 / 15):.4f}')
print(f'  [新] 富集抽检 30 例 0 命中：单侧 95% 上界 = {1 - 0.05 ** (1 / 30):.4f}')
# 污渍型半成品试读：21 例命中
print(f'  污渍型半成品提纯试读 21 例；保住 15 TP 时需剔 >= {6 - 15 // 4} 个 FP（eta >= {(6 - 15 // 4) / 6:.3f}）')

# ---------------------------------------------------------------------------
hr('9. [新] 补充算术')
print(f'  命题 3：55 次尝试若每次都是一轮 24 例试读，约需 55*24 = {55 * 24} 次调用')
print(f'  污渍型半成品在 check 上的按比例命中数 21*224/450 = {21 * 224 / 450:.2f}')
pilot, reread, check_fill = 21, 21, math.ceil(21 * 224 / 450)
enrich = 30
print(f'  练习 L3 三步调用合计: 0 + ({pilot}+{reread}+{check_fill}) + {enrich} = {pilot + reread + check_fill + enrich}；'
      f'剩余 {1760 - (pilot + reread + check_fill + enrich)}')

# ---------------------------------------------------------------------------
hr('10. 补充核算：精确率与每千次调用的比值、路由判真比例')
for name,tp,fp in (("P0",18,4),("V8",22,5),("V6",26,5)):
    print(f"{name} check precision = {tp}/{tp+fp} = {tp/(tp+fp):.4f}")
print(f"V6/V8 per-1000 ratio check (6/1803)/(2/1425) = {(6/1803)/(2/1425):.2f}; visible (11/1803)/(1/1425) = {(11/1803)/(1/1425):.2f}")
s = 0.15*0.9 + 0.85*0.05   # 第 11 章 3.6 节与报告 02 的 3.5 节的示意参数：载体流行率 .15，路由召回 .9，误触发 .05
print(f"route-positive share s = {s:.4f}; route-negative visible = 450*(1-s) = {450*(1-s):.1f}; check = 224*(1-s) = {224*(1-s):.1f}")

# ---------------------------------------------------------------------------
hr('11. [新] 补充核算：引理 A 的反例、3.7 节整数账')
# 引理 A 去掉条件 4：两次评估各自重测时，B2 独自撑着出口的 20 例逐案以 5% 翻转
n_alone, r = 20, 0.05
print(f'  引理 A 条件 4 的反例: 期望改判 {n_alone} x {r} = {n_alone * r:.1f} 例；至少一例改判的概率 1-(1-{r})^{n_alone} = {1 - (1 - r) ** n_alone:.4f}')
# 3.7 节整数账：5 TP / 3 FP 提纯后，留下 f 个 FP 时至少要保住多少 TP 才过 80%
for f in range(4):
    need = max(1, 4 * f)
    ok = need <= 5
    print(f'  留下 FP {f} 个: 至少保住 TP {need} 个（精确率 {need / (need + f):.4f}）' + ('' if ok else '，做不到'))
print('  => 只剔掉 2 个 FP（留 1 个）时至多丢 1 个 TP；3 个 FP 全剔掉时保住 a >= 1 个 TP 都过线，dL = -a')
# 命中样本 15 例、6 例为真：恰在 0.40 下限上
print(f'  6/15 = {6 / 15:.2f}')

# ---------------------------------------------------------------------------
hr('12. [新] 命题 5 的两个去前提反例')
q0, sig = Fr(5, 8), 1
print(f'  surfaceResidue q0=5/8 sigma=1：公式门槛 eta >= {float(1 - sig * q0 / (4 * (1 - q0))):.4f}')
eta = 0.6
print(f'  eta=0.6 按期望：精确率 5/(5+3*0.4) = {5 / (5 + 3 * (1 - eta)):.4f}')
keep = 1 - eta   # 每个误报留下的概率
left = {j: comb(3, j) * keep ** j * (1 - keep) ** (3 - j) for j in range(4)}
print(f'  留下的误报 ~ Bin(3, 0.4)：P(留下 >= 2) = {left[2] + left[3]:.4f}；此时精确率 5/7 = {5 / 7:.4f} 或 5/8 = {5 / 8:.4f}')


def p_pass(e):
    """5 TP 全保住、3 个误报各以 e 剔除时，精确率 >= 0.8 的概率 = P(至多留 1 个) = 3e^2 - 2e^3。"""
    return sum(comb(3, j) * (1 - e) ** j * e ** (3 - j) for j in range(2))


assert abs(p_pass(0.7) - (3 * 0.7 ** 2 - 2 * 0.7 ** 3)) < 1e-12
lo, hi = 0.5, 1.0   # p_pass 在 [0,1] 上单调增，二分求 p_pass = 0.9
for _ in range(60):
    mid = (lo + hi) / 2
    lo, hi = (lo, mid) if p_pass(mid) >= 0.9 else (mid, hi)
print(f'  P(精确率 >= 0.8) >= 0.9 <=> eta >= {hi:.4f}；eta=0.85 时 = {p_pass(0.85):.4f}')
q_true = 0.40
tp_t, fp_t = sig * q_true, (1 - eta) * (1 - q_true)
print(f'  按估计 5/8 选 eta=0.6；真值 q0=0.40 时精确率 {tp_t / (tp_t + fp_t):.4f}，真值门槛 {1 - sig * q_true / (4 * (1 - q_true)):.4f}')
print('  5/8 的 95%% CP 区间 [%.3f, %.3f]；6/15 的 [%.3f, %.3f]' % (cp(5, 8) + cp(6, 15)))
