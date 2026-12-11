"""第 4 章全部新增数字的核算脚本。运行：python3 -B ch04.py > ch04.out"""
import itertools
import math
import sys
from fractions import Fraction as Fr

from scipy import stats

sys.path.insert(0, str(__import__('pathlib').Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）'))))
from cli.iteration.probe_matrix import question_summary  # 仓库的 roc_auc 实现
from cli.iteration.choose import price  # 仓库的门槛价格


def h(t):
    print('\n======== %s ========' % t)


def auc_pairs(pos, neg):
    w = sum(Fr(1) if p > n else (Fr(1, 2) if p == n else Fr(0)) for p in pos for n in neg)
    return w, len(pos) * len(neg)


def repo_auc(pos, neg):
    col = {('p%d' % i): {'yes': s, 'no': 1 - s, 'unknown': 0} for i, s in enumerate(pos)}
    col.update({('n%d' % i): {'yes': s, 'no': 1 - s, 'unknown': 0} for i, s in enumerate(neg)})
    labels = {k: k.startswith('p') for k in col}
    return question_summary(col, labels, {})['roc_auc']


def prec(pi, se, fpr):
    return pi * se / (pi * se + (1 - pi) * fpr)


def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else stats.beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else stats.beta.ppf(1 - a / 2, k + 1, n - k)
    return round(float(lo), 3), round(float(hi), 3)


def cp_lower_one_sided(k, n, a=0.05):
    return 0.0 if k == 0 else float(stats.beta.ppf(a, k, n - k + 1))


def wald(k, n, z=1.959964):
    p = k / n
    w = z * math.sqrt(p * (1 - p) / n)
    return p - w, p + w


def wald_coverage(n, p):
    return sum(stats.binom.pmf(k, n, p) for k in range(n + 1)
               if wald(k, n)[0] <= p <= wald(k, n)[1])


def cp_coverage(n, p):
    return sum(stats.binom.pmf(k, n, p) for k in range(n + 1)
               if cp(k, n)[0] - 1e-9 <= p <= cp(k, n)[1] + 1e-9)


# ------------------------------------------------------------------ 小世界 A
h('小世界 A')
posA = [0.95, 0.85, 0.70, 0.40]
negA = [0.80, 0.60, 0.30, 0.20, 0.10, 0.05]
w, n = auc_pairs(posA, negA)
print('AUC(数对) = %s/%d = %.4f ; 仓库 probe_matrix.roc_auc = %.4f' % (w, n, w / n, repo_auc(posA, negA)))
print('输掉的数对:', [(p, q) for p in posA for q in negA if p < q])
print('每个正例赢的负例数:', [sum(p > q for q in negA) for p in posA])
# ROC 阶梯
pts = []
allc = sorted([(s, 1) for s in posA] + [(s, 0) for s in negA], reverse=True)
tp = fp = 0
pts.append((0, 0))
for s, y in allc:
    tp += y; fp += 1 - y
    pts.append((Fr(fp, 6), Fr(tp, 4)))
print('ROC 顶点(FPR,TPR):', [(str(a), str(b)) for a, b in pts])
area = sum((pts[i + 1][0] - pts[i][0]) * pts[i + 1][1] for i in range(len(pts) - 1))
print('阶梯面积 =', area, float(area))
# 逐阈值 L=2FP+FN
print('逐阈值 L=2FP+FN (n=10):')
for tau in (1.00, 0.90, 0.75, 0.65, 0.50, 0.35, 0.25, 0.0):
    tpc = sum(p >= tau for p in posA); fpc = sum(q >= tau for q in negA)
    print('  tau=%.2f TP=%d FP=%d FN=%d L=%d' % (tau, tpc, fpc, 4 - tpc, 2 * fpc + 4 - tpc))
print('等代价线斜率 (1-pi)wFP/(pi wFN) at pi=0.4:', (0.6 * 2) / (0.4 * 1))
print('  (0,1/4)->(1/6,3/4) 斜率 =', (Fr(3, 4) - Fr(1, 4)) / Fr(1, 6))
print('pi=0.2, 2:1 时最优切线斜率 =', 0.8 * 2 / (0.2 * 1))
# 基础率
for pi in (0.4, 0.2, 0.015):
    a = pi * 0.75; b = (1 - pi) / 6
    print('  pi=%.3f  pi*Se=%.5f (1-pi)*FPR=%.5f  Prec=%.4f' % (pi, a, b, a / (a + b)))
print('  每 1000 例: pi=0.2 -> TP=%.1f FP=%.1f ; pi=0.015 -> TP=%.2f FP=%.2f' % (
    200 * .75, 800 / 6, 15 * .75, 985 / 6))
# 提高阈值反而降低精确率（mediant）
print('tau 0.65->0.75: 剔除带 {0.70(正)} 的边际精确率 1.0 > 当前 0.75 -> 精确率 0.75 -> %.3f' % (2 / 3))

# ------------------------------------------------------------------ 小世界 A'：饱和
h("小世界 A'（饱和，构造）")
posS = [0.98, 0.97, 0.95, 0.93]
negS = [0.97, 0.96, 0.94, 0.92, 0.91, 0.58]
w, n = auc_pairs(posS, negS)
print("AUC = %s/%d = %.4f ; repo=%.4f" % (w, n, w / n, repo_auc(posS, negS)))
for tau in (0.98, 0.97, 0.96, 0.95, 0.94, 0.93, 0.92, 0.91, 0.90, 0.80, 0.70, 0.60, 0.59, 0.58, 0.55):
    tpc = sum(p >= tau for p in posS); fpc = sum(q >= tau for q in negS)
    fr = sum(1 for s in posS + negS if (s >= tau) != (s >= round(tau - 0.05, 2)) or (s >= tau) != (s >= round(tau + 0.05, 2)))
    print('  tau=%.2f TP=%d FP=%d P=%.3f R=%.2f L=%d  门槛±0.05 内(脆弱)=%d/10' % (
        tau, tpc, fpc, tpc / (tpc + fpc), tpc / 4, 2 * fpc + 4 - tpc, fr))
print('  [0.59,0.90] 内无任何案例分数:', [s for s in posS + negS if 0.59 <= s <= 0.90])
print('  任一阈值能否 75/75:', any(
    (sum(p >= t for p in posS) / max(1, sum(p >= t for p in posS) + sum(q >= t for q in negS)) >= .75
     and sum(p >= t for p in posS) / 4 >= .75) for t in sorted(set(posS + negS))))

# ------------------------------------------------------------------ 定理 1 去前提反例
h('定理 1 反例：并列不按一半计')
w, n = auc_pairs([0.5], [0.5])
print('一正一负同分: 带并列 AUC=%s, 只数严格胜出=0, ROC 为对角线面积 0.5' % w)

# ------------------------------------------------------------------ 推论：双 80% 需要的区分度
h('双 80% 需要的区分度（等方差双正态）')
z8 = stats.norm.ppf(0.8)
print('z_0.8 = %.4f' % z8)
for pi, lab in ((0.2, '20%'), (44 / 224, 'check 19.6%'), (0.015, '1.5%')):
    f = 0.8 * pi / (4 * (1 - pi))
    d = z8 + stats.norm.ppf(1 - f)
    print('  %s: FPR<=%.5f z_(1-FPR)=%.4f d>=%.3f AUC>=%.4f' % (lab, f, stats.norm.ppf(1 - f), d,
                                                                stats.norm.cdf(d / math.sqrt(2))))
for auc in (0.606, 0.875, 0.90, 0.95):
    d = math.sqrt(2) * stats.norm.ppf(auc)
    c = d - z8  # Se = Phi(d - c) = 0.8
    fpr = 1 - stats.norm.cdf(c)
    out = ['  AUC=%.3f d=%.4f  Se=0.8 处 FPR=%.4f' % (auc, d, fpr)]
    for pi in (0.4, 0.2, 0.015):
        out.append('Prec@pi=%.3f=%.4f' % (pi, prec(pi, .8, fpr)))
    # 精确率 0.8 时可达召回（pi=0.2）
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        se, fp_ = stats.norm.cdf(d - mid), 1 - stats.norm.cdf(mid)
        if prec(0.2, se, fp_) >= 0.8:
            hi = mid
        else:
            lo = mid
    out.append('pi=0.2 上精确率=0.8 时最高召回=%.4f' % stats.norm.cdf(d - hi))
    print(' ; '.join(out))


def staircase_auc(tiers):
    """tiers: 自高到低 [(正例质量, 负例质量)]，同层视作并列。"""
    auc = 0.0; neg_below = 1.0
    for p, q in tiers:
        neg_below -= q
        auc += p * (neg_below + q / 2)
    return auc


# 非双正态反例
print('反例甲（AUC 低于门槛却可行）: 80% 正例得分 1.0 高于全部负例，其余 20% 正例与负例同分布')
print('   AUC = 0.8*1 + 0.2*0.5 = %.3f ; 阈值 1.0: Se=0.8, FPR=0, Prec=1.0' % (0.8 + 0.2 * 0.5))
tiers = [(0.79, 0.0), (0.0, 0.10), (0.21, 0.0), (0.0, 0.90)]
a = staircase_auc(tiers)
print('反例乙（AUC 高于门槛却不可行）: 层(正,负)=%s AUC=%.4f' % (tiers, a))
for se, fpr in ((0.79, 0.0), (0.80, 0.10), (1.0, 0.10)):
    print('   工作点 Se=%.2f FPR=%.2f Prec@0.2=%s' % (se, fpr, 'n/a' if se == 0 else round(prec(0.2, se, fpr), 4)))

# ------------------------------------------------------------------ 小世界 B：校准
h('小世界 B（校准表）')
B = [(0.1, 30, 3), (0.3, 20, 4), (0.5, 10, 4), (0.7, 20, 11), (0.9, 20, 12)]
ece = sum(Fr(n, 100) * abs(Fr(k, n) - Fr(str(s))) for s, n, k in B)
print('ECE 逐档:', [(s, n, k, float(Fr(n, 100) * abs(Fr(k, n) - Fr(str(s))))) for s, n, k in B], '合计', float(ece))
P = sum(k for _, _, k in B)
print('正例总数 =', P, ' pi =', P / 100)
for s, n, k in B:
    print('  档 %.1f: 判正期望代价/案=%.2f 判负=%.2f' % (s, 2 * (n - k) / n, k / n))
Lneg = sum(k for _, _, k in B)
Lraw = sum(2 * (n - k) if s >= 2 / 3 else k for s, n, k in B)
Lhalf = sum(2 * (n - k) if s >= 0.5 else k for s, n, k in B)
print('全判负 L=%d ; 原始分数上 2/3 阈值(判正 0.7、0.9 两档) L=%d ; 原始 0.5 阈值 L=%d' % (Lneg, Lraw, Lhalf))
# 区分度
posB = [s for s, n, k in B for _ in range(k)]
negB = [s for s, n, k in B for _ in range(n - k)]
w, n = auc_pairs(posB, negB)
print('AUC_B = %s/%d = %.4f ; repo=%.4f' % (w, n, float(w / n), repo_auc(posB, negB)))
recal = {0.1: 0.10, 0.3: 0.20, 0.5: 0.40, 0.7: 0.55, 0.9: 0.60}
posR = [recal[s] for s in posB]; negR = [recal[s] for s in negB]
w2, n2 = auc_pairs(posR, negR)
print('保序再校准后 AUC = %.4f（不变）' % float(w2 / n2))
merge = {0.1: 0.1, 0.3: 0.3, 0.5: 0.5, 0.7: 0.8, 0.9: 0.8}
w3, n3 = auc_pairs([merge[s] for s in posB], [merge[s] for s in negB])
print('把 0.7、0.9 两档并成一档(非严格单调)后 AUC = %.4f' % float(w3 / n3))
# 恒报 pi 的读数
print('恒报 0.34: 完全校准, AUC = 0.5 ; Brier =', round(0.34 * 0.66, 4))
brier_raw = sum(k * (1 - s) ** 2 + (n - k) * s ** 2 for s, n, k in B) / 100
brier_cal = sum(k * (1 - recal[s]) ** 2 + (n - k) * recal[s] ** 2 for s, n, k in B) / 100
ll = lambda q, y: -math.log(q if y else 1 - q)
ll_raw = sum(k * ll(s, 1) + (n - k) * ll(s, 0) for s, n, k in B) / 100
ll_cal = sum(k * ll(recal[s], 1) + (n - k) * ll(recal[s], 0) for s, n, k in B) / 100
print('Brier 原始=%.4f 再校准=%.4f ; 对数损失 原始=%.4f 再校准=%.4f' % (brier_raw, brier_cal, ll_raw, ll_cal))
# 1:1 代价对照
Lraw11 = sum((n - k) if s >= 0.5 else k for s, n, k in B)
Lopt11 = sum((n - k) if k / n > 0.5 else k for s, n, k in B)
print('1:1 代价: 原始 0.5 阈值 L=%d ; 再校准后 0.5 阈值(判正 0.7、0.9 两档) L=%d' % (Lraw11, Lopt11))

# ------------------------------------------------------------------ 命题：基础率与条件分布
h('争议案改变类内分布（构造）')
posC = posA + [0.55, 0.45]; negC = negA + [0.68]
tpc = sum(p >= .65 for p in posC); fpc = sum(q >= .65 for q in negC)
print('世界 A 加回 2 正 1 负争议案: tau=0.65 Se=%d/6=%.3f FPR=%d/7=%.3f Prec=%.3f' % (
    tpc, tpc / 6, fpc, fpc / 7, tpc / (tpc + fpc)))
print('只按 pi 换算的预测(用 A 的 Se,FPR, pi=6/13): Prec=%.3f' % prec(6 / 13, .75, 1 / 6))
print('陷阱 3: Se=.9 Sp=.95 pi=.015 -> %.4f ; Sp=.99 -> %.4f ; pi=.2 -> %.4f' % (
    prec(.015, .9, .05), prec(.015, .9, .01), prec(.2, .9, .05)))
print('争议案占比 86/760 = %.4f' % (86 / 760))

# ------------------------------------------------------------------ 小样本区间
h('小样本区间')
for name, k, n in (('P0 召回', 18, 44), ('V8 召回', 22, 44), ('V6 召回', 26, 44),
                   ('P0 精确', 18, 22), ('V8 精确', 22, 27), ('V6 精确', 26, 31)):
    print('  %s %d/%d=%.4f CP=%s' % (name, k, n, k / n, cp(k, n)))
need = min(k for k in range(45) if cp_lower_one_sided(k, 44) >= 0.8)
print('单侧 95%% 证明召回>=0.8 需要 TP >= %d/44' % need)
needp = min(k for k in range(28) if cp_lower_one_sided(k, 27) >= 0.8)
print('单侧 95%% 证明精确率>=0.8（判正 27）需要 TP >= %d/27' % needp)
print('Wald 覆盖率: n=5,p=0.8 -> %.3f ; n=44,p=0.9 -> %.3f ; n=27,p=0.95 -> %.3f' % (
    wald_coverage(5, .8), wald_coverage(44, .9), wald_coverage(27, .95)))
print('CP   覆盖率: n=5,p=0.8 -> %.3f ; n=44,p=0.9 -> %.3f ; n=27,p=0.95 -> %.3f' % (
    cp_coverage(5, .8), cp_coverage(44, .9), cp_coverage(27, .95)))
print('Wald 5/5 区间 =', wald(5, 5))
print('choose.price 对 check P0(18/4/26) @0.8/0.8:', {k: v for k, v in price(
    {'cost': 34, 'tp': 18, 'fp': 4, 'fn': 26}, {'precision': Fr(4, 5), 'recall': Fr(4, 5)}).items()
    if k in ('true_positives_required', 'true_positives_missing', 'false_positives_allowed',
             'true_positives_per_false_positive')})

# ------------------------------------------------------------------ 解码器三区
h('yes_no_at_least@1 三区')


def decode(py, pn, ty, tn):
    return 'true' if py >= ty else ('false' if pn >= tn else 'unknown')


for py, pn, pu in ((0.12, 0.85, 0.03), (0.60, 0.30, 0.10), (0.70, 0.25, 0.05), (0.10, 0.82, 0.08),
                   (0.001, 0.099, 0.90)):
    print('  P=(%.3f,%.3f,%.3f) 成证档(0.65,0.80)=%s 疑似档(0.12,0.0)=%s 疑似档(0.08,0.0)=%s' % (
        py, pn, pu, decode(py, pn, .65, .80), decode(py, pn, .12, 0.0), decode(py, pn, .08, 0.0)))
print('  互斥条件 tau_yes+tau_no > 1.025 ; 成证档和 = %.2f' % (0.65 + 0.80))

# ------------------------------------------------------------------ 练习 L1
h('练习 L1：丢掉一半负例')
aucs, precs = [], []
for keep in itertools.combinations(negA, 3):
    w, n = auc_pairs(posA, keep)
    aucs.append(w / n)
    fpc = sum(q >= .65 for q in keep)
    precs.append(Fr(3, 3 + fpc))
print('  20 种保留方式: AUC 均值=%.4f 最小=%.4f 最大=%.4f' % (float(sum(aucs) / 20), float(min(aucs)), float(max(aucs))))
print('  tau=0.65 精确率: 取值 %s, 均值 %.4f ; 召回恒为 0.75' % (sorted(set(map(str, precs))), float(sum(precs) / 20)))
print('  期望 FPR 不变 1/6 ; 精确率按 pi=4/7 换算=%.4f' % prec(4 / 7, .75, 1 / 6))
print('  总体: pi 0.2 -> %.4f ; Se=.8,FPR=.05: Prec %.4f -> %.4f' % (0.2 / 0.6, prec(.2, .8, .05), prec(1 / 3, .8, .05)))

# ------------------------------------------------------------------ 练习 L2
h('练习 L2：12 例试读')
posE = [0.93, 0.88, 0.75, 0.75, 0.32]
negE = [0.88, 0.62, 0.28, 0.22, 0.15, 0.10, 0.05]
w, n = auc_pairs(posE, negE)
print('AUC = %s/%d = %.4f ; repo=%.4f' % (w, n, float(w / n), repo_auc(posE, negE)))
print('每个正例的胜场:', [float(sum(Fr(1) if p > q else (Fr(1, 2) if p == q else 0) for q in negE)) for p in posE])
for tau in (0.95, 0.93, 0.88, 0.75, 0.70, 0.62, 0.40, 0.32, 0.30, 0.28, 0.25):
    tpc = sum(p >= tau for p in posE); fpc = sum(q >= tau for q in negE)
    fr = sum(1 for s in posE + negE if (s >= tau) != (s >= round(tau - 0.05, 2)) or (s >= tau) != (s >= round(tau + 0.05, 2)))
    print('  tau=%.2f TP=%d FP=%d FN=%d L=%d  P=%s R=%.2f  送审率@试读=%.3f  ±0.05 脆弱=%d' % (
        tau, tpc, fpc, 5 - tpc, 2 * fpc + 5 - tpc, ('%.3f' % (tpc / (tpc + fpc))) if tpc + fpc else '-',
        tpc / 5, (tpc + fpc) / 12, fr))
for tg in (0.25, 0.30, 0.35, 0.40):
    se = sum(p >= tg for p in posE) / 5; f = sum(q >= tg for q in negE) / 7
    print('  tau_gate=%.2f Se=%.2f FPR=%.4f 送审率 pi=0.2: %.4f  pi=0.015: %.4f  试读内: %.4f' % (
        tg, se, f, .2 * se + .8 * f, .015 * se + .985 * f, (5 * se + 7 * f) / 12))
se, f = 0.8, 1 / 7
print('  tau_confirm=0.70: Se=0.8 FPR=1/7=%.4f  Prec@试读(5/12)=%.4f Prec@0.2=%.4f Prec@0.015=%.4f' % (
    f, prec(5 / 12, se, f), prec(.2, se, f), prec(.015, se, f)))
print('  召回 4/5 CP=%s ; 1/5 CP=%s ; 精确率 4/5 CP=%s' % (cp(4, 5), cp(1, 5), cp(4, 5)))
print('  试读 AUC 0.871 对照 20%% 人口门槛 0.9606')

# ------------------------------------------------------------------ 练习 L3
h('练习 L3：污渍分支 15 TP / 6 FP')
print('  精确率 15/21 = %.4f ; ΔL(加入) = 2*6-15 = %d ; 边际精确率 vs 保本点 2/3: %.4f > %.4f' % (
    15 / 21, 2 * 6 - 15, 15 / 21, 2 / 3))
for tpk in range(15, 10, -1):
    print('  保留 TP=%d -> 允许 FP <= %d (floor(TP/4)) ; 该点 ΔL=%d' % (tpk, tpk // 4, 2 * (tpk // 4) - tpk))
print('  分支精确率 CP 区间: 15/21=%s ; 12/15=%s ; 14/17=%s' % (cp(15, 21), cp(12, 15), cp(14, 17)))
for a_, b_ in ((0.9, 0.3), (0.9, 0.5), (0.8, 0.3), (0.95, 0.2)):
    ok = sum(stats.binom.pmf(t, 15, a_) * stats.binom.pmf(f_, 6, b_)
             for t in range(16) for f_ in range(7) if f_ <= t // 4 and t >= 12)
    print('  反证题(条件独立假设) 保留正例率=%.2f 误放负例率=%.2f: P(TP>=12 且 精确率>=0.8)=%.3f' % (a_, b_, ok))
# 饱和下提高确认阈值：剔除带的边际精确率
print('  饱和时提高阈值剔掉的若是同比例混合带(mp=15/21)，剩余精确率仍为 15/21；'
      '例: 剔 5 TP 2 FP -> 10/14 = %.4f' % (10 / 14))

# ------------------------------------------------------------------ 审稿补充的数字
h('2.2 节的赔率写法')
for pi in (0.4, 0.2, 0.015):
    odds = pi / (1 - pi) * (0.75 / (1 / 6))
    print('  pi=%.3f 人口正负比=%.4f × Se/FPR=4.5 -> 判正集合正负比=%.4f -> 精确率=%.4f' % (
        pi, pi / (1 - pi), odds, odds / (1 + odds)))
print('  人口正负比 20%% 对 1.5%%: %.4f / %.4f = %.1f 倍' % (0.25, 0.015 / 0.985, 0.25 / (0.015 / 0.985)))

h('3.7 节小世界 A′：0.91 到 0.98 逐阈值')
posS = [0.98, 0.97, 0.95, 0.93]
negS = [0.97, 0.96, 0.94, 0.92, 0.91, 0.58]
for t in (0.91, 0.92, 0.93, 0.94, 0.95, 0.96, 0.97, 0.98):
    tpc = sum(p >= t for p in posS); fpc = sum(q >= t for q in negS)
    print('  tau=%.2f TP=%d FP=%d 精确率=%.3f 召回=%.2f' % (t, tpc, fpc, tpc / (tpc + fpc), tpc / 4))

h('第 1 节：两道同质量近义题取平均的 AUC（等方差双正态，两类同相关）')
d1 = math.sqrt(2) * stats.norm.ppf(0.606)
for rho in (0.0, 0.683, 1.0):
    print('  rho=%.3f 单题 AUC=0.606 (d\'=%.3f) -> 平均后 AUC=%.4f' % (rho, d1, stats.norm.cdf(d1 / math.sqrt(1 + rho))))

h('命题 4 的去前提反例：44 例其实是 22 组、每组两例结论相同')


def cp_cover_pairs(groups, p):
    n = 2 * groups
    return sum(stats.binom.pmf(j, groups, p) for j in range(groups + 1)
               if cp(2 * j, n)[0] - 1e-9 <= p <= cp(2 * j, n)[1] + 1e-9)


for p in (0.5, 0.8):
    print('  p=%.1f 按 n=44 计的 CP 区间: 成对相关时覆盖率=%.3f ; 44 例独立时=%.3f' % (
        p, cp_cover_pairs(22, p), cp_coverage(44, p)))

h('3.8 节：两条门槛各做一次单侧 5% 检验（交并检验）')
for n, lab in ((44, '召回，44 个正例'), (27, '精确率，判正 27 例'), (45, '精确率，判正 45 例')):
    k = next(k for k in range(n + 1) if stats.binom.sf(k - 1, n, 0.8) <= 0.05)
    print('  %s: 至少 %d/%d = %.3f ; P(X>=%d | p=0.8)=%.4f ; P(X>=%d)=%.4f' % (
        lab, k, n, k / n, k, stats.binom.sf(k - 1, n, 0.8), k - 1, stats.binom.sf(k - 2, n, 0.8)))
# 真值恰在门槛上的一点：召回 0.8、精确率很高时，“两项都拒绝”的概率不超过 5%
print('  真实召回=0.8 时“TP>=40”的概率=%.4f，所以无论精确率多高，两项都拒绝的概率不超过它' % stats.binom.sf(39, 44, 0.8))

h('命题 5：阈值和不超过 1.025 时两个条件可以同时成立的构造')
for ty, tn in ((0.5, 0.51), (0.5125, 0.5125), (0.1, 0.1), (0.12, 0.0), (0.65, 0.80)):
    if ty + tn <= 1.025 + 1e-12:
        py, pn = ty, tn
        pu = max(0.0, 1 - ty - tn)
        tot = py + pn + pu
        print('  (tau_yes, tau_no)=(%.4f, %.4f) 和=%.4f: 取 P=(%.4f, %.4f, %.4f)，和=%.4f，合法=%s，解码=%s' % (
            ty, tn, ty + tn, py, pn, pu, tot, abs(tot - 1) <= 0.025 + 1e-12, decode(py, pn, ty, tn)))
    else:
        print('  (tau_yes, tau_no)=(%.4f, %.4f) 和=%.4f > 1.025：两个条件不能同时成立' % (ty, tn, ty + tn))

h('练习 L2：送审档在 [0.25, 0.40] 内按 0.01 扫')
ok_vals = []
for i in range(25, 41):
    tg = i / 100
    se = sum(p >= tg for p in posE) / 5; f = sum(q >= tg for q in negE) / 7
    rate = .2 * se + .8 * f
    if se == 1.0 and 0.25 <= rate <= 0.45:
        ok_vals.append(tg)
    if tg in (0.25, 0.28, 0.29, 0.32, 0.33, 0.40):
        print('  tau_gate=%.2f Se=%.2f FPR=%.4f pi=0.2 的送审率=%.4f' % (tg, se, f, rate))
print('  保住全部试读正例且送审率在 25%%–45%% 内的取值: %s' % ok_vals)
frag = [s for s in posE + negE if (s >= 0.30) != (s >= 0.25) or (s >= 0.30) != (s >= 0.35)]
print('  tau_gate=0.30 上下各移 0.05 会翻转的案例: %s' % frag)

h('练习 L3：只要求精确率过线，与再要求 TP>=12 的对照')
for tpk in range(15, 7, -1):
    print('  保留 TP=%d -> 允许 FP <= %d ; 该点 ΔL=%d' % (tpk, tpk // 4, 2 * (tpk // 4) - tpk))
for a_, b_ in ((0.9, 0.3), (0.9, 0.5), (0.8, 0.3), (0.95, 0.2)):
    only_p = sum(stats.binom.pmf(t, 15, a_) * stats.binom.pmf(f_, 6, b_)
                 for t in range(1, 16) for f_ in range(7) if f_ <= t // 4)
    both = sum(stats.binom.pmf(t, 15, a_) * stats.binom.pmf(f_, 6, b_)
               for t in range(12, 16) for f_ in range(7) if f_ <= t // 4)
    print('  a=%.2f b=%.2f: 只要求精确率>=0.8: %.3f ; 再要求 TP>=12: %.3f' % (a_, b_, only_p, both))
