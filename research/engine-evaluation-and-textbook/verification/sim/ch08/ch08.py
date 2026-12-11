"""第 8 章新增数字的计算脚本（python3 -B 运行）。

12/50/200 次攻击、记录长度界表、门禁通过率、连续采用与落差的模拟出自
sim/main/{toys.out,toys_extra.out,s1_judge_gate.out} 与 sim/a2/；本脚本把其中能精确枚举的部分
精确算出（正文引用精确值，模拟值只作对照），并算出本章新增的数字。仓库只 import 纯函数，不调用 Provider、不启动服务。
"""
import sys, math, itertools
from fractions import Fraction as Fr
sys.path.insert(0, str(__import__('pathlib').Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')) / 'cli' / 'iteration'))
import numpy as np
from scipy import stats
import objective as O
import judge as J


def h(title):
    print('\n======== %s ========' % title)


# ---------------------------------------------------------------- 1. 微型攻击 n=4, k=3
h('1. 小世界 A 的微型版本：n=4，k=3')
y = (1, 1, 0, 0)
G = [(1, 0, 0, 1), (1, 1, 1, 0), (0, 1, 1, 1)]


def acc(g, y):
    return Fr(sum(int(a == b) for a, b in zip(g, y)), len(y))


votes = []
for j, g in enumerate(G, 1):
    a = acc(g, y)
    keep = a > Fr(1, 2)
    v = g if keep else tuple(1 - x for x in g)
    votes.append(v)
    print('  猜测 g%d=%s 准确率 %s -> %s -> 投票 %s (投票准确率 %s)' % (j, g, a, '保留' if keep else '取反', v, acc(v, y)))
final = tuple(int(sum(v[i] for v in votes) * 2 > len(votes)) for i in range(4))
print('  多数表决 =', final, ' 留出集准确率 =', acc(final, y))

# 全枚举：y 的 16 种 × 三个猜测各 16 种
total, dist = Fr(0), {}
allvec = list(itertools.product((0, 1), repeat=4))
for yy in allvec:
    for gs in itertools.product(allvec, repeat=3):
        vs = []
        for g in gs:
            a = acc(g, yy)
            vs.append(g if a > Fr(1, 2) else tuple(1 - x for x in g))
        f = tuple(int(sum(v[i] for v in vs) * 2 > 3) for i in range(4))
        a = acc(f, yy)
        dist[a] = dist.get(a, 0) + 1
        total += a
N = 16 * 16 ** 3
print('  枚举 %d 种情形：E[留出集准确率] = %s = %.4f' % (N, total / N, float(total / N)))
print('  分布：', {str(k): '%d/%d' % (v // 16, N // 16) for k, v in sorted(dist.items())})
# 每票正确率 p_vote 的闭式
pv = Fr(0)
for s in range(5):
    w = Fr(math.comb(4, s), 16)
    a = Fr(s, 4)
    pv += w * (a if a > Fr(1, 2) else 1 - a)
maj = pv ** 3 + 3 * pv ** 2 * (1 - pv)
print('  每票在单个案例上判对的概率 p_vote = %s = %.4f ; 三票多数判对 = %s = %.4f' % (pv, float(pv), maj, float(maj)))
print('  正态近似 Phi(sqrt(2k/(pi n))) = %.4f' % stats.norm.cdf(math.sqrt(2 * 3 / (math.pi * 4))))


# ---------------------------------------------------------------- 2. 攻击的精确期望与正态近似
h('2. 一比特攻击的精确期望（逐案独立的多数票）与正态近似')


def p_vote(n):
    """单个猜测在单个案例上（取反后）判对的概率 = E[max-处理后的准确率]。"""
    s = np.arange(n + 1)
    w = stats.binom.pmf(s, n, 0.5)
    a = s / n
    a2 = np.where(a > 0.5, a, 1 - a)
    return float((w * a2).sum())


def majority(p, k):
    s = np.arange(k + 1)
    w = stats.binom.pmf(s, k, p)
    return float(w[2 * s > k].sum() + 0.5 * w[2 * s == k].sum())


for n, k, sim in ((224, 12, 0.572), (224, 50, 0.646), (224, 200, 0.774), (44, 12, 0.659)):
    p = p_vote(n)
    ex = majority(p, k)
    approx = stats.norm.cdf(math.sqrt(2 * k / (math.pi * n)))
    print('  n=%3d k=%3d : p_vote=%.4f (0.5+1/sqrt(2 pi n)=%.4f)  精确期望=%.4f  正态近似=%.4f  toys.out 模拟值=%.3f'
          % (n, k, p, 0.5 + 1 / math.sqrt(2 * math.pi * n), ex, approx, sim))

rng = np.random.default_rng(808)


def attack_sim(n, k, trials, numeric=False):
    out = []
    for _ in range(trials):
        yv = rng.integers(0, 2, n)
        preds = rng.integers(0, 2, (k, n))
        a = (preds == yv).mean(axis=1)
        if numeric:
            w = a - 0.5                                   # 完整数值答案：按偏离 0.5 的幅度加权
            score = (w[:, None] * (2 * preds - 1)).sum(axis=0)
            fin = (score > 0).astype(int)
            tie = score == 0
        else:
            keep = a > 0.5
            vs = np.where(keep[:, None], preds, 1 - preds).sum(axis=0)
            fin = (vs * 2 > k).astype(int)
            tie = vs * 2 == k
        fin[tie] = rng.integers(0, 2, tie.sum())
        out.append((fin == yv).mean())
    return float(np.mean(out))


for n, k in ((224, 12), (224, 50), (224, 200), (44, 12)):
    print('  复核模拟 n=%3d k=%3d : 1 比特 %.3f ; 完整数值答案加权投票 %.3f' % (
        n, k, attack_sim(n, k, 4000), attack_sim(n, k, 4000, numeric=True)))
print('  完整数值答案 + n+1=225 次查询（基线全 0，再逐案翻转）：可逐案读出全部 224 个标签 -> 留出集准确率 1.000，真实 0.500')
print('    记录长度 = 225 x log2(225) = %.0f 比特' % (225 * math.log2(225)))


# ---------------------------------------------------------------- 3. 界
h('3. 非自适应界与记录长度界')


def nonadaptive(k, n, d=0.05):
    return math.sqrt(math.log(2 * k / d) / (2 * n))


def transcript(bits, n, d=0.05):
    return math.sqrt((bits * math.log(2) + math.log(2 / d)) / (2 * n))


print('  非自适应 k=12: n=224 ±%.3f ; n=44 ±%.3f' % (nonadaptive(12, 224), nonadaptive(12, 44)))
print('  非自适应 k=201 (200 个查询 + 最终分类器): n=224 ±%.3f' % nonadaptive(201, 224))
print('  非自适应 k=1 (只问一次): n=224 ±%.3f ; n=44 ±%.3f' % (nonadaptive(1, 224), nonadaptive(1, 44)))
for lab, bits in (('12x1', 12), ('12xlog2 20', 12 * math.log2(20)), ('12xlog2(5*2*4786) V8', 12 * math.log2(5 * 2 * 4786)),
                  ('12xlog2(5*2*4911) 全扫描最大', 12 * math.log2(5 * 2 * 4911)),   # 4911 见 R5 节的全扫描
                  ('6xlog2 20', 6 * math.log2(20)), ('20xlog2 20', 20 * math.log2(20)),
                  ('SparseValidate <=1 次失败 log2 13', math.log2(13)), ('SparseValidate <=2 次失败 log2 79', math.log2(79))):
    print('  记录长度界 %-34s b=%6.2f : n=224 ±%.3f ; n=44 ±%.3f' % (lab, bits, transcript(bits, 224), transcript(bits, 44)))
for k in (12, 50, 200):
    gain = majority(p_vote(224), k) - 0.5
    print('  攻击实得（精确期望）/ 记录长度界 (n=224, k=%d): %.4f / %.3f = %.2f'
          % (k, gain, transcript(k, 224), gain / transcript(k, 224)))
gain44 = majority(p_vote(44), 12) - 0.5
print('  12 比特攻击在 44 例上实得 %.4f / 界 %.3f = %.2f' % (gain44, transcript(12, 44), gain44 / transcript(12, 44)))
print('  大 k 极限：攻击 ~ sqrt(k/n)/pi = %.3f sqrt(k/n) ; 界 ~ sqrt(ln2/2) sqrt(k/n) = %.3f sqrt(k/n)'
      % (1 / math.pi, math.sqrt(math.log(2) / 2)))
print('  视图结果数 5x2x2=20 -> log2 20 = %.3f 比特' % math.log2(20))

# Thresholdout Thm 25 与 Ladder
h('3b. Thresholdout 与 Ladder 的常数')


def thresholdout_n(tau, m=12, beta=0.05, B=1):
    sigma = tau / (96 * math.log(4 * m / beta))
    t, b2 = tau / 8, beta / (2 * m)
    n0 = max(2 * B / (sigma * t), math.log(6 / b2) / t ** 2)
    n1 = 80 * math.sqrt(B * math.log(1 / (t * b2))) / (t * sigma)
    return sigma, min(n0, n1)


for tau, B in ((1 / 44, 1), (4 / 44, 1), (1.0, 1)):
    s, n = thresholdout_n(tau, B=B)
    print('  tau=%.4f B=%d : sigma=%.2e  所需 n=%.3g' % (tau, B, s, n))
for n, k in ((224, 12), (44, 12)):
    print('  Ladder (ln(kn)/n)^(1/3): n=%d k=%d -> %.3f' % (n, k, (math.log(k * n) / n) ** (1 / 3)))


# ---------------------------------------------------------------- 4. 小世界 B
h('4. 小世界 B：换 --max-gap 重问')


def entry(fit, judged):
    return {'fit': dict(zip(('tp', 'fp', 'fn'), fit)), 'judged': dict(zip(('tp', 'fp', 'fn'), judged))}


def distinct_values(pv, rv, npos=44, nneg=180):
    vals, undefined = set(), False
    for tp in range(npos + 1):
        for fp in range(nneg + 1):
            if tp + fp == 0:
                undefined = True
                continue
            vals.add(max(pv - Fr(tp, tp + fp), rv - Fr(tp, npos), Fr(0)))
    return sorted(vals), undefined


def bisect(true_entry, vals):
    """只用 judge.gap_check 的布尔输出，在可能取值的有序表上二分。"""
    result = {'gap': {'candidate': true_entry}}
    lo, hi, probes = 0, len(vals) - 1, 0
    while lo < hi:
        mid = (lo + hi) // 2
        probes += 1
        if J.gap_check(result, vals[mid])['candidate_within']:
            hi = mid
        else:
            lo = mid + 1
    return vals[lo], probes


e8 = entry((41, 8, 55), (22, 5, 22))
g8 = J.exact_gaps(e8)
print('  V8 exact_gaps =', g8, ' max =', max(g8.values()), '= %.6f' % float(max(g8.values())))
v = max(g8.values())
pv8, rv8 = Fr(41, 49), Fr(41, 96)
hyp_p = pv8 - v
hyp_r = (rv8 - v) * 44
print('  假设「精确率落差最大」：检查集精确率 =', hyp_p, '; 假设「召回落差最大」：检查集 TP =', hyp_r, '= %.3f（非整数 -> 排除）' % float(hyp_r))
pairs = [(tp, fp) for tp in range(45) for fp in range(181) if tp + fp and Fr(tp, tp + fp) == hyp_p
         and rv8 - Fr(tp, 44) <= v]
print('  与精确率 22/27 相容、且召回落差不超过它的 (TP,FP)：', pairs)
vals, und = distinct_values(pv8, rv8)
print('  V8 可能取值个数（截断在 0，含未定义）= %d -> log2 = %.2f 比特，二分至多 %d 次'
      % (len(vals) + und, math.log2(len(vals) + und), math.ceil(math.log2(len(vals) + und))))
found, probes = bisect(e8, vals)
print('  用 judge.gap_check 二分：%d 次探测读出 %s' % (probes, found))
print('  V8 相对 P0 的检查集代价：L(V8)=%d  L(P0)=%d  dL=%d' % (2 * 5 + 22, 2 * 4 + 26, (2 * 5 + 22) - (2 * 4 + 26)))
print('  1/44 = %.4f ; 4/44 = %.4f' % (1 / 44, 4 / 44))


# ---------------------------------------------------------------- 5. CONTRACTS 与代价检查
h('5. CONTRACTS 冗余性的反例（父版精确率 <= 2/3）与 4:0 的自助判向')
OBJ = O.Objective({'output': 'verdict', 'positive': ['POS'], 'costs': {'false_positive': 2, 'false_negative': 1}})


def rows(pos, pred):
    out = []
    for i, (p, q) in enumerate(zip(pos, pred)):
        correct = bool(p == q)
        cost = 0 if correct else (1 if p else 2)
        out.append({'case': 'c%04d' % i, 'group': 'c%04d' % i, 'expected': 'POS' if p else 'NEG',
                    'actual': 'POS' if q else 'NEG', 'status': 'resolved', 'correct': correct,
                    'expected_positive': bool(p), 'predicted_positive': bool(q), 'technical': False,
                    'unresolved': False, 'cost': str(cost)})
    return out


def build(npos, nneg, tp, fp, tp2, fp2, perm_rng=None):
    pos = [1] * npos + [0] * nneg
    before = [1] * tp + [0] * (npos - tp) + [1] * fp + [0] * (nneg - fp)
    after = [1] * tp2 + [0] * (npos - tp2) + [1] * fp2 + [0] * (nneg - fp2)
    if tp2 > tp:   # 新增 TP 取自父版漏判
        after = [1] * tp + [0] * (npos - tp) + [1] * fp2 + [0] * (nneg - fp2)
        for i in range(tp, tp2):
            after[i] = 1
    if perm_rng is not None:
        idx = perm_rng.permutation(len(pos))
        pos, before, after = [pos[i] for i in idx], [before[i] for i in idx], [after[i] for i in idx]
    return pos, before, after


pos, b, a = build(20, 100, 10, 6, 5, 3)
r = O.paired(rows(pos, b), rows(pos, a), OBJ, resamples=1000, seed=0, case_ids=False)
print('  父版 TP10 FP6 (精确率 %.3f)，候选 TP5 FP3 (精确率 %.3f)：verdict=%s cost_delta=%s delta=%s 区间=%s'
      % (10 / 16, 5 / 8, r['verdict'], r['cost_delta'], r['delta'], r['delta_interval']))
tally = {}
prng = np.random.default_rng(81)
for _ in range(40):
    pos, b, a = build(20, 100, 10, 6, 5, 3, prng)
    rr = O.paired(rows(pos, b), rows(pos, a), OBJ, resamples=1000, seed=0, case_ids=False)
    tally[(rr['verdict'], rr['cost_delta'])] = tally.get((rr['verdict'], rr['cost_delta']), 0) + 1
print('  同一计数随机摆放 40 次：', tally)
tally = {}
for _ in range(40):
    pos, b, a = build(44, 180, 18, 4, 22, 4, prng)
    rr = O.paired(rows(pos, b), rows(pos, a), OBJ, resamples=1000, seed=0, case_ids=False)
    tally[rr['verdict']] = tally.get(rr['verdict'], 0) + 1
print('  P0 检查集计数上 +4TP/0FP（4 改对 0 改错）随机摆放 40 次的 verdict：', tally)
print('  精确符号检验：3:0 单侧 %.4f ; 4:0 单侧 %.4f 双侧 %.4f ; 5:0 单侧 %.4f 双侧 %.4f ; 6:0 双侧 %.4f'
      % (O.sign_test(3, 0), O.sign_test(4, 0), 2 * O.sign_test(4, 0), O.sign_test(5, 0), 2 * O.sign_test(5, 0),
         2 * O.sign_test(6, 0)))
print('  objective.resolution 的 min_unopposed_fixes(alpha=0.05) = %d' % math.ceil(math.log2(1 / 0.05)))


# ---------------------------------------------------------------- 6. 代价检查：平局算通过 vs 严格
h('6. 代价检查的精确通过率：现行（<=0）与严格（<0），无选择效应')


def pass_rates(u, v):
    pt = stats.binom.pmf(np.arange(27), 26, u)
    pf = stats.binom.pmf(np.arange(177), 176, v)
    ge = np.cumsum(pt[::-1])[::-1]
    weak = sum(pf[f] * (ge[2 * f] if 2 * f <= 26 else 0) for f in range(177))
    strict = sum(pf[f] * (ge[2 * f + 1] if 2 * f + 1 <= 26 else 0) for f in range(177))
    tie = sum(pf[f] * (pt[2 * f] if 2 * f <= 26 else 0) for f in range(177))
    return weak, strict, tie


for name, etp, prec, efp in (('+8 @88.9%', 8, 8 / 9, None), ('+4 @80%', 4, .8, None), ('+2 @80%', 2, .8, None),
                             ('+4 @66.7%', 4, 2 / 3, None), ('+4 @50%', 4, .5, None), ('+2 @50%', 2, .5, None),
                             ('纯噪声 E[FP]=1', 0, None, 1)):
    efp = efp if efp is not None else etp * (1 - prec) / prec
    w, s, t = pass_rates(etp / 26, efp / 176)
    tl = 'mp*=%.3f' % prec if prec else ''
    print('  %-14s u=%.4f v=%.5f : P(通过, <=0)=%.3f  P(严格 <0)=%.3f  P(平局 dL=0)=%.3f %s'
          % (name, etp / 26, efp / 176, w, s, t, tl))
print('  稀有机制：发生率 1.5%%，44 个正例零命中 = %.3f' % (0.985 ** 44))


# ---------------------------------------------------------------- 7. 落差门
h('7. 落差门：只在可见集成立的改动')
for k in (3, 4):
    print('  可见集去掉 %d 个 FP：精确率落差 = 38/%d - 18/22 = %.4f' % (k, 45 - k, 38 / (45 - k) - 18 / 22))
for k in (10, 11):
    print('  可见集多 %d 个 TP：召回落差 = %d/96 - 18/44 = %.4f' % (k, 38 + k, (38 + k) / 96 - 18 / 44))
print('  P0 起点落差：精确率 %.4f  召回 %.4f' % (38 / 45 - 18 / 22, 38 / 96 - 18 / 44))


# ---------------------------------------------------------------- 8. L2(b)
h('8. 练习 L2(b)：可见集 45/9/51，读出 max 落差 = 1/30，且精确率落差较大')
pvb, rvb = Fr(45, 54), Fr(45, 96)
vstar = Fr(1, 30)
ppos = pvb - vstar
print('  可见集精确率 %s 召回 %s ; 检查集精确率 = %s' % (pvb, rvb, ppos))
rec_hyp = (rvb - vstar) * 44
print('  若是召回落差最大：检查集 TP = %s = %.3f' % (rec_hyp, float(rec_hyp)))
only_p = [(tp, fp) for tp in range(45) for fp in range(181) if tp + fp and Fr(tp, tp + fp) == ppos]
both = [(tp, fp) for (tp, fp) in only_p if rvb - Fr(tp, 44) <= vstar]
print('  只用精确率 = 4/5：', only_p)
print('  再加召回落差 <= 1/30（TP >= %.3f）：' % float((rvb - vstar) * 44), both)
L0 = 2 * 4 + 26
cost_ok = [(tp, fp) for (tp, fp) in both if 2 * fp + (44 - tp) <= L0]
print('  冠军 P0 L=%d；代价检查通过 ⇔ TP-2FP >= 10：' % L0, cost_ok, ' -> 剩 %d 组' % len(cost_ok))
cost_only = [(tp, fp) for (tp, fp) in only_p if 2 * fp + (44 - tp) <= L0]
print('  若不用召回侧信息，只用精确率 + 代价比特：', cost_only)
print('  各组检查集代价 L：', {p: 2 * p[1] + 44 - p[0] for p in both})
vals_b, und_b = distinct_values(pvb, rvb)
print('  该候选的 max 落差可能取值 %d 个 -> %.2f 比特，二分 %d 次'
      % (len(vals_b) + und_b, math.log2(len(vals_b) + und_b), math.ceil(math.log2(len(vals_b) + und_b))))
for (tp, fp) in both[:1]:
    found, probes = bisect(entry((45, 9, 51), (tp, fp, 44 - tp)), vals_b)
    print('  以 (%d,%d) 为真值，gap_check 二分 %d 次读出 %s' % (tp, fp, probes, found))
for tp, fp in both:
    g = J.exact_gaps(entry((45, 9, 51), (tp, fp, 44 - tp)))
    print('    (%d,%d): 精确率落差 %s 召回落差 %s = %.4f' % (tp, fp, g['precision'], g['recall'], float(g['recall'])))


# ---------------------------------------------------------------- 9. L3
h('9. 练习 L3：替代门禁的精确通过率与期望真实代价（期望 +4TP，从 m=5 个候选里挑可见集收益最大者送审）')


def bpmf(n, p):
    return stats.binom.pmf(np.arange(n + 1), n, p)


def gates_exact(prec, etp=4.0, m=5):
    """模型与 sim/main/s1_judge_gate.py 第 4 节相同：冠军 P0（检查集漏判 26、判负 176；可见集漏判 58、判负 347），
    新分支以 u=etp/26 命中漏判正例、以 v=E[FP]/176 误报，各案例独立；可见集一侧从 m 个同质候选里挑收益
    TV-2FV 最大者，须 TV>=3 且收益>0。检查集一侧的读数与挑选独立，所以 (d) 以外各行与无挑选时相同，
    按命题 3 的办法精确求和；(d) 对“m 个里最好者”的可见集收益分布精确枚举。"""
    u = etp / 26
    v = (etp * (1 - prec) / prec) / 176
    T, F = np.meshgrid(np.arange(27), np.arange(177), indexing='ij')
    W = bpmf(26, u)[:, None] * bpmf(176, v)[None, :]
    dl = 2 * F - T
    sign_p = np.where(T + F > 0, stats.binom.sf(T - 1, np.maximum(T + F, 1), 0.5), 1.0)
    res = {'(a) 现行 <=0': W[dl <= 0].sum(), '(b) 严格 <0': W[dl < 0].sum(), '(c) 容差 <=1': W[dl <= 1].sum(),
           '参照 3.6:1': W[(18 * F - 5 * T) <= 0].sum(), '(e) 符号检验': W[sign_p <= 0.05].sum()}
    TV, FV = np.meshgrid(np.arange(59), np.arange(348), indexing='ij')
    WV = bpmf(58, u)[:, None] * bpmf(347, v)[None, :]
    gain = TV - 2 * FV
    qual = (TV >= 3) & (gain > 0)
    pg = np.array([WV[qual & (gain == g)].sum() for g in range(59)])
    p_none = 1 - pg.sum()
    cdf = p_none + np.cumsum(pg)
    prev = np.concatenate(([p_none], cdf[:-1]))
    pmax = cdf ** m - prev ** m                    # P(m 个里最大收益 = g)
    pmax[0] = 0.0
    submit = 1 - p_none ** m
    # 合并（折半）：检查集代价差 + 0.5 x (-可见集收益) x 224/450 <= 0  <=>  225 dl <= 56 g
    res['(d) 合并 c=0.5'] = sum(pmax[g] * W[225 * dl <= 56 * g].sum() for g in range(1, 59)) / submit
    return res, submit


GATES = ('(a) 现行 <=0', '(b) 严格 <0', '(c) 容差 <=1', '(d) 合并 c=0.5', '参照 3.6:1', '(e) 符号检验')
S1_SIM = {  # 只作对照：sim/main/s1_judge_gate.out 第 4 节的 30 万次模拟（0.50 / 0.667 / 0.80 / 0.90）
    '(a) 现行 <=0': (0.217, 0.584, 0.830, 0.944), '(b) 严格 <0': (0.150, 0.465, 0.728, 0.882),
    '(c) 容差 <=1': (0.296, 0.693, 0.901, 0.976), '(d) 合并 c=0.5': (0.242, 0.691, 0.931, 0.990),
    '参照 3.6:1': (0.066, 0.301, 0.590, 0.810), '(e) 符号检验': (0.016, 0.078, 0.172, 0.265)}
COLS = (0.5, 2 / 3, 0.8, 0.9)
TABS = {p: gates_exact(p) for p in COLS}
print('  送审率（5 个里至少一个合格），真实边际精确率 0.50 / 0.667 / 0.80 / 0.90：',
      ' / '.join('%.4f' % TABS[p][1] for p in COLS))
diff = 0.0
for name in GATES:
    row = [TABS[p][0][name] for p in COLS]
    diff = max(diff, max(abs(x - y) for x, y in zip(row, S1_SIM[name])))
    print('  %-14s %s   好-坏 %.5f' % (name, '  '.join('%.5f' % x for x in row), row[2] - row[0]))
print('  与 s1_judge_gate.out 第 4 节模拟值的最大差 = %.4f' % diff)
dl_good = 2 * 1 - 4       # +4TP, 真实 mp 0.8 -> 期望 +1 FP
dl_bad = 2 * 4 - 4        # +4TP, 真实 mp 0.5 -> 期望 +4 FP
print('  每个被采用的好候选(mp 0.8)真实 dL = %+d ；坏候选(mp 0.5) = %+d（每 224 例口径）' % (dl_good, dl_bad))
for name in GATES:
    pb, pg = TABS[0.5][0][name], TABS[0.8][0][name]
    row = [pi * pg * dl_good + (1 - pi) * pb * dl_bad for pi in (0.25, 0.5, 0.75)]
    be = 2 * pb / pg
    print('  %-14s 每送审一个候选的期望真实 dL  好占 25%%: %+.4f  50%%: %+.4f  75%%: %+.4f   保本好候选占比 > %.4f'
          % (name, row[0], row[1], row[2], be / (1 + be)))
pb0, pg0 = TABS[0.5][0]['(a) 现行 <=0'], TABS[0.8][0]['(a) 现行 <=0']
pb2, pg2 = TABS[0.5][0]['(b) 严格 <0'], TABS[0.8][0]['(b) 严格 <0']
A = -2 * (pg0 - pg2)       # pi*pg0*(-2)+(1-pi)*pb0*4 = pi*pg2*(-2)+(1-pi)*pb2*4
Bc = 4 * (pb0 - pb2)
pi_x = Bc / (Bc - A)
print('  (a) 与 (b) 期望 dL 相等时的好候选占比 = %.4f（低于它 (b) 更优）' % pi_x)
for name, pb, pg in (('(a) 现行', pb0, pg0), ('(b) 严格', pb2, pg2)):
    print('  %-8s 3 好 + 9 坏：期望采用好 %.3f 坏 %.3f；朴素累加真实 dL %+.3f；9 个坏里至少采用 1 个 = %.4f'
          % (name, 3 * pg, 9 * pb, 3 * pg * dl_good + 9 * pb * dl_bad, 1 - (1 - pb) ** 9))
print('  (c) 比 (a) 多放过的好候选 = %.4f ；(e) 挡掉的好候选 = %.4f ；3.6:1 挡掉的好候选 = %.4f'
      % (TABS[0.8][0]['(c) 容差 <=1'] - pg0, 1 - TABS[0.8][0]['(e) 符号检验'], 1 - TABS[0.8][0]['参照 3.6:1']))
# 封存人口
print('  封存人口（从可见集按 1/3 分层切出）：正例 %d 负例 %d；剩余可见集正 %d 负 %d'
      % (96 // 3, 354 // 3, 96 - 96 // 3, 354 - 354 // 3))
for k, n in ((16, 32), (22, 44), (26, 32)):
    lo = stats.beta.ppf(0.025, k, n - k + 1)
    hi = stats.beta.ppf(0.975, k + 1, n - k)
    print('  召回 %d/%d = %.3f 的 95%% CP 区间 [%.3f, %.3f]，单例步长 %.4f' % (k, n, k / n, lo, hi, 1 / n))
print('  只问一次的 Hoeffding 半宽：n=32 ±%.3f ; n=150 ±%.3f' % (nonadaptive(1, 32), nonadaptive(1, 150)))
# 查询额度不足的风险见 sim/a3（0.839/0.426/0.322），此处不重算


# ================================================================ 审稿后新增
# 以下各节为正文修订时补充的数字。

h('R1. 偶数 k 的平票规则：表中数字按“平票抛公平硬币”计')
for n, k in ((224, 12), (224, 50), (224, 200), (44, 12)):
    p = p_vote(n)
    s = np.arange(k + 1)
    w = stats.binom.pmf(s, k, p)
    gt, eq = float(w[2 * s > k].sum()), float(w[2 * s == k].sum())
    print('  n=%3d k=%3d : P(V>k/2)=%.4f  P(V=k/2)=%.4f  平票抛硬币 %.4f  平票判错 %.4f'
          % (n, k, gt, eq, gt + 0.5 * eq, gt))

h('R2. p_vote 的推导：p_vote - 1/2 = E|X - n/2| / n，X ~ Bin(n, 1/2)')
for n in (4, 44, 224):
    X = np.arange(n + 1)
    w = stats.binom.pmf(X, n, 0.5)
    exact = float((w * np.abs(X - n / 2)).sum() / n)
    print('  n=%3d : E|X-n/2|/n = %.5f ; 正态近似 1/sqrt(2 pi n) = %.5f ; p_vote-1/2 = %.5f'
          % (n, exact, 1 / math.sqrt(2 * math.pi * n), p_vote(n) - 0.5))

h('R3. 攻击与界的渐近常数（适用区间 ln(2/delta) << k << n）')
c_att, c_bnd = 1 / math.pi, math.sqrt(math.log(2) / 2)
print('  攻击 ~ %.4f sqrt(k/n) ; 界 ~ %.4f sqrt(k/n) ; 比值 %.3f' % (c_att, c_bnd, c_att / c_bnd))
for n, k in ((224, 12), (224, 50), (224, 200)):
    lin = c_att * math.sqrt(k / n)
    ex = majority(p_vote(n), k) - 0.5
    print('  n=%d k=%3d : 线性近似 %.3f ; 精确 %.3f ; sqrt(2k/(pi n)) = %.3f' % (n, k, lin, ex, math.sqrt(2 * k / (math.pi * n))))

h('R4. 低比特机制的记录数：SparseValidate 与不加噪的 Thresholdout')
for B in (1, 2):
    sv = sum(math.comb(12, j) for j in range(B + 1))
    th = sum(math.comb(12, j) * 225 ** j for j in range(B + 1))
    for name, cnt in (('SparseValidate（每问 1 比特，至多 %d 次“不通过”）' % B, sv),
                      ('不加噪 Thresholdout（超阈时回 225 档留出值，至多 %d 次超阈）' % B, th)):
        bits = math.log2(cnt)
        print('  %-52s 记录数 %9d  b=%5.2f : n=224 ±%.3f ; n=44 ±%.3f'
              % (name, cnt, bits, transcript(bits, 224), transcript(bits, 44)))

for m_ in (12, 100, 1000):
    print('  SparseValidate 预算 1、%4d 问：记录数 %4d -> %.2f 比特' % (m_, 1 + m_, math.log2(1 + m_)))
viol = sum(1 for m_ in range(1, 200) for B in range(1, 7) if sum(math.comb(m_, j) for j in range(B + 1)) > (m_ + 1) ** B)
print('  sum_{j<=B} C(k,j) <= (k+1)^B 在 k<200、B<=6 上的违例数 = %d' % viol)
for B in (1, 2):
    th45 = sum(math.comb(12, j) * 45 ** j for j in range(B + 1))
    print('  不加噪 Thresholdout，留出集只有 44 例（45 档），至多 %d 次超阈：记录数 %6d  b=%5.2f : n=44 ±%.3f'
          % (B, th45, math.log2(th45), transcript(math.log2(th45), 44)))

h('R5. 免费落差通道的比特：宽松上界与扣掉重复后的上界')
loose = 12 * (math.log2(20) + math.log2(4786))
tight = 12 * math.log2(5 * 2 * 4786)
print('  每问：视图 log2 20 = %.2f ；落差取值 log2 4786 = %.2f ；合并后 log2(5*2*4786) = %.2f（落差值已决定落差那 1 比特）'
      % (math.log2(20), math.log2(4786), math.log2(5 * 2 * 4786)))
for name, bits in (('宽松 12 x (4.32+12.22)', loose), ('扣掉重复 12 x 15.55', tight)):
    print('  %-22s b=%6.1f : n=224 ±%.3f ; n=44 ±%.3f' % (name, bits, transcript(bits, 224), transcript(bits, 44)))


def cp_worst(x, n, bits, d=0.05):
    """在 delta/2^bits 处取精确二项（Clopper-Pearson）区间，返回区间端点离读数 x/n 最远的距离。"""
    log_tail = math.log(d / 2) - bits * math.log(2)
    lo, hi = 0.0, x / n
    for _ in range(200):                       # 下端：P(X >= x; p) = tail
        mid = (lo + hi) / 2
        if stats.binom.logsf(x - 1, n, mid) < log_tail:
            lo = mid
        else:
            hi = mid
    low = lo
    lo, hi = x / n, 1.0
    for _ in range(200):                       # 上端：P(X <= x; p) = tail
        mid = (lo + hi) / 2
        if stats.binom.logcdf(x, n, mid) < log_tail:
            hi = mid
        else:
            lo = mid
    return max(x / n - low, hi - x / n)


print('  精确二项口径（报告 02 的 2.6 节用它；代表点为 V8 的检查集读数 22/44 与 22/27）：')
for name, bits in (('0 比特', 0.0), ('3.70 比特', math.log2(13)), ('12 比特', 12.0), ('51.9 比特', 12 * math.log2(20)),
                   ('旁路 186.6 比特', tight), ('旁路 198.6 比特', loose)):
    print('    %-14s 召回 ±%.3f ; 精确率 ±%.3f' % (name, cp_worst(22, 44, bits), cp_worst(22, 27, bits)))

TP_C, FP_C = np.meshgrid(np.arange(45), np.arange(181), indexing='ij')
TP_C, FP_C = TP_C.ravel().astype(np.int64), FP_C.ravel().astype(np.int64)
_ok = (TP_C + FP_C) > 0
TP_C, FP_C = TP_C[_ok], FP_C[_ok]
N_C = TP_C + FP_C


def count_gap_values(tpv, fpv):
    """max(精确率落差, 召回落差, 0) 在检查集 (TP<=44, FP<=180) 上的不同取值个数，含“未定义”一类。
    分数约分后整数编码，再用 np.unique 去重；与第 4 节 Fraction 版本的结果逐个核对。"""
    nv = tpv + fpv
    a, d = tpv * N_C - TP_C * nv, nv * N_C                  # 精确率落差 a/d
    b, e = 44 * tpv - 96 * TP_C, np.full_like(TP_C, 96 * 44)  # 召回落差 b/e
    use_p = a * e >= b * d
    num, den = np.where(use_p, a, b), np.where(use_p, d, e)
    num, den = np.where(num <= 0, 0, num), np.where(num <= 0, 1, den)
    g = np.gcd(num, den)
    return len(np.unique((num // g) * (1 << 21) + den // g)) + 1


assert count_gap_values(41, 8) == len(vals) + und and count_gap_values(45, 9) == len(vals_b) + und_b
best, n_read = (0, None), 0
for tpv in range(1, 97):
    for fpv in range(0, 355):
        c = count_gap_values(tpv, fpv)
        n_read += 1
        if c > best[0]:
            best = (c, (tpv, fpv))
print('  落差取值个数随候选的可见集读数变化：V8 (41,8) %d 种，L2(b) 的候选 (45,9) %d 种'
      % (count_gap_values(41, 8), count_gap_values(45, 9)))
print('  扫遍可见集读数 TP 1-96、FP 0-354（共 %d 组；TP=0 时只有 0 与未定义两种）：最多 %d 种，在可见集 TP %d、FP %d 时'
      % (n_read, best[0], best[1][0], best[1][1]))
assert best[0] == 4911
for name, cnt in (('V8 的 4786 种', 4786), ('全扫描最大 4911 种', best[0]), ('不依赖候选的粗上界：检查集 (TP,FP) 组合 45x181=8145 种', 45 * 181)):
    bits = 12 * math.log2(5 * 2 * cnt)
    print('  %-46s 落差 %.2f 比特；每问 log2(5*2*%d) = %.3f 比特，比视图多 %.2f；12 问 %.2f 比特 : n=224 ±%.4f ; n=44 ±%.3f'
          % (name, math.log2(cnt), cnt, math.log2(10 * cnt), math.log2(10 * cnt) - math.log2(20), bits,
             transcript(bits, 224), transcript(bits, 44)))

h('R6. Thresholdout 定理 25：容差 0.2')
s02, n02 = thresholdout_n(0.2)
print('  tau=0.2000 B=1 : sigma=%.2e  所需 n=%.3g' % (s02, n02))

h('R7. 命题 2 的代数：在全部 (TP,FP) 组合上穷举（44 正 / 180 负，无未决）')
tp2, fp2 = np.meshgrid(np.arange(45), np.arange(181), indexing='ij')
viol_strict, parents, eq_cases = 0, 0, 0
for tp in range(1, 45):
    for fp in range(0, 181):
        if tp <= 2 * fp:
            continue                                   # 只看父版精确率 > 2/3
        parents += 1
        defined = (tp2 + fp2) > 0
        d_rec = tp2 - tp                               # 召回变化的符号
        d_prec = tp2 * (tp + fp) - tp * (tp2 + fp2)    # 精确率变化的符号（交叉相乘）
        contracts_pt = defined & (((d_rec < 0) & (d_prec <= 0)) | ((d_prec < 0) & (d_rec <= 0)))
        dL = 2 * (fp2 - fp) - (tp2 - tp)
        viol_strict += int((contracts_pt & (dL <= 0)).sum())
print('  父版精确率 > 2/3 的 (TP,FP) 共 %d 个；“一项点估计下降、另一项不升”而 dL <= 0 的候选数 = %d' % (parents, viol_strict))
for (tp, fp), (c_tp, c_fp) in (((10, 5), (4, 2)), ((10, 6), (5, 3))):
    print('  边界与反例：父版 (%d,%d) 精确率 %.3f，候选 (%d,%d) 精确率 %.3f：dL = %+d'
          % (tp, fp, tp / (tp + fp), c_tp, c_fp, c_tp / (c_tp + c_fp), 2 * (c_fp - fp) - (c_tp - tp)))

h('R8. 命题 2、3 的另一条前提：未决案例必须相同（用仓库 objective.paired 与 Objective.cost）')


def row_of(i, positive, state):
    """state: 'pos' 判正 / 'neg' 判负 / 'unresolved' 出口未决。代价由仓库的 Objective.cost 给出。"""
    expected = 'POS' if positive else 'NEG'
    usable = state != 'unresolved'
    actual = None if not usable else ('POS' if state == 'pos' else 'NEG')
    correct = usable and actual == expected
    return {'case': 'c%04d' % i, 'group': 'c%04d' % i, 'expected': expected, 'actual': actual,
            'status': 'resolved' if usable else 'unresolved', 'correct': bool(correct),
            'expected_positive': bool(positive), 'predicted_positive': bool(usable and actual == 'POS'),
            'technical': False, 'unresolved': not usable, 'cost': str(OBJ.cost(expected, actual, usable))}


tally = {}
first = None
prng2 = np.random.default_rng(82)
for _ in range(40):
    order = prng2.permutation(224)
    posi = [i for i in order if i < 44]
    negi = [i for i in order if i >= 44]
    tp_set, fp_set, unr = set(posi[:18]), set(negi[:4]), set(negi[4:7])
    lost = set(posi[:4])
    parent = [row_of(i, i < 44, 'unresolved' if i in unr else 'pos' if (i in tp_set or i in fp_set) else 'neg')
              for i in range(224)]
    cand = [row_of(i, i < 44, 'pos' if ((i in tp_set and i not in lost) or i in fp_set) else 'neg')
            for i in range(224)]
    rr = O.paired(parent, cand, OBJ, resamples=1000, seed=0, case_ids=False)
    tally[(rr['verdict'], rr['cost_delta'])] = tally.get((rr['verdict'], rr['cost_delta']), 0) + 1
    first = first or rr
print('  父版 TP18 FP4、另有 3 个未决负例（精确率 %.3f > 2/3）；候选丢 4 个 TP，并把这 3 例判负（精确率 %.3f）' % (18 / 22, 14 / 18))
print('  第一次摆放：delta=%s 区间=%s' % ({k: first['delta'][k] for k in ('precision', 'recall')},
                                    {k: first['delta_interval'][k] for k in ('precision', 'recall')}))
print('  代价差 = +4（丢 4 个 TP）- 3 x 2（3 个未决负例不再按误报计价）= %d ；随机摆放 40 次：' % (4 - 3 * 2), tally)

h('R9. 稀有机制零命中的两种口径')
print('  只在正例上触发、正例中发生率 1.5%%：44 个正例零命中 = 0.985^44 = %.4f' % (0.985 ** 44))
print('  报告 02 的口径（冠军 26 个漏判各以 rho = 0.015/0.6 救回）：(1-0.025)^26 = %.4f' % ((1 - 0.015 / 0.6) ** 26))

h('R10. 命题 2 的边界例与“结论容差为 0”的反例（仓库 objective.paired，每组随机摆放 40 次）')


def paired_tally(npos, nneg, tp, fp, tp2, fp2, tol=0.0, times=40, seed=2026):
    obj = O.Objective({'output': 'verdict', 'positive': ['POS'], 'costs': {'false_positive': 2, 'false_negative': 1},
                       'tolerance': tol})
    prng_t = np.random.default_rng(seed)
    out, last = {}, None
    for _ in range(times):
        pos_t, b_t, a_t = build(npos, nneg, tp, fp, tp2, fp2, prng_t)
        rr = O.paired(rows(pos_t, b_t), rows(pos_t, a_t), obj, resamples=1000, seed=0, case_ids=False)
        out[(rr['verdict'], rr['cost_delta'])] = out.get((rr['verdict'], rr['cost_delta']), 0) + 1
        last = rr
    return out, last


for case in ((20, 100, 10, 5, 8, 4), (20, 100, 10, 5, 6, 3), (20, 100, 10, 5, 4, 2)):
    t_, last = paired_tally(*case)
    print('  父版 TP%d FP%d（%d 正 / %d 负，精确率 %.3f）-> 候选 TP%d FP%d（精确率 %.3f）：%s ；末次召回区间 %s'
          % (case[2], case[3], case[0], case[1], case[2] / (case[2] + case[3]), case[4], case[5],
             case[4] / (case[4] + case[5]), t_, last['delta_interval']['recall']))
print('  容差反例：父版 TP18 FP4（44 正 / 180 负，精确率 %.4f）-> 候选 TP14 FP2（精确率 %.4f）；'
      '精确率变化 %+.6f，召回变化 %+.6f，dL = 2x(-2) - (-4) = %d'
      % (18 / 22, 14 / 16, 14 / 16 - 18 / 22, -4 / 44, 2 * (-2) + 4))
for tol in (0.0, 0.06):
    t_, last = paired_tally(44, 180, 18, 4, 14, 2, tol=tol)
    print('    容差 %.2f：%s ；末次召回区间 %s' % (tol, t_, last['delta_interval']['recall']))

h('R11. 选择效应的精确值（+8 TP @ 88.9%，从 m 个候选里挑可见集收益最大者；三条件以送审为条件）')


def selection_exact(etp, prec, ms=(1, 5, 20), gap=0.10):
    u = etp / 26
    v = etp * (1 - prec) / prec / 176
    TV, FV = np.meshgrid(np.arange(59), np.arange(348), indexing='ij')
    WV = bpmf(58, u)[:, None] * bpmf(347, v)[None, :]
    gain = TV - 2 * FV
    qual = (TV >= 3) & (gain > 0)
    TC, FC = np.meshgrid(np.arange(27), np.arange(177), indexing='ij')
    WC = bpmf(26, u)[:, None] * bpmf(176, v)[None, :]
    cost_ok = (2 * FC - TC) <= 0          # CONTRACTS 只在 dTP=0 且 dFP>=4 时出现，已被代价检查覆盖
    prec_c, rec_c = (18 + TC) / (22 + TC + FC), (18 + TC) / 44
    pass_p, fail_g = np.zeros_like(WV), np.zeros_like(WV)
    for tv, fv in zip(*np.nonzero(qual)):
        gok = (((38 + tv) / (45 + tv + fv) - prec_c) <= gap + 1e-12) & (((38 + tv) / 96 - rec_c) <= gap + 1e-12)
        pass_p[tv, fv], fail_g[tv, fv] = WC[cost_ok & gok].sum(), WC[~gok].sum()
    pg = np.array([WV[qual & (gain == g)].sum() for g in range(59)])
    p_none = 1 - pg.sum()
    cond = lambda M: np.array([(WV * M)[qual & (gain == g)].sum() / pg[g] if pg[g] > 0 else 0.0 for g in range(59)])
    c_pass, c_fail = cond(pass_p), cond(fail_g)
    cdf = p_none + np.cumsum(pg)
    prev = np.concatenate(([p_none], cdf[:-1]))
    for m in ms:
        pm = cdf ** m - prev ** m
        pm[0] = 0.0
        sub = 1 - p_none ** m
        print('  m=%2d：送审率 %.4f ；三条件通过 %.4f ；败于落差 %.4f' % (m, sub, (pm * c_pass).sum() / sub, (pm * c_fail).sum() / sub))


selection_exact(8, 8 / 9)
print('  对照：sim/main/s1_judge_gate.out 第 3 节的模拟值 0.929 / 0.849 / 0.755 ；0.064 / 0.150 / 0.245')

h('R12. 落差门的精确误报率：不分层独立同分布拆分，P0 水平、完全没过拟合的程序（G = 0.10）')


def gap_reject_exact(R, P, G=0.10):
    pi_pos = 140 / 674
    f = R * pi_pos / (1 - pi_pos) * (1 - P) / P
    pa, pb, pc, pd = bpmf(96, R), bpmf(354, f), bpmf(44, R), bpmf(180, f)
    d = np.arange(181)
    bb = np.arange(355)
    tot = 0.0
    for c in range(45):
        if pc[c] < 1e-16:
            continue
        with np.errstate(invalid='ignore', divide='ignore'):
            pcd = np.where(c + d > 0, c / np.maximum(c + d, 1), np.nan)
        for a_ in range(97):
            if pa[a_] < 1e-16:
                continue
            w = pa[a_] * pc[c]
            if a_ / 96 - c / 44 > G + 1e-12:
                tot += w
                continue
            with np.errstate(invalid='ignore', divide='ignore'):
                pv = np.where(a_ + bb > 0, a_ / np.maximum(a_ + bb, 1), np.nan)
            okm = (pv[:, None] - pcd[None, :]) <= G + 1e-12      # 任一侧精确率未定义 -> 不合格
            tot += w * (1 - (pb[:, None] * pd[None, :] * okm).sum())
    return tot, f


def prec_var(npos, nneg, R, f):
    A_, B_ = np.meshgrid(np.arange(npos + 1), np.arange(nneg + 1), indexing='ij')
    W_ = bpmf(npos, R)[:, None] * bpmf(nneg, f)[None, :]
    ok = (A_ + B_) > 0
    P_ = np.where(ok, A_ / np.maximum(A_ + B_, 1), 0.0)
    w = W_[ok].sum()
    m1 = (W_ * P_)[ok].sum() / w
    return (W_ * P_ * P_)[ok].sum() / w - m1 * m1


for name, R, P in (('P0 水平（召回 0.40、精确率 0.836）', 0.40, 0.836), ('V8 水平（召回 0.45、精确率 0.829）', 0.45, 0.829)):
    rej, f = gap_reject_exact(R, P)
    sd_p = math.sqrt(prec_var(96, 354, R, f) + prec_var(44, 180, R, f))
    sd_r = math.sqrt(R * (1 - R) * (1 / 96 + 1 / 44))
    print('  %s：P(落差门拒绝) = %.4f ；两项落差的标准差 精确率 %.4f 召回 %.4f' % (name, rej, sd_p, sd_r))
print('  对照：sim/a2/s5_gap.out 的模拟值 0.2611（P0 水平），标准差 0.0947 / 0.0892')

h('R13. 只用检查集计数的 Neyman-Pearson 极限与现行规则（报告 02 的 2.3 节模型：召回增量 5 个百分点，真实边际精确率 0.8 对 0.5）')


def mech(q, dr):
    """报告 02 的 2.3 节：冠军漏判正例的救回概率 rho 与判负负例的新误报概率 phi。"""
    return dr / 0.6, (0.0 if q >= 1 else 140 * dr * (1 - q) / (523 * q))


(rho_g, phi_g), (rho_b, phi_b) = mech(0.8, 0.05), mech(0.5, 0.05)
fb_good, fb_bad = bpmf(176, phi_g), bpmf(176, phi_b)
print('  两个假设的 rho 相同：%.5f / %.5f ；P(dFP=0,1,2) 好 %.4f %.4f %.4f ，坏 %.4f %.4f %.4f'
      % (rho_g, rho_b, fb_good[0], fb_good[1], fb_good[2], fb_bad[0], fb_bad[1], fb_bad[2]))
lr = fb_good / np.maximum(fb_bad, 1e-300)
print('  似然比只依赖 dFP：dFP=0,1,2,3 时 %s ；单调下降 %s' % (' '.join('%.3f' % x for x in lr[:4]), bool(np.all(np.diff(lr[:40]) < 0))))


def np_power(alpha):
    """似然比检验：按 dFP 从小到大接受，在边界处随机化，使第一类错误恰为 alpha。"""
    cb, cg = np.cumsum(fb_bad), np.cumsum(fb_good)
    k = int(np.searchsorted(cb, alpha, side='right'))
    base_b = cb[k - 1] if k > 0 else 0.0
    base_g = cg[k - 1] if k > 0 else 0.0
    return base_g + (alpha - base_b) / fb_bad[k] * fb_good[k]


print('  第一类错误 0.05 / 0.10 / 0.20 / 0.26 / 0.286 时的极限功效：%s'
      % ' / '.join('%.4f' % np_power(a_) for a_ in (0.05, 0.10, 0.20, 0.26, 0.286)))
T13, F13 = np.meshgrid(np.arange(27), np.arange(177), indexing='ij')
pt13 = bpmf(26, rho_g)
cur = {nm: (pt13[:, None] * pf[None, :])[(2 * F13 - T13) <= 0].sum() for nm, pf in (('好', fb_good), ('坏', fb_bad))}
print('  现行代价规则 dTP >= 2 dFP：第一类错误 %.4f ，功效 %.4f（sim/a2/s4_rules.out 的 i 列 0.286 / 0.783，那里另加落差检查）'
      % (cur['坏'], cur['好']))
print('  同一第一类错误处的极限功效 %.4f ，差 %.4f' % (np_power(cur['坏']), np_power(cur['坏']) - cur['好']))
lo_, hi_ = 0.0, 1.0
for _ in range(60):
    mid_ = (lo_ + hi_) / 2
    lo_, hi_ = (mid_, hi_) if np_power(mid_) < cur['好'] else (lo_, mid_)
print('  极限检验达到同样功效 %.4f 所需的第一类错误 = %.4f' % (cur['好'], hi_))

h('R14. 单侧精确符号检验（只数改对、改错两类案例，即精确 McNemar 检验）的功效：真实 +4 TP、+1 FP')


def sign_power(alpha, etp=4.0, efp=1.0):
    T_, F_ = np.meshgrid(np.arange(27), np.arange(177), indexing='ij')
    W_ = bpmf(26, etp / 26)[:, None] * bpmf(176, efp / 176)[None, :]
    p_ = np.where(T_ + F_ > 0, stats.binom.sf(T_ - 1, np.maximum(T_ + F_, 1), 0.5), 1.0)
    return W_[p_ <= alpha + 1e-15].sum()


print('  alpha = 0.05 / 0.10 / 0.20 时功效 %.4f / %.4f / %.4f（sim/lit4_q3_mcnemar_power.out 的 4000 次模拟：0.173 / 0.298）'
      % (sign_power(0.05), sign_power(0.10), sign_power(0.20)))

h('R15. 命题 1 的反例：把“以 0.95 的概率不超过界”换成期望的上限')
b201 = nonadaptive(201, 224)
bias = majority(p_vote(224), 200) - 0.5
print('  若命题 1 的结论成立：期望偏差 <= 0.95 x %.4f + 0.05 x 0.5 = %.4f ；小世界 A（k=200）的精确期望偏差 %.4f'
      % (b201, 0.95 * b201 + 0.05 * 0.5, bias))
