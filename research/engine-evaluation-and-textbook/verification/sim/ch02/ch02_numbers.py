"""第 2 章新增数字的核算脚本（python3 -B 运行）。共用的手算数字另见 sim/main/toys.out 与 toys_extra.out。"""
import itertools, math, random
from fractions import Fraction as Fr
from scipy import stats

def h(t): print('\n==== ' + t + ' ====')

# ---------------------------------------------------------------- 小世界 A
h('A 推理捷径计数（复核 27/27/16/4/4/1 并列出典型错解）')
states = list(itertools.product([0, 1], repeat=2))
OR = lambda a, b: a | b; AND = lambda a, b: a & b; XOR = lambda a, b: a ^ b; FIRST = lambda a, b: a
def compatible(rules):
    out = []
    for assign in itertools.product(states, repeat=4):
        if all(all(r(*assign[i]) == r(*states[i]) for r in rules) for i in range(4)):
            out.append(dict(zip(states, assign)))
    return out
fmt = lambda g: ' '.join('%d%d→%d%d' % (s + g[s]) for s in states)
for name, rules in (('OR', [OR]), ('AND', [AND]), ('XOR', [XOR]), ('OR+AND', [OR, AND]),
                    ('OR+AND+XOR', [OR, AND, XOR]), ('OR+AND+只用c1', [OR, AND, FIRST]), ('OR+只用c1', [OR, FIRST])):
    print('  %-14s 相容映射数 = %d' % (name, len(compatible(rules))))
print('  全部映射数 4^4 =', 4 ** 4)
orset = compatible([OR])
named = {
    '本意': {(0,0):(0,0),(0,1):(0,1),(1,0):(1,0),(1,1):(1,1)},
    '互换': {(0,0):(0,0),(0,1):(1,0),(1,0):(0,1),(1,1):(1,1)},
    '污渍吸收起球(01→11)': {(0,0):(0,0),(0,1):(1,1),(1,0):(1,0),(1,1):(1,1)},
    '全塌成11': {(0,0):(0,0),(0,1):(1,1),(1,0):(1,1),(1,1):(1,1)},
    '并存读成只有起球(11→01)': {(0,0):(0,0),(0,1):(0,1),(1,0):(1,0),(1,1):(0,1)},
}
andset = compatible([OR, AND])
for k, g in named.items():
    print('  %-24s %s  OR相容=%s  OR+AND相容=%s' % (k, fmt(g), g in orset, g in andset))
print('  OR+AND 的 4 个幸存者:')
for g in andset: print('    ', fmt(g))
print('  OR+只用c1 的幸存者:')
for g in compatible([OR, FIRST]): print('    ', fmt(g))

# ---------------------------------------------------------------- 定理 2.3 去掉“标签是概念的确定函数”
h('定理 2.3 去前提：标签带噪时，误差最小的映射集合不再是交集')
# 小世界 A 的四种状态各一例；任务 1 = or（标签无误），任务 2 = and，把状态 00 的 and 标签错标成 1
lab_or = {s: OR(*s) for s in states}
lab_and = {s: AND(*s) for s in states}; lab_and[(0, 0)] = 1
allmaps = [dict(zip(states, a)) for a in itertools.product(states, repeat=4)]
err_or = lambda g: sum(OR(*g[s]) != lab_or[s] for s in states)
err_tot = lambda g: err_or(g) + sum(AND(*g[s]) != lab_and[s] for s in states)
m_or = min(map(err_or, allmaps)); best_or = [g for g in allmaps if err_or(g) == m_or]
m_tot = min(map(err_tot, allmaps)); best_tot = [g for g in allmaps if err_tot(g) == m_tot]
outside = [g for g in best_tot if g not in best_or]
print('  只看 or（标签无误）：最小误差 %d，达到它的映射 %d 个' % (m_or, len(best_or)))
print('  or+and（状态 00 的 and 标签错标成 1）：最小合计误差 %d，达到它的映射 %d 个，其中不在 or 最优集合里的 %d 个' % (m_tot, len(best_tot), len(outside)))
print('  这些映射把状态 00 读成:', sorted({'%d%d' % g[(0, 0)] for g in outside}))
print('  状态 00 上四种读数的合计误差:', {'%d%d' % r: (OR(*r) != lab_or[(0, 0)]) + (AND(*r) != lab_and[(0, 0)]) for r in states})
print('  对照：标签无误时 or+and 的相容映射 %d 个' % len(compatible([OR, AND])))

# ---------------------------------------------------------------- 小世界 B 与 B'
h('B 缺分支时多义读数占优；B′ 新人口上的代价')
tbl = [(1,1,0),(2,1,0),(3,1,0),(4,0,1),(5,0,1),(6,1,1),(7,0,0),(8,0,0),(9,0,0),(10,0,0)]
def score(pred, y):
    tp = sum(p and t for p, t in zip(pred, y)); fp = sum(p and not t for p, t in zip(pred, y)); fn = sum((not p) and t for p, t in zip(pred, y))
    return tp, fp, fn, 2 * fp + fn
y = [s | p for (_, s, p) in tbl]
progs = {
    '只有污渍分支·忠实': lambda s, p, rib: s,
    '只有污渍分支·多义(吸收起球)': lambda s, p, rib: s | p,
    '补起球分支·污渍忠实': lambda s, p, rib: s | p,
    '补起球分支·污渍多义': lambda s, p, rib: (s | p) | p,
}
for k, f in progs.items():
    print('  %-28s TP FP FN L = %s' % (k, score([f(s, p, 0) for (_, s, p) in tbl], y)))
# B′：再来 2 个负例（案 11、12），无污渍无起球、但有正常罗纹纹理；多义读数把“起球样纹理”也读成污渍，在罗纹上触发
tbl2 = tbl + [(11, 0, 0), (12, 0, 0)]; rib = [0] * 10 + [1, 1]; y2 = [s | p for (_, s, p) in tbl2]
poly = lambda s, p, r: s | p | r     # 多义“污渍”：对起球与罗纹类纹理都有响应
faith = lambda s, p, r: s
for k, f in (('多义污渍 单分支', lambda s, p, r: poly(s, p, r)), ('忠实污渍 or 起球分支', lambda s, p, r: faith(s, p, r) | p)):
    print('  B′ %-24s TP FP FN L = %s' % (k, score([f(s, p, r) for (_, s, p), r in zip(tbl2, rib)], y2)))

# ---------------------------------------------------------------- 色差分支推算
h('阶段 1 色差分支推算')
for wfp, wfn, tag in ((2, 1, '2:1'), (1, 1, '1:1')):
    lost = wfp * 18 - 10  # ΔL = wfn*lost - wfp*removed  (wfn=1)
    print('  %s: lost_tp=%d  边际精确率=%d/%d=%.4f  保本点=%.4f' % (tag, lost, lost, lost + 18, lost / (lost + 18), wfp / (wfp + wfn)))

# ---------------------------------------------------------------- 定理 1 手算例
h('定理 1：签名碰撞下界（8 案例，两个事实 → 加第三个读数）')
# 事实 A=直判题“有明显色差”, B=暖光/阴影；C=吊牌印字颜色与订单不同（1/0/U）
cases = [  # (号, A, B, C, y)
    (1, 1, 0, 1, 1), (2, 1, 0, 1, 1), (3, 1, 0, 1, 1), (4, 1, 0, 0, 0),
    (5, 1, 1, 'U', 1), (6, 1, 1, 0, 0), (7, 1, 1, 'U', 0), (8, 0, 1, 0, 0)]
def bound(keyf, wfp=2, wfn=1):
    cells = {}
    for c in cases:
        k = keyf(c); cells.setdefault(k, [0, 0]); cells[k][0 if c[4] else 1] += 1
    w = sum(min(wfn * a, wfp * b) for a, b in cells.values())
    unw = sum(a + b - max(a, b) for a, b in cells.values())
    return cells, w, unw
def brute(keyf, wfp=2, wfn=1, allow_unresolved=False):
    keys = sorted({keyf(c) for c in cases}, key=str); best = None
    opts = ['pos', 'neg'] + (['unres'] if allow_unresolved else [])
    for assign in itertools.product(opts, repeat=len(keys)):
        a = dict(zip(keys, assign)); L = 0
        for c in cases:
            d = a[keyf(c)]
            if c[4]: L += 0 if d == 'pos' else wfn
            else: L += wfp if d in ('pos', 'unres') else 0
        best = L if best is None else min(best, L)
    return best
for nm, kf in (('签名(A,B)', lambda c: (c[1], c[2])), ('签名(A,B,C)', lambda c: (c[1], c[2], c[3]))):
    cells, w, unw = bound(kf)
    print('  %s 格={格:[正,负]} %s' % (nm, cells))
    print('     加权下界 Σmin(1·n+,2·n−)=%d ; 不加权(ceiling 口径)=%d ; 穷举查表最优 L=%d ; 允许输出未决时最优 L=%d' % (w, unw, brute(kf), brute(kf, allow_unresolved=True)))
# 规则 A and not B 的成绩
pred = [c[1] == 1 and c[2] == 0 for c in cases]; yy = [c[4] for c in cases]
print('  规则 A and not B: TP FP FN L =', score(pred, yy))
pred = [(c[1] == 1 and c[2] == 0 and c[3] == 1) or False for c in cases]
print('  规则 A and not B and C (C 未定当否): TP FP FN L =', score(pred, yy))
pred = [c[3] == 1 for c in cases]
print('  规则 C 单独 (未定当否): TP FP FN L =', score(pred, yy))
# 案例标识列让下界归零
cells = {c[0]: 1 for c in cases}
print('  若签名含案例号: 每格 1 例 → 下界 0（CASE_IDENTIFYING_VIEW_BOUND 情形）')

# ---------------------------------------------------------------- 表达力
h('规则层表达力')
for k in (2, 3, 4, 5):
    print('  k=%d: 规则表数 2^(2^k) = %d ; 真值表行数 2^k = %d' % (k, 2 ** (2 ** k), 2 ** k))

# ---------------------------------------------------------------- 小世界 C
h('C 分解误差算术（复核 toys.out 的分解误差表）')
def two_end(e, m):
    fp = 1 - (1 - e) ** 2 - e * e / (m - 1)
    fn = 2 * (1 - e) * e / (m - 1) + e * e * (m - 2) / (m - 1) ** 2
    return fp, fn
def prec(pi, fpr, fnr): return pi * (1 - fnr) / (pi * (1 - fnr) + (1 - pi) * fpr)
for e in (0.05, 0.01, 0.002):
    fp, fn = two_end(e, 4)
    print('  e=%.3f FP率=%.4f FN率=%.4f 精确率@20%%=%.3f 精确率@1.5%%=%.3f' % (e, fp, fn, prec(.2, fp, fn), prec(.015, fp, fn)))
# 手算逐项：e=5%, m=4
e, m = 0.05, 4
print('  逐项 e=5%%: (1-e)^2=%.6f e^2/(m-1)=%.6f 2e(1-e)/(m-1)=%.6f e^2(m-2)/(m-1)^2=%.6f' % ((1-e)**2, e*e/(m-1), 2*e*(1-e)/(m-1), e*e*(m-2)/(m-1)**2))
fp, fn = two_end(.01, 4)
print('  e=1%%, π=1.5%%, 每千案: 正例 15 → TP=%.3f ; 负例 985 → FP=%.3f' % (15 * (1 - fn), 985 * fp))
pi = .015
print('  80%% 精确率门槛: FPR ≤ π/(4(1-π)) = %.6f ; 两端 e ≤ π/(8(1-π)) = %.6f ; 单端 e ≤ %.6f' % (pi/(4*(1-pi)), pi/(8*(1-pi)), pi/(4*(1-pi))))
print('  π=20%%: FPR ≤ %.4f ; 两端 e ≤ %.4f' % (.2/(4*.8), .2/(8*.8)))

h('k 个属性（订单端确定性，单端误差 e，m=4）')
def one_end_k(e, m, k):
    fpr = 1 - (1 - e) ** k
    fnr = (e / (m - 1)) * (1 - e) ** (k - 1)
    return fpr, fnr
for e in (0.01, 0.003):
    for k in (1, 2, 3, 5):
        fpr, fnr = one_end_k(e, 4, k)
        print('  e=%.3f k=%d: FPR=%.5f FNR=%.5f 精确率@1.5%%=%.3f 精确率@20%%=%.3f' % (e, k, fpr, fnr, prec(.015, fpr, fnr), prec(.2, fpr, fnr)))
print('  π=1.5%% 要 80%% 精确率的单属性 e 上限: ' + ', '.join('k=%d → %.5f' % (k, 1 - (1 - pi/(4*(1-pi))) ** (1/k)) for k in (1, 2, 3, 5)))

h('分解 vs 直判比较式')
def coef(pi, k, m): return (2 - pi) / (2 * k * (1 - pi) + pi / (m - 1))
for pi, k, m in ((.2, 1, 4), (.2, 3, 4), (.015, 1, 6), (.015, 3, 6), (.2, 1, 8)):
    print('  π=%.3f k=%d m=%d: 分解更优 ⇔ e < %.4f·e′' % (pi, k, m, coef(pi, k, m)))
# 命题 2.5：精确式与线性近似的夹逼 C̄ − k(k−1)e² ≤ C_分解 ≤ C̄，k=1 时取等
ratio = 0.0; ncheck = 0
for pi_ in (0.015, 0.2, 0.5):
    for k_ in (1, 2, 3, 5):
        for m_ in (2, 4, 6, 8):
            for e_ in (0.001, 0.01, 0.05, 0.2):
                fpr, fnr = one_end_k(e_, m_, k_)
                cdec = 2 * (1 - pi_) * fpr + pi_ * fnr
                cbar = 2 * (1 - pi_) * k_ * e_ + pi_ * e_ / (m_ - 1)
                assert cbar - k_ * (k_ - 1) * e_ ** 2 - 1e-15 <= cdec <= cbar + 1e-15
                if k_ == 1: assert abs(cdec - cbar) < 1e-15
                else: ratio = max(ratio, (cbar - cdec) / (k_ * (k_ - 1) * e_ ** 2))
                ncheck += 1
print('  夹逼 C̄−k(k−1)e² ≤ C_分解 ≤ C̄：%d 组参数全部成立（π∈{0.015,0.2,0.5}，k∈{1,2,3,5}，m∈{2,4,6,8}，e∈{0.001,0.01,0.05,0.2}），k=1 时相等；(C̄−C_分解)/(k(k−1)e²) 最大 %.3f' % (ncheck, ratio))
# 反例：对齐误差把 e 抬高
pi, k, m = .2, 1, 4
for e, ep in ((0.05, 0.03), (0.01, 0.03), (0.03, 0.03)):
    cd = e * (2 * k * (1 - pi) + pi / (m - 1)); cdir = ep * (2 - pi)
    print('  π=0.2,k=1,m=4, e=%.2f e′=%.2f: 每案期望代价 分解=%.4f 直判=%.4f 每百案 %.2f vs %.2f' % (e, ep, cd, cdir, 100*cd, 100*cdir))

h('连续色谱反例：按名字分箱再比较（订单端给出箱名，实物端读色相带噪）')
from statistics import NormalDist
N = NormalDist()
def bin_fpr_closed(m, sig): return m * sig * math.sqrt(2 / math.pi)
def bin_fpr_mc(m, sig, n=400000, seed=1):
    rnd = random.Random(seed); bad = 0
    for _ in range(n):
        t = rnd.random(); r = (t + rnd.gauss(0, sig)) % 1.0
        bad += int(t * m) != int(r * m)
    return bad / n
def bin_fnr_mc(m, sig, delta, n=400000, seed=2):
    """真不符：实物色相与订单色相相差 delta；订单端给出订单色相所在箱；看实物读数是否落进同一箱。"""
    rnd = random.Random(seed); miss = 0
    for _ in range(n):
        a = rnd.random(); t = (a + delta) % 1.0; r = (t + rnd.gauss(0, sig)) % 1.0
        miss += int(a * m) == int(r * m)
    return miss / n
for mm in (4, 8, 32):
    print('  m=%d σ=0.01: 误报 闭式≈%.4f 模拟=%.4f ; 真差 Δ=0.05 时漏报 模拟=%.4f' % (mm, bin_fpr_closed(mm, .01), bin_fpr_mc(mm, .01), bin_fnr_mc(mm, .01, .05)))

# ---------------------------------------------------------------- 抽检
h('概念保真抽检')
for n in (5, 8, 11, 14, 15, 30):
    print('  n=%d 零不纯: 双侧95%%上界=%.3f 单侧95%%上界=%.3f' % (n, 1 - 0.025 ** (1 / n), 1 - 0.05 ** (1 / n)))
print('  要单侧上界 ≤0.2 需 n ≥ %.2f → %d' % (math.log(.05) / math.log(.8), math.ceil(math.log(.05) / math.log(.8))))
print('  4/11 CP 95%%: [%.3f, %.3f] ; 点估计 %.3f' % (stats.beta.ppf(.025, 4, 8), stats.beta.ppf(.975, 5, 7), 4 / 11))
print('  8 例来自 2 个独立组(组内完全相关) → 有效 n=2: 单侧上界=%.3f 双侧=%.3f' % (1 - .05 ** .5, 1 - .025 ** .5))
for p in (0.1, 0.3, 0.5):
    print('  真不纯率 %.1f 时 5 例/8 例 抽检全纯的概率 = %.3f / %.3f' % (p, (1 - p) ** 5, (1 - p) ** 8))

# ---------------------------------------------------------------- 通信复杂度
h('通信复杂度透镜')
for mm in (4, 6, 12):
    print('  m=%d: 规范码长 log2 m = %.3f 比特 → 整数 %d 比特' % (mm, math.log2(mm), math.ceil(math.log2(mm))))
for t in (1, 7, 10):
    print('  公共随机内积协议重复 t=%d: x≠y 时误判相等的概率 2^-t = %.5f' % (t, 2 ** -t))

# ---------------------------------------------------------------- 练习 L2
h('练习 L2：尺码不符分支')
pi, m, e, u, ep = .015, 6, .003, .20, .03
cover = 1 - u
fpr = cover * e
tpr = cover * (1 - e / (m - 1))
pr = pi * tpr / (pi * tpr + (1 - pi) * fpr)
P, Nn = 1000 * pi, 1000 * (1 - pi)
TP, FP = P * tpr, Nn * fpr; FN = P - TP
print('  可读时: 负例误报 e=%.4f ; 正例漏报 e/(m-1)=%.5f' % (e, e / (m - 1)))
print('  FPR(全体负例)=%.5f  TPR=召回=%.6f  召回上限=%.2f  精确率=%.4f' % (fpr, tpr, cover, pr))
print('  每千案: 正 %.0f 负 %.0f ; TP=%.4f FP=%.4f FN=%.4f ; L=2FP+FN=%.4f' % (P, Nn, TP, FP, FN, 2 * FP + FN))
dTP, dFP = P * (1 - ep), Nn * ep; dFN = P - dTP
print('  直判 e′=3%%: TP=%.3f FP=%.3f FN=%.3f L=%.3f 精确率=%.4f' % (dTP, dFP, dFN, 2 * dFP + dFN, dTP / (dTP + dFP)))
print('  不加分支: L=FN=%.1f' % P)
print('  若不读出的吊牌不用 $default 兜底(未决留到出口): 未决负例 %.0f → 代价 %.0f ; 未决正例 %.0f 计 FN' % (Nn * u, 2 * Nn * u, P * u))
print('  分支边际精确率=%.4f ; 每千案相对不加分支省 %.3f ; 直判比不加分支多花 %.3f' % (TP / (TP + FP), P - (2 * FP + FN), (2 * dFP + dFN) - P))
# 若当作可读子人口（载体守卫后）发生率
print('  载体可见子人口内发生率仍为 1.5%%（不可读与是否不符独立）；每千案进入比较的案例 %.0f' % (1000 * cover))

# ---------------------------------------------------------------- 练习 L3
h('练习 L3：试读判读')
for f in (0.003, 0.0132, 0.03, 0.05, 0.10):
    print('  真实误报率 f=%.4f: 12 个保护案里出现≥1 个误标的概率=%.3f ; 36 次属性读取里≥1 次读错(e=f/3)概率=%.3f' % (f, 1 - (1 - f) ** 12, 1 - (1 - f / 3) ** 36))
for pi in (0.03, 0.05, 0.10):
    fmax = pi / (4 * (1 - pi))
    emax = 1 - (1 - fmax) ** (1 / 3)
    nreq = math.log(.05) / math.log(1 - emax)
    print('  假设 π=%.2f,k=3: FPR≤%.4f, 每属性 e≤%.4f ; 零错误证明到该水平需 %d 次独立属性读取' % (pi, fmax, emax, math.ceil(nreq)))
print('  check V8 22/5: 到双 80%% 需 +14 TP, 新增 FP ≤ 4 (36 TP 时 FP ≤ 9) → 新增边际精确率 ≥ %.4f' % (14 / 18))
for pi in (0.05,):
    fmax = pi / (4 * (1 - pi))
    print('  假设 π=%.2f,k=1(单属性分支): FPR=e≤%.4f ; 零错误证明到该水平需 %d 次独立读取' % (pi, fmax, math.ceil(math.log(.05) / math.log(1 - fmax))))
