"""教材各章共用的手算例子：全部数字在此一次算清，各章正文引用这里的输出。"""
import sys, math, itertools, random
from fractions import Fraction as Fr
from decimal import Decimal
sys.path.insert(0, str(__import__('pathlib').Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')) / 'cli' / 'iteration'))
import numpy as np
from scipy import stats, optimize, special

def h(title):
    print('\n' + '=' * 8 + ' ' + title + ' ' + '=' * 8)

# ------------------------------------------------------------------ Ch1
h('CH1 三值逻辑：8 案例，liable = D and not B')
T, F, U = 'T', 'F', 'U'
def k_not(a): return {T: F, F: T, U: U}[a]
def k_and(a, b):
    if a == F or b == F: return F
    if a == T and b == T: return T
    return U
def k_or(a, b):
    if a == T or b == T: return T
    if a == F and b == F: return F
    return U
cases = [(1, T, F, 1), (2, T, F, 1), (3, T, U, 1), (4, U, F, 1), (5, T, U, 0), (6, T, T, 0), (7, U, T, 0), (8, F, U, 0)]
def score(pred):
    tp = sum(1 for (i, d, b, y), p in zip(cases, pred) if p == T and y == 1)
    fp = sum(1 for (i, d, b, y), p in zip(cases, pred) if p == T and y == 0)
    fn = sum(1 for (i, d, b, y), p in zip(cases, pred) if p != T and y == 1)
    un = sum(1 for p in pred if p == U)
    return tp, fp, fn, un
kleene = [k_and(d, k_not(b)) for (i, d, b, y) in cases]
fill = [k_and(F if d == U else d, k_not(F if b == U else b)) for (i, d, b, y) in cases]
print('Kleene 输出 :', kleene, ' (TP,FP,FN,未决)=', score(kleene))
print('未知当否输出:', fill, ' (TP,FP,FN,未决)=', score(fill))
print('吸收(无需另一事实即可定值)的案例:', [i for (i, d, b, y) in cases if (d == F) or (b == T)])
print('重言式陷阱: c=U,X=T: (c and X) or (not c and X) =', k_or(k_and(U, T), k_and(k_not(U), T)), ' ; $if c then X else X = T（同值合流）')
print('分配律在 U/E 间失败的例子留给 A1 报告；此处只列 Kleene 表:')
for a in (T, F, U):
    print('  ', a, 'and', [(b, k_and(a, b)) for b in (T, F, U)], ' or', [(b, k_or(a, b)) for b in (T, F, U)])

# ------------------------------------------------------------------ Ch2
h('CH2 推理捷径计数与分解不等式')
states = list(itertools.product([0, 1], repeat=2))
def count(rule):
    maps = 0
    for assign in itertools.product(states, repeat=4):          # 每个世界状态映到一对概念读数
        if all(rule(*assign[i]) == rule(*states[i]) for i in range(4)): maps += 1
    return maps
print('Y=c1 or c2 : 与标签一致的确定性概念映射数 =', count(lambda a, b: a | b), '(其中 1 个是本意, 其余为推理捷径)')
print('Y=c1 and c2:', count(lambda a, b: a & b))
print('Y=c1 xor c2:', count(lambda a, b: a ^ b))
# 缺分支吸收：真规则 Y = stain or pilling；程序只有 stain 分支。10 案例。
tbl = [(1, 1, 0), (2, 1, 0), (3, 1, 0), (4, 0, 1), (5, 0, 1), (6, 1, 1), (7, 0, 0), (8, 0, 0), (9, 0, 0), (10, 0, 0)]
y = [s | p for (_, s, p) in tbl]
for name, reader in (('忠实读污渍', lambda s, p: s), ('吸收了起球的多义读数', lambda s, p: s | p)):
    pred = [reader(s, p) for (_, s, p) in tbl]
    tp = sum(a and b for a, b in zip(pred, y)); fp = sum(a and not b for a, b in zip(pred, y)); fn = sum((not a) and b for a, b in zip(pred, y))
    impure = sum(1 for (_, s, p), q in zip(tbl, pred) if q and not s)
    print('  %s: TP=%d FP=%d FN=%d  命中里不是污渍的=%d/%d' % (name, tp, fp, fn, impure, sum(pred)))
def decomp(e, m):
    fp = 1 - (1 - e) ** 2 - e * e / (m - 1)                    # 真一致却报不一致
    fn = 2 * (1 - e) * e / (m - 1) + e * e * (m - 2) / (m - 1) ** 2   # 真不一致却报一致
    return fp, fn
for e, m in ((0.05, 4), (0.01, 4), (0.002, 4)):
    fp, fn = decomp(e, m)
    for pi in (0.2, 0.015):
        prec = pi * (1 - fn) / (pi * (1 - fn) + (1 - pi) * fp)
        print('  双端各错 e=%.3f, m=%d: FP率=%.5f FN率=%.5f | 基础率 %.3f 时精确率=%.3f' % (e, m, fp, fn, pi, prec))
print('  双端误差下 80% 精确率要求 e ≲ π/(8(1−π)): π=0.015 →', 0.015 / (8 * 0.985), ' ; 单端(另一端精确) e ≲ π/(4(1−π)) →', 0.015 / (4 * 0.985))
print('  直接问关系(对称误差 e\') vs 单端分解 k 个属性: 分解更优 ⇔ e < e\'(2−π)/(2k(1−π)+π/(m−1)); π=0.2,k=1,m=4 → 系数', (2 - .2) / (2 * .8 + .2 / 3))
for n0 in (5, 8):
    print('  %d 例抽检 0 不纯: 双侧95%% CP 上界=%.3f, 单侧95%% 上界=%.3f' % (n0, 1 - 0.025 ** (1 / n0), 1 - 0.05 ** (1 / n0)))
print('  4/11 的 95% CP 区间:', [round(x, 3) for x in (stats.beta.ppf(0.025, 4, 8), stats.beta.ppf(0.975, 5, 7))])

# ------------------------------------------------------------------ Ch3
h('CH3 效应层级：调用数与可重放性')
print('惰性守卫节省: 41 vs 1020 →', 1 - 41 / 1020)
# 10 案例，守卫 g（已有读数）为真才读专项 r；g 真 3 例。
g = [1, 0, 0, 1, 0, 0, 0, 1, 0, 0]
print('eager 调用=10, lazy 调用=%d, 节省=%.0f%%' % (sum(g), 100 * (1 - sum(g) / 10)))
# 溯源多项式：3 事实 a,b,c；规则 R1 = a·b，R2 = a·c；输出 = R1 + R2（布尔半环）。
def out(a, b, c, r1=1, r2=1): return (a and b and r1) or (a and c and r2)
world = [(1, 1, 1, 1), (1, 1, 1, 1), (1, 1, 0, 1), (1, 0, 1, 0), (1, 1, 1, 0), (0, 1, 1, 0)]   # (a,b,c,label)
def L(r1, r2):
    fp = sum(1 for a, b, c, y in world if out(a, b, c, r1, r2) and not y); fn = sum(1 for a, b, c, y in world if (not out(a, b, c, r1, r2)) and y)
    return 2 * fp + fn
print('L(全)=%d  L(去R1)=%d  L(去R2)=%d  L(都去)=%d  → 单独遮蔽差值之和=%d, 同时遮蔽差值=%d' % (
    L(1, 1), L(0, 1), L(1, 0), L(0, 0), (L(0, 1) - L(1, 1)) + (L(1, 0) - L(1, 1)), L(0, 0) - L(1, 1)))

# ------------------------------------------------------------------ Ch4
h('CH4 信号检测：10 案例')
pos = [0.95, 0.85, 0.70, 0.40]; neg = [0.80, 0.60, 0.30, 0.20, 0.10, 0.05]
wins = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
print('AUC = %d/24 = %.4f' % (wins, wins / 24))
for tau in (0.90, 0.75, 0.65, 0.50, 0.35, 0.25):
    tp = sum(p >= tau for p in pos); fp = sum(n >= tau for n in neg)
    print('  tau=%.2f TP=%d FP=%d  P=%s R=%.2f  FPR=%.3f' % (tau, tp, fp, ('%.3f' % (tp / (tp + fp))) if tp + fp else '-', tp / 4, fp / 6))
se, fpr = 0.75, 1 / 6
for pi in (0.4, 0.2, 0.015):
    print('  tau=0.65 在基础率 %.3f 下精确率 = %.4f' % (pi, se * pi / (se * pi + fpr * (1 - pi))))
bins = [(0.1, 30, 0.10), (0.3, 20, 0.20), (0.5, 10, 0.40), (0.7, 20, 0.55), (0.9, 20, 0.60)]
ece = sum(n / 100 * abs(acc - conf) for conf, n, acc in bins)
print('ECE =', round(ece, 4), ' ; 口头 0.9 档真实正例率 0.60 → 判正的每例期望净代价 = 2·0.4 − 1·0.6 =', 2 * .4 - .6)
print('2:1 代价下的贝叶斯阈值 = w_FP/(w_FP+w_FN) =', Fr(2, 3))
for pi, lab in ((0.2, '整体 20%'), (44 / 224, 'check 实际 19.6%'), (0.015, '稀疏机制 1.5%')):
    fpr_max = 0.8 * pi / (4 * (1 - pi))
    d = stats.norm.ppf(0.8) + stats.norm.ppf(1 - fpr_max)
    print('  双80%% @ %s: 需 FPR ≤ %.5f, 等方差双正态 d\' ≥ %.3f, AUC ≥ %.4f' % (lab, fpr_max, d, stats.norm.cdf(d / math.sqrt(2))))
print('  Se=0.9,Sp=0.95,π=1.5% 精确率 =', round(.9 * .015 / (.9 * .015 + .05 * .985), 4), ' ; Sp=0.99 →', round(.9 * .015 / (.9 * .015 + .01 * .985), 4))
def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else stats.beta.ppf(a / 2, k, n - k + 1); hi = 1.0 if k == n else stats.beta.ppf(1 - a / 2, k + 1, n - k)
    return round(lo, 3), round(hi, 3)
def wilson(k, n, z=1.959964):
    p = k / n; c = (p + z * z / (2 * n)) / (1 + z * z / n); w = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return round(c - w, 3), round(c + w, 3)
for name, k in (('P0', 18), ('V8', 22), ('V6', 26)):
    print('  check 召回 %s %d/44=%.4f  CP=%s  Wilson=%s' % (name, k, k / 44, cp(k, 44), wilson(k, 44)))
for name, tp, fp in (('P0', 18, 4), ('V8', 22, 5), ('V6', 26, 5)):
    print('  check 精确率 %s %d/%d=%.4f CP=%s' % (name, tp, tp + fp, tp / (tp + fp), cp(tp, tp + fp)))
print('  一个正例 = %.4f 个召回百分点' % (100 / 44))

# ------------------------------------------------------------------ Ch5
h('CH5 Blackwell：两个三档读数')
lv = ['L', 'M', 'H']; pp = dict(L=.2, M=.3, H=.5); pn = dict(L=.6, M=.3, H=.1)
cells = {(a, b): (pp[a] * pp[b], pn[a] * pn[b]) for a in lv for b in lv}
def rule(sel):
    return round(sum(cells[c][0] for c in sel), 4), round(sum(cells[c][1] for c in sel), 4)
HH = [('H', 'H')]; HM = [('H', 'M'), ('M', 'H')]; HL = [('H', 'L'), ('L', 'H')]; MM = [('M', 'M')]
print('AND(=H)  TPR,FPR =', rule(HH))
print('OR(=H)   TPR,FPR =', rule(HH + HM + HL))
print('AND(≥M)  TPR,FPR =', rule(HH + HM + MM))
print('LR≥5     TPR,FPR =', rule(HH + HM))
print('LR≥5 + (H,L) TPR,FPR =', rule(HH + HM + [('H', 'L')]))
print('0.8^k:', [round(0.8 ** k, 3) for k in (1, 2, 3, 4)])
pi = 0.2
def post(c): return pi * cells[c][0] / (pi * cells[c][0] + (1 - pi) * cells[c][1])
print('后验: HH=%.4f HM=%.4f HL=%.4f MM=%.4f' % (post(('H', 'H')), post(('H', 'M')), post(('H', 'L')), post(('M', 'M'))))
single = {a: pi * pp[a] / (pi * pp[a] + (1 - pi) * pn[a]) for a in lv}
print('单读数后验:', {k: round(v, 4) for k, v in single.items()})
def bayes_risk(parts):
    """parts: 一组互斥的格子集合（信号）；每个信号上取代价较小的动作。代价 FP=2, FN=1。"""
    r = 0
    for sel in parts:
        p1 = pi * sum(cells[c][0] for c in sel); p0 = (1 - pi) * sum(cells[c][1] for c in sel)
        r += min(2 * p0, 1 * p1)                                    # 判正的代价 2·p0；判负的代价 p1
    return r
allc = list(cells)
print('贝叶斯风险(每案, 2:1): 无信息=%.4f  两读数原值=%.4f' % (min(2 * (1 - pi), pi), bayes_risk([[c] for c in allc])))
hi_m = lambda a: a in ('M', 'H'); hi_h = lambda a: a == 'H'
for name, f in (('各自按≥M硬化', hi_m), ('各自按=H硬化', hi_h)):
    parts = {}
    for c in allc: parts.setdefault((f(c[0]), f(c[1])), []).append(c)
    print('  %s 后的贝叶斯风险=%.4f' % (name, bayes_risk(list(parts.values()))))
print('  代价改为 1:1 时: 原值=%.4f, 按=H硬化=%.4f, 按≥M硬化=%.4f' % tuple(
    sum(min((1 - pi) * sum(cells[c][1] for c in sel), pi * sum(cells[c][0] for c in sel)) for sel in parts)
    for parts in ([[c] for c in allc],
                  list({k: [c for c in allc if (hi_h(c[0]), hi_h(c[1])) == k] for k in {(hi_h(c[0]), hi_h(c[1])) for c in allc}}.values()),
                  list({k: [c for c in allc if (hi_m(c[0]), hi_m(c[1])) == k] for k in {(hi_m(c[0]), hi_m(c[1])) for c in allc}}.values()))))
# 胶囊线性净分的精确性：外观 A = T ∪ C（C ⊆ A），校准读数 → P(T)=P(A)−P(C)
print('胶囊: 干扰嵌套于目标外观时 P(A)−P(C) 即 P(T)；互斥且读数相容时不需惩罚；帐篷: y_e=.5,slack=.1: y_t=.70→net=%.2f, y_t=.90→net=%.2f' % (
    min(.70, .6) - max(0, .70 - .5 - .1), min(.90, .6) - max(0, .90 - .5 - .1)))

# ------------------------------------------------------------------ Ch6
h('CH6 标注者：票数直方图与相关读数')
hist = np.array([534, 25, 31, 14, 16, 140], float); N = hist.sum(); ks = np.arange(6)
def mix_pmf(ws, ths):
    return sum(w * stats.binom.pmf(ks, 5, t) for w, t in zip(ws, ths))
def g2(pmf):
    e = N * pmf; return 2 * float(np.sum(hist * np.log(hist / e)))
def fit(nll, x0, bounds):
    best = None
    for _ in range(40):
        s = [random.uniform(*b) for b in bounds]
        r = optimize.minimize(nll, s, bounds=bounds, method='L-BFGS-B')
        if best is None or r.fun < best.fun: best = r
    return best
random.seed(7)
r2 = fit(lambda x: -float(np.sum(hist * np.log(mix_pmf([x[0], 1 - x[0]], [x[1], x[2]]) + 1e-300))), None, [(0.01, 0.99), (1e-4, 0.5), (0.5, 1 - 1e-4)])
pm = mix_pmf([r2.x[0], 1 - r2.x[0]], [r2.x[1], r2.x[2]])
print('二类条件独立(3 参数, df=2): w_neg=%.4f th_neg=%.4f th_pos=%.4f  G2=%.1f  p=%.2e' % (r2.x[0], r2.x[1], r2.x[2], g2(pm), stats.chi2.sf(g2(pm), 2)))
print('   期望计数:', np.round(N * pm, 1), ' 实测:', hist.astype(int))
def nll3(x):
    w0, w1, e, a = x
    if w0 + w1 >= 1: return 1e9
    return -float(np.sum(hist * np.log(mix_pmf([w0, w1, 1 - w0 - w1], [e, 1 - e, a]) + 1e-300)))
r3 = fit(nll3, None, [(0.3, 0.9), (0.05, 0.4), (1e-4, 0.2), (0.05, 0.95)])
w0, w1, e, a = r3.x; pm3 = mix_pmf([w0, w1, 1 - w0 - w1], [e, 1 - e, a])
print('三类·对称清晰类(4 参数, df=1): 清晰负=%.4f 清晰正=%.4f 模糊=%.4f  e=%.4f  模糊类单人判正率=%.4f  G2=%.2f p=%.3f' % (w0, w1, 1 - w0 - w1, e, a, g2(pm3), stats.chi2.sf(g2(pm3), 1)))
print('   期望计数:', np.round(N * pm3, 1))
print('   注: 不加约束的三类模型有 5 个自由参数 = 直方图自由度 5，属饱和模型，拟合好不构成证据')
tot = (ks * hist).sum(); maj = (ks * hist)[3:].sum()
print('可交换假设下单人对多数决的精确率 = %d/%d = %.4f ; 实测 49/62 = %.4f' % (maj, tot, maj / tot, 49 / 62))
print('争议案 86/760 = %.4f ; 净水 674 = 534+140 ; 正例占比 140/674=%.4f' % (86 / 760, 140 / 674))
rho = 0.683
print('有效独立票数 k/(1+(k-1)ρ):', {k: round(k / (1 + (k - 1) * rho), 3) for k in (2, 3, 5, 10)}, ' 上限 1/ρ=%.3f' % (1 / rho))
p = 0.8; ind3 = p ** 3 + 3 * p * p * (1 - p)
print('3 读员多数决: 独立=%.4f ; 共同盲区(ρ=0.683)=%.4f ; 无穷多读员上限=%.4f ; 错误地板 ρ(1−p)=%.4f' % (ind3, rho * p + (1 - rho) * ind3, rho * p + (1 - rho), rho * (1 - p)))
d1 = math.sqrt(2) * stats.norm.ppf(0.606)
print('等方差双正态: 单题 AUC 0.606 → d\'=%.4f ; 两题平均(相关 ρ): ρ=0 → %.4f, ρ=0.683 → %.4f, ρ=1 → %.4f' % (
    d1, stats.norm.cdf(d1 / math.sqrt(2) * math.sqrt(2 / 1)), stats.norm.cdf(d1 / math.sqrt(2) * math.sqrt(2 / (1 + rho))), 0.606))
se_auc = math.sqrt((0.606 * (1 - 0.606) + (96 - 1) * (0.606 / (2 - 0.606) - 0.606 ** 2) + (354 - 1) * (2 * 0.606 ** 2 / (1 + 0.606) - 0.606 ** 2)) / (96 * 354))
print('Hanley–McNeil: AUC=0.606, 96 正/354 负 的标准误 ≈ %.4f' % se_auc)

# ------------------------------------------------------------------ Ch7
h('CH7 泛化与 MDL')
p9 = sum(math.comb(10, k) for k in (9, 10)) / 1024
print('瞎猜学生: 单人≥9/10 概率=%.5f ; 100 人里最好者≥9 的概率=%.4f' % (p9, 1 - (1 - p9) ** 100))
def two_part(bits, n, k): return bits + math.log2(math.comb(n, k)) + math.log2(n + 1)
for n, errs in ((8, (3, 2, 0)), (80, (30, 20, 0))):
    print('  n=%d 两段码总长: h0(2 比特,%d 错)=%.2f  hA(12 比特,%d 错)=%.2f  hB(30 比特,%d 错)=%.2f' % (
        n, errs[0], two_part(2, n, errs[0]), errs[1], two_part(12, n, errs[1]), errs[2], two_part(30, n, errs[2])))
def occam(bits, n, delta=0.05, two=False): return math.sqrt((bits * math.log(2) + math.log((2 if two else 1) / delta)) / (2 * n))
for Kb in (4928, 4840, 88):
    print('  K=%d 字节=%d 比特, n=450: Occam 偏差上界(单侧 δ=.05)=%.3f' % (Kb, 8 * Kb, occam(8 * Kb, 450)))
print('  n=450 时要界 ≤0.10 的最大描述长度 = %.2f 比特(单侧) / %.2f 比特(双侧)' % ((0.01 * 900 - math.log(20)) / math.log(2), (0.01 * 900 - math.log(40)) / math.log(2)))
print('  有限类: |H|=81000, n=450, δ=.05 →', round(math.sqrt((math.log(81000) + math.log(20)) / 900), 4))
cands = [('Pa', 30, 4900), ('Pb', 31, 4700), ('Pc', 33, 4500), ('Pd', 29, 5200)]
for eps in (0, 1, 2, 4):
    lmin = min(c[1] for c in cands); win = [c for c in cands if c[1] <= lmin + eps]
    print('  风险窗口 ε=%d: 窗口内 %s → 取 K 最小 = %s' % (eps, [c[0] for c in win], min(win, key=lambda c: c[2])[0]))
rng = np.random.default_rng(11)
for m in (10, 50, 200):
    rec = rng.binomial(96, 38 / 96, size=(200000, m)).max(axis=1) / 96
    print('  %d 个与 P0 同水平(真召回 0.396)的候选里, visible 上最好者的召回虚高 = %+.1fpp' % (m, 100 * (rec.mean() - 38 / 96)))
print('  ITERATION_DESIGN §8.4 复核 P(Bin(n,0.7)/n ≤ 0.7−g):')
for n in (30, 60, 100, 200):
    print('    n=%d: g=0.10 → %.4f ; g=0.05 → %.4f' % (n, stats.binom.cdf(math.floor(round((0.7 - 0.10) * n, 9)), n, 0.7), stats.binom.cdf(math.floor(round((0.7 - 0.05) * n, 9)), n, 0.7)))

# ------------------------------------------------------------------ Ch8
h('CH8 自适应数据分析')
def bound(bits, n, delta=0.05): return math.sqrt((bits * math.log(2) + math.log(2 / delta)) / (2 * n))
print('非自适应 12 个预定问题 (Hoeffding+联合界): n=224 → ±%.3f ; 44 正例 → ±%.3f' % (math.sqrt(math.log(2 * 12 / 0.05) / 448), math.sqrt(math.log(2 * 12 / 0.05) / 88)))
for lab, bits in (('12 问×1 比特', 12), ('12 问×log2(20)=4.32 比特', 12 * math.log2(20)), ('12 问×log2(5·2·4786)=15.55 比特(加上免费的落差二分)', 12 * math.log2(5 * 2 * 4786))):
    print('  记录长度界 %s: B=%.1f 比特 → n=224: ±%.3f ; 44 正例: ±%.3f' % (lab, bits, bound(bits, 224), bound(bits, 44)))
print('  落差的不同取值: sim/a2/verify_gap_probe 计 4786 种 → log2 =', round(math.log2(4786), 2), '；精确值已决定“落差是否在限内”那 1 比特，故每问 log2(5·2·4786) =', round(math.log2(5 * 2 * 4786), 2))
# 留出集攻击：n=224 个标签，k 个随机分类器，各得 1 比特反馈(准确率>0.5?)，对通过者做多数表决
def attack(n, k, trials=4000, full=False, rng=np.random.default_rng(5)):
    out = []
    for _ in range(trials):
        y = rng.integers(0, 2, n); preds = rng.integers(0, 2, (k, n))
        acc = (preds == y).mean(axis=1)
        keep = acc > 0.5
        votes = np.where(keep[:, None], preds, 1 - preds).sum(axis=0)       # 未通过者取反
        final = (votes * 2 > k).astype(int)
        tie = votes * 2 == k
        final[tie] = rng.integers(0, 2, tie.sum())
        out.append((final == y).mean())
    return float(np.mean(out))
for k in (12, 50, 200):
    print('  攻击: n=224, k=%d 次 1 比特查询 → 最终分类器在留出集上的准确率 = %.3f (真实准确率 0.500)' % (k, attack(224, k)))
print('  同一攻击打在 44 个正例上(k=12): 召回虚高到 %.3f' % attack(44, 12))
import judge as J
entry = {'fit': {'tp': 41, 'fp': 8, 'fn': 55}, 'judged': {'tp': 22, 'fp': 5, 'fn': 22}}
try:
    gaps = J.exact_gaps(entry)
    print('  exact_gaps(V8 visible vs check) =', gaps)
except Exception as ex:
    print('  exact_gaps 调用失败:', repr(ex))

# ------------------------------------------------------------------ Ch9
h('CH9 约束优化')
import choose as C
A, B, Cc = (7, 0, 3), (8, 2, 2), (10, 3, 0)            # (TP, FP, FN), N_pos=10
for name, (tp, fp, fn) in (('A', A), ('B', B), ('C', Cc)):
    print('  %s: P=%.3f R=%.2f  L=2FP+FN=%d  F1=%.4f  可行(0.8/0.8)=%s' % (name, tp / (tp + fp), tp / 10, 2 * fp + fn, 2 * tp / (2 * tp + fp + fn), tp / (tp + fp) >= .8 and tp / 10 >= .8))
ws = np.linspace(0.01, 20, 20000)
best = {('A', 'B', 'C')[int(np.argmin([w * 0 + 3, w * 2 + 2, w * 3 + 0]))] for w in ws}
print('  扫 w∈(0,20] 的加权和 w·FP+FN 选中的点集合:', sorted(best), ' (B 从不被选中; 线段 AC 在 FP=2 处 FN=%.2f < 2)' % (3 - 2 * 3 / 3))
print('  check 上: 精确率≥0.8 ⇔ 4·FP+FN ≤ 44 ; 召回≥0.8 ⇔ FN ≤ 8 (TP≥36)。visible: TP≥77, FP≤floor(TP/4)')
for lab, tp, fp, npos in (('visible P0', 38, 7, 96), ('check P0', 18, 4, 44), ('visible V8', 41, 8, 96), ('check V8', 22, 5, 44), ('visible V6', 49, 7, 96), ('check V6', 26, 5, 44)):
    need = math.ceil(0.8 * npos) - tp; allow = (tp + need) // 4 - fp
    print('  %s %d/%d: 需 +%d TP, 最多 +%d FP → 新增部分边际精确率 ≥ %s = %.4f' % (lab, tp, fp, need, allow, Fr(need, need + allow), need / (need + allow)))
x = Fr(4 * 7 - 38, 1) / (Fr(1, 1) - Fr(4, 3))
print('  P0 visible 只加 75%% 分支: 7+x/3 ≤ (38+x)/4 ⇒ x ≤ %s → TP ≤ %s, 召回 ≤ %.4f' % (-x if x < 0 else x, 38 + abs(x), (38 + abs(x)) / 96))
print('  2:1 的保本边际精确率 = 2/3 ; 精确率门槛线的斜率 = p0/(1−p0) = 4 ; 若要两者保本点一致需 w_FP:w_FN = 4:1')
print('  V6 visible 87.50%%/51.04%%: %.4f / %.4f ; L: P0 vis %d, chk %d; V8 vis %d, chk %d; V6 vis %d, chk %d' % (49 / 56, 49 / 96, 2 * 7 + 58, 2 * 4 + 26, 2 * 8 + 55, 2 * 5 + 22, 2 * 7 + 47, 2 * 5 + 18))
# 真实规模的不被支撑可行点
pts = {'A': (60, 0), 'X': (78, 19), 'C': (96, 30)}                 # (TP,FP), N_pos=96
for nme, (tp, fp) in pts.items():
    print('  规模例 %s: TP=%d FP=%d P=%.3f R=%.3f L=%d' % (nme, tp, fp, tp / (tp + fp), tp / 96, 2 * fp + 96 - tp))
sel = {min(pts, key=lambda k: w * pts[k][1] + (96 - pts[k][0])) for w in ws}
print('  加权和选中的集合:', sorted(sel))

# ------------------------------------------------------------------ Ch10
h('CH10 模块选择')
M = {'M1': (set(range(1, 9)), {'a'}), 'M2': (set(range(1, 7)) | {9}, {'b'}), 'M3': (set(range(10, 16)), {'c', 'd'}),
     'M4': (set(range(16, 22)), {'c', 'd'}), 'M5': ({22, 23, 24}, {'e'})}
def un(names):
    t = set().union(*[M[n][0] for n in names]) if names else set(); f = set().union(*[M[n][1] for n in names]) if names else set()
    return len(t), len(f)
print('  单独精确率:', {n: round(len(t) / (len(t) + len(f)), 3) for n, (t, f) in M.items()})
order = sorted(M, key=lambda n: -len(M[n][0]) / (len(M[n][0]) + len(M[n][1])))
chosen, spent = [], 0
for n in order:
    if spent + len(M[n][1]) <= 4: chosen.append(n); spent += len(M[n][1])
print('  单独口径贪心(按各自精确率排序、各自 FP 记账):', chosen, un(chosen))
chosen = []
while True:
    cur = un(chosen); best = None
    for n in M:
        if n in chosen: continue
        nt, nf = un(chosen + [n]); dt, df = nt - cur[0], nf - cur[1]
        if nf > 4 or dt == 0: continue
        key = (dt / df if df else float('inf'), dt)
        if best is None or key > best[0]: best = (key, n)
    if best is None: break
    chosen.append(best[1])
print('  增量贪心:', chosen, un(chosen))
exact = max((s for r in range(1, 6) for s in itertools.combinations(M, r) if un(list(s))[1] <= 4), key=lambda s: un(list(s))[0])
print('  精确枚举:', exact, un(list(exact)), ' 精确率=%.3f' % (un(list(exact))[0] / sum(un(list(exact)))))
print('  最小并集反例: A={t1..t4,fA}, B={t1..t4,fB}: 各 4/5=0.8, 并集 4/6=%.3f' % (4 / 6))
def loo_shap(units, w=lambda c: 1 if c.startswith('t') else -2):
    allc = set().union(*units.values()); mult = {c: sum(c in u for u in units.values()) for c in allc}
    v = lambda names: sum(w(c) for c in set().union(*[units[n] for n in names])) if names else 0
    loo = {n: v(list(units)) - v([m for m in units if m != n]) for n in units}
    shap = {n: float(sum(Fr(w(c), mult[c]) for c in units[n])) for n in units}
    return v(list(units)), loo, shap
ex1 = {'A': {'t1', 't2', 't3', 't4', 't5', 't6', 'fA'}, 'B': {'t1', 't2', 't3', 't4', 't5', 't6', 'fB'}}
ex2 = {'A': {'t1', 't2', 'f1', 'f2'}, 'B': {'t3', 't4', 'f1', 'f2'}}
for nm, ex in (('例1 共享6TP各1私有FP', ex1), ('例2 各2私有TP共享2FP', ex2)):
    print('  %s: v(全)=净收益 %s, 留一=%s, Shapley=%s' % ((nm,) + loo_shap(ex)))
print('  中位分数(mediant): (a+c)/(b+d) 介于 a/b 与 c/d 之间 → 逐步增量都≥0.8 则并集≥0.8')
rng = np.random.default_rng(3)
for prec in (0.75, 0.80, 0.85, 0.90):
    hits = rng.poisson(4.5 / prec, size=(200000, 5)); tp = rng.binomial(hits, prec); fp = hits - tp
    TP = 18 + tp.sum(axis=1); FP = 4 + fp.sum(axis=1)
    TPc = np.minimum(TP, 44)
    print('  5 个真实精确率 %.2f 的模块(各期望 +4.5 TP)并入检查集 P0: P(精确率≥0.8)=%.3f  P(双80%%)=%.3f' % (prec, (TPc / (TPc + FP) >= 0.8).mean(), ((TPc / (TPc + FP) >= 0.8) & (TPc >= 36)).mean()))

# ------------------------------------------------------------------ Ch11
h('CH11 序贯检验与信息价值')
for q in (0.01, 0.015, 0.03, 0.05):
    seq = [48, 96, 192, 90]; alive = 1.0; killed = 0.0
    for b in seq:
        z = (1 - q) ** b; killed += alive * z; alive *= (1 - z)
    print('  发生率 %.3f: 48 例零命中=%.3f ; 见到≥1 例(95%%)需 n=%d ; 翻倍序列(48,96,192,90)遇零即停被误杀=%.3f' % (q, (1 - q) ** 48, math.ceil(math.log(0.05) / math.log(1 - q)), killed))
print('  0/48 的单侧 95%% 上界 = %.4f (三法则 3/48=%.4f)' % (1 - 0.05 ** (1 / 48), 3 / 48))
print('  载体占 10%% 且正例都在载体内: 载体内发生率 15%% ; 路由抽 24 例零命中 = %.4f ; 每命中调用: 随机 %.1f, 路由 %.1f' % (0.85 ** 24, 1 / 0.015, 1 / 0.15))
def sprt(p0, p1, a=0.1, b=0.1, trials=200000, rng=np.random.default_rng(9)):
    up, lo = math.log((1 - b) / a), math.log(b / (1 - a)); s1, s0 = math.log(p1 / p0), math.log((1 - p1) / (1 - p0))
    res = {}
    for truth in (p0, p1):
        n_tot = 0; acc1 = 0
        for _ in range(20000):
            llr = 0.0; n = 0
            while lo < llr < up:
                llr += s1 if rng.random() < truth else s0; n += 1
            n_tot += n; acc1 += llr >= up
        res[truth] = (n_tot / 20000, acc1 / 20000)
    wald1 = ((1 - b) * up + b * lo) / (p1 * s1 + (1 - p1) * s0); wald0 = (a * up + (1 - a) * lo) / (p0 * s1 + (1 - p0) * s0)
    return up, lo, s1, s0, res, wald0, wald1
for p0, p1 in ((0.5, 0.8), (0.6, 0.8), (2 / 3, 0.8)):
    up, lo, s1, s0, res, w0, w1 = sprt(p0, p1)
    print('  SPRT %.3f vs %.2f: 上界 %.3f 下界 %.3f; 每个 TP %+.4f, 每个 FP %+.4f; Wald 近似 E[N|H0]=%.1f E[N|H1]=%.1f; 模拟 E[N|H0]=%.1f(误收 %.3f) E[N|H1]=%.1f(接受 %.3f)' % (
        p0, p1, up, lo, s1, s0, w0, w1, res[p0][0], res[p0][1], res[p1][0], res[p1][1]))
print('  visible 全集稀疏机制期望命中 = 450×1.5%% = %.2f' % (450 * 0.015))
print('  Beta(1,1) 先验, +2TP/0FP → Beta(3,1): 均值=%.3f, P(π>2/3)=%.4f, P(π>0.8)=%.4f' % (3 / 4, 1 - (2 / 3) ** 3, 1 - 0.8 ** 3))
def betabin(n, s, a, b): return math.comb(n, s) * special.beta(a + s, b + n - s) / special.beta(a, b)
val_now = max(0, 3 * 0.75 - 2); val_info = 0
for s in range(5):
    m = (3 + s) / 8; pr = betabin(4, s, 3, 1); val_info += pr * max(0, 3 * m - 2)
    print('    再读 4 个命中, 其中 %d 个 TP: 概率 %.4f, 后验均值 %.3f, 每命中净收益 max(0,3m−2)=%.3f' % (s, pr, m, max(0, 3 * m - 2)))
print('  立即决策的每命中价值=%.4f ; 先读 4 例再决策=%.4f ; EVSI=%.4f/未来命中' % (val_now, val_info, val_info - val_now))
print('  符号检验: 3 改对 0 改错 单侧 p=%.4f ; 5 改对 0 改错 p=%.4f ; 2:0 双侧 p=%.2f' % (0.5 ** 3, 0.5 ** 5, 2 * 0.25))
peek = []
rng = np.random.default_rng(1)
for looks in (1, 5, 10, 20):
    x = rng.normal(size=(100000, looks * 20)); cs = np.cumsum(x, axis=1)
    idx = (np.arange(1, looks + 1) * 20) - 1
    z = cs[:, idx] / np.sqrt(idx + 1)
    peek.append(((np.abs(z) > 1.96).any(axis=1)).mean())
print('  偷看 1/5/10/20 次(每次按 α=.05 双侧检验)的总体误报率:', [round(float(p), 3) for p in peek])

# ------------------------------------------------------------------ Ch12
h('CH12 归因与自进化')
q00, q10, q01, q11 = 30, 29, 31, 24
print('  2×2: 交互 I=(q11−q01)−(q10−q00)=%d ; Shapley 题=%.1f 规=%.1f ; 合计=%d' % ((q11 - q01) - (q10 - q00), 0.5 * ((q10 - q00) + (q11 - q01)), 0.5 * ((q01 - q00) + (q11 - q10)), q11 - q00))
print('  踏脚石: mp\'≥0.8 ⇔ η ≥ 1 − σ·q0/(4(1−q0)):', {(q0, s): round(1 - s * q0 / (4 * (1 - q0)), 3) for q0 in (0.4, 0.5, 0.625) for s in (1.0, 0.9)})
print('  surfaceResidue +5TP/+3FP: 精确率 %.3f, ΔL=%+d ; 剔 2 个 FP 后 5/6=%.3f, ΔL=%+d' % (5 / 8, 2 * 3 - 5, 5 / 6, 2 * 1 - 5))
print('  召回 +9.09pp = %d 个检查集正例 (4/44=%.4f)' % (4, 4 / 44))
def dflt(v, if_unknown): return if_unknown if v == U else v
A_, B_, G_ = U, F, F
before = dflt(k_or(A_, B_), T); after = dflt(k_or(k_and(A_, G_), B_), T)
print('  AND 守卫反例: $default(A or B, if_unknown:true), A=U,B=F: %s ; 给 A 加守卫 G=F 后 $default((A and G) or B): %s' % (before, after))
print('  V8 vs V6 (check): 22/5/22 vs 26/5/18 ; 调用 2240 vs 2618 ; P0 815')
