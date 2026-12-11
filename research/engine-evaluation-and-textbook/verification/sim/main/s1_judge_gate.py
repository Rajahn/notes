"""S1 盲测三条件门禁的两类错误率（独立验算）。

口径：check = 44 正 / 180 负；冠军 P0 在 check 上 TP18 FP4 FN26 TN176；
visible = 96 正 / 354 负；P0 在 visible 上 TP38 FP7 FN58 TN347。
候选 = 冠军 OR 一条新分支；新分支在冠军判负的正例上以概率 a 命中，在冠军判负的负例上以概率 b 命中。
代价 FP:FN = 2:1。verdict 用仓库自己的 objective.frontier_verdict，
自助抽样序列与仓库 objective._resamples(seed=0, resamples=1000) 完全相同。
"""
import sys, math, random, itertools, json
sys.path.insert(0, str(__import__('pathlib').Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')) / 'cli' / 'iteration'))
import numpy as np
import objective as O

RNG = np.random.default_rng(20261208)
NPOS_C, NNEG_C = 44, 180
P0_C = dict(tp=18, fp=4, fn=26, tn=176)
NPOS_V, NNEG_V = 96, 354
P0_V = dict(tp=38, fp=7, fn=58, tn=347)
WFP, WFN = 2, 1
OBJ = O.Objective({'output': 'verdict', 'positive': ['POS'],
                   'costs': {'false_positive': WFP, 'false_negative': WFN}})

# ---------- 1. 用仓库的 paired 校准向量化实现 ----------
def rows(pos, pred):
    out = []
    for i, (p, q) in enumerate(zip(pos, pred)):
        correct = bool(p == q)
        cost = 0 if correct else (WFN if p else WFP)
        out.append({'case': 'c%04d' % i, 'group': 'c%04d' % i, 'expected': 'POS' if p else 'NEG',
                    'actual': 'POS' if q else 'NEG', 'status': 'resolved', 'correct': correct,
                    'expected_positive': bool(p), 'predicted_positive': bool(q), 'technical': False,
                    'unresolved': False, 'cost': str(cost)})
    return out

N = NPOS_C + NNEG_C
DRAWS = list(O._resamples(N, 1000, 0))                 # 与仓库逐位相同的自助抽样
W = np.zeros((1000, N), dtype=np.int32)
for r, draw in enumerate(DRAWS):
    np.add.at(W[r], draw, 1)

def pick_interval(values):
    values = sorted(values)
    if len(values) < 50:
        return None
    def pick(q):
        return values[min(len(values) - 1, max(0, int(math.floor(q * (len(values) - 1) + 0.5))))]
    return [round(pick(0.025), 6), round(pick(0.975), 6)]

def fast_verdict(pos, before, after):
    pos = np.asarray(pos, bool); before = np.asarray(before, bool); after = np.asarray(after, bool)
    def counts(pred):
        tp = W @ (pos & pred).astype(np.int32); fp = W @ (~pos & pred).astype(np.int32)
        fn = W @ (pos & ~pred).astype(np.int32)
        return tp, fp, fn
    tb, fb, nb = counts(before); ta, fa, na = counts(after)
    with np.errstate(divide='ignore', invalid='ignore'):
        pb = np.where(tb + fb > 0, tb / (tb + fb), np.nan); pa = np.where(ta + fa > 0, ta / (ta + fa), np.nan)
        rb = np.where(tb + nb > 0, tb / (tb + nb), np.nan); ra = np.where(ta + na > 0, ta / (ta + na), np.nan)
    dp = pa - pb; dr = ra - rb
    interval = {'precision': pick_interval([float(x) for x in dp[~np.isnan(dp)]]),
                'recall': pick_interval([float(x) for x in dr[~np.isnan(dr)]])}
    def metric(pred):
        tp = int((pos & pred).sum()); fp = int((~pos & pred).sum()); fn = int((pos & ~pred).sum())
        return (tp / (tp + fp) if tp + fp else None, tp / (tp + fn) if tp + fn else None)
    (p0, r0), (p1, r1) = metric(before), metric(after)
    delta = {'precision': None if p0 is None or p1 is None else round(p1 - p0, 6),
             'recall': None if r0 is None or r1 is None else round(r1 - r0, 6)}
    return O.frontier_verdict(delta, interval, 0.0), delta, interval

def population(dtp, dfp, rng):
    """随机摆放案例顺序（自助抽样按排序后的位置取样，摆放影响区间的细节）。"""
    labels = np.array([1] * NPOS_C + [0] * NNEG_C, bool)
    before = np.array([1] * P0_C['tp'] + [0] * P0_C['fn'] + [1] * P0_C['fp'] + [0] * P0_C['tn'], bool)
    after = before.copy()
    fn_idx = np.arange(P0_C['tp'], NPOS_C); tn_idx = np.arange(NPOS_C + P0_C['fp'], N)
    after[rng.choice(fn_idx, dtp, replace=False)] = True
    after[rng.choice(tn_idx, dfp, replace=False)] = True
    perm = rng.permutation(N)
    return labels[perm], before[perm], after[perm]

print('== 1. 向量化实现与仓库 objective.paired 的逐例核对 ==')
agree = 0; trials = 12
for t in range(trials):
    dtp, dfp = int(RNG.integers(0, 9)), int(RNG.integers(0, 9))
    pos, before, after = population(dtp, dfp, RNG)
    ref = O.paired(rows(pos, before), rows(pos, after), OBJ, resamples=1000, seed=0, case_ids=False)
    v, delta, interval = fast_verdict(pos, before, after)
    same = (v == ref['verdict'] and interval['precision'] == ref['delta_interval']['precision']
            and interval['recall'] == ref['delta_interval']['recall'])
    agree += same
    if t < 4:
        print('  dTP=%d dFP=%d  repo=%s  fast=%s  repo_int=%s' % (dtp, dfp, ref['verdict'], v, ref['delta_interval']))
print('  一致 %d / %d' % (agree, trials))
assert agree == trials

# ---------- 2. verdict 关于 (dTP, dFP) 的表 ----------
print('\n== 2. P(verdict = CONTRACTS | dTP, dFP)，每格 40 次随机摆放 ==')
MAXT, MAXF = 12, 14
contracts = np.zeros((MAXT + 1, MAXF + 1)); kinds = {}
for dtp in range(MAXT + 1):
    for dfp in range(MAXF + 1):
        tally = {}
        for _ in range(40):
            v, _, _ = fast_verdict(*population(dtp, dfp, RNG))
            tally[v] = tally.get(v, 0) + 1
        contracts[dtp, dfp] = tally.get('CONTRACTS', 0) / 40
        kinds[(dtp, dfp)] = tally
print('  行=dTP(0..%d)，列=dFP(0..%d)' % (MAXT, MAXF))
for dtp in range(0, MAXT + 1):
    print('  dTP=%2d ' % dtp + ' '.join('%4.2f' % contracts[dtp, dfp] for dfp in range(MAXF + 1)))
first = {dtp: next((dfp for dfp in range(MAXF + 1) if contracts[dtp, dfp] >= 0.5), None) for dtp in range(MAXT + 1)}
print('  使 CONTRACTS 概率≥0.5 的最小 dFP：', first)
print('  例：(0,3)->', kinds[(0, 3)], ' (0,6)->', kinds[(0, 6)], ' (2,2)->', kinds[(2, 2)], ' (4,1)->', kinds[(4, 1)],
      ' (8,1)->', kinds[(8, 1)])

# ---------- 3. 三条件门禁的通过概率（无选择效应） ----------
def binom_pmf(n, p):
    return np.array([math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)])

def exact_cost_pass(a, b):
    """P(dTP >= 2 dFP)，dTP~Bin(26,a)，dFP~Bin(176,b)。"""
    pt, pf = binom_pmf(26, a), binom_pmf(176, b)
    cdf_t_ge = np.cumsum(pt[::-1])[::-1]               # P(dTP >= k)
    total = 0.0
    for f, w in enumerate(pf):
        need = WFP * f // WFN if (WFP * f) % WFN == 0 else WFP * f // WFN + 1
        total += w * (cdf_t_ge[need] if need <= 26 else 0.0)
    return total

def simulate(a, b, n=200000, m=1, gap=0.10, rng=RNG, min_support=3):
    """m 个同质候选里取 visible 上代价下降最多者（须 dTP_v>=min_support 且 visible 净降代价），再送盲测。"""
    tv = rng.binomial(P0_V['fn'], a, size=(n, m)); fv = rng.binomial(P0_V['tn'], b, size=(n, m))
    gain = WFN * tv - WFP * fv
    gain_masked = np.where((tv >= min_support) & (gain > 0), gain, -10 ** 6)
    best = gain_masked.argmax(axis=1)
    idx = np.arange(n)
    tv, fv, g = tv[idx, best], fv[idx, best], gain_masked[idx, best]
    submitted = g > -10 ** 6
    tc = rng.binomial(P0_C['fn'], a, size=n); fc = rng.binomial(P0_C['tn'], b, size=n)
    cost_ok = (WFP * fc - WFN * tc) <= 0
    prec_fit = (P0_V['tp'] + tv) / (P0_V['tp'] + P0_V['fp'] + tv + fv)
    prec_chk = (P0_C['tp'] + tc) / (P0_C['tp'] + P0_C['fp'] + tc + fc)
    rec_fit = (P0_V['tp'] + tv) / NPOS_V; rec_chk = (P0_C['tp'] + tc) / NPOS_C
    gap_ok = (prec_fit - prec_chk <= gap + 1e-12) & (rec_fit - rec_chk <= gap + 1e-12)
    tci = np.minimum(tc, MAXT); fci = np.minimum(fc, MAXF)
    not_contract = rng.random(n) >= contracts[tci, fci]
    passed = cost_ok & gap_ok & not_contract
    s = submitted
    out = {'submit': s.mean(), 'pass|submit': (passed & s).sum() / max(1, s.sum()),
           'fail_cost': (~cost_ok & s).sum() / max(1, s.sum()), 'fail_gap': (~gap_ok & s).sum() / max(1, s.sum()),
           'fail_contracts': (~not_contract & s).sum() / max(1, s.sum()),
           'only_cost': (~cost_ok & gap_ok & not_contract & s).sum() / max(1, s.sum()),
           'only_gap': (cost_ok & ~gap_ok & not_contract & s).sum() / max(1, s.sum()),
           'E_dTPv': tv[s].mean() if s.any() else float('nan'), 'E_dFPv': fv[s].mean() if s.any() else float('nan')}
    return out

SCEN = [  # 名称, check 上期望新增 TP, 真实边际精确率
    ('大而干净 +8, 88.9%', 8, 8 / 9), ('干净 +4, 80%', 4, 0.80), ('小而干净 +2, 80%', 2, 0.80),
    ('长尾 +1, 90%', 1, 0.90), ('贴准入线 +4, 78%', 4, 0.78), ('盈亏点 +4, 66.7%', 4, 2 / 3),
    ('有害 +4, 50%', 4, 0.50), ('有害 +2, 50%', 2, 0.50), ('有害 +2, 40%', 2, 0.40),
    ('纯噪声 +0, E[FP]=1', 0, None), ('纯噪声 +0, E[FP]=2', 0, None)]
print('\n== 3. 三条件门禁通过概率（m=候选个数；m=1 表示无选择效应） ==')
print('  %-22s %6s %6s | %s' % ('情形', 'E[dTP]', 'E[dFP]', '精确 P(cost_check 通过)'))
table = {}
for name, etp, prec in SCEN:
    a = etp / P0_C['fn']
    efp = (2 if name.endswith('=2') else 1) if prec is None else etp * (1 - prec) / prec
    b = efp / P0_C['tn']
    table[name] = (a, b, etp, efp)
    print('  %-22s %6.2f %6.2f | %.4f' % (name, etp, efp, exact_cost_pass(a, b)))
for m in (1, 5, 20):
    print('\n  -- m = %d --' % m)
    print('  %-22s %7s %11s %9s %8s %10s %9s %8s %7s %7s' % ('情形', '送审率', '通过|送审', '败于代价', '败于落差', '败于CONTR', '仅代价', '仅落差', 'E dTPv', 'E dFPv'))
    for name, (a, b, etp, efp) in table.items():
        r = simulate(a, b, m=m)
        print('  %-22s %7.3f %11.3f %9.3f %8.3f %10.3f %9.3f %8.3f %7.2f %7.2f' % (
            name, r['submit'], r['pass|submit'], r['fail_cost'], r['fail_gap'], r['fail_contracts'], r['only_cost'],
            r['only_gap'], r['E_dTPv'], r['E_dFPv']))

# ---------- 4. 替代门禁的功效曲线：同样只回 1 比特 ----------
print('\n== 4. 替代门禁：通过概率 vs 真实边际精确率（check 期望 +4 TP；m=5 选择效应） ==')
def gates(a, b, n=300000, m=5, rng=RNG):
    tv = rng.binomial(P0_V['fn'], a, size=(n, m)); fv = rng.binomial(P0_V['tn'], b, size=(n, m))
    gain = WFN * tv - WFP * fv
    gm = np.where((tv >= 3) & (gain > 0), gain, -10 ** 6)
    best = gm.argmax(axis=1); idx = np.arange(n)
    tv, fv, g = tv[idx, best], fv[idx, best], gm[idx, best]
    s = g > -10 ** 6
    tc = rng.binomial(P0_C['fn'], a, size=n); fc = rng.binomial(P0_C['tn'], b, size=n)
    dl_c = WFP * fc - WFN * tc; dl_v = WFP * fv - WFN * tv
    res = {}
    res['G0 现行: dL_chk<=0'] = dl_c <= 0
    res['G1 容差: dL_chk<=1'] = dl_c <= 1
    res['G2 严格: dL_chk<0'] = dl_c < 0
    # 合并证据：check 全权 + visible 打折（折扣 c 抵消选择偏差），按样本量比例缩放到同一量纲
    for c in (0.25, 0.5):
        res['G3 合并(c=%.2f)' % c] = dl_c + c * dl_v * (224 / 450) <= 0
    # 准入汇率门禁：check 上按 3.6:1 计价（还差的 18 个 TP / 5 个可容 FP）
    res['G4 准入汇率 3.6:1'] = 3.6 * fc - tc <= 0
    # 单侧符号检验 alpha=0.05（仓库明确不采用，列作对照）
    sign = np.array([O.sign_test(int(t), int(f)) for t, f in zip(np.minimum(tc, 30), np.minimum(fc, 30))])
    res['G5 符号检验 0.05'] = sign <= 0.05
    return {k: (v & s).sum() / max(1, s.sum()) for k, v in res.items()}, s.mean()

precs = [0.40, 0.50, 0.60, 2 / 3, 0.72, 0.78, 0.80, 0.85, 0.90, 0.95]
names = None; lines = []
for prec in precs:
    a = 4 / P0_C['fn']; b = (4 * (1 - prec) / prec) / P0_C['tn']
    r, sub = gates(a, b)
    names = names or list(r)
    lines.append((prec, sub, r))
print('  %-8s %6s ' % ('真实精确率', '送审率') + ' '.join('%-20s' % n for n in names))
for prec, sub, r in lines:
    print('  %-8.3f %6.3f ' % (prec, sub) + ' '.join('%-20.3f' % r[n] for n in names))

# ---------- 5. 零命中候选：门禁空转 ----------
print('\n== 5. 稀有机制在 check 上零命中的概率与「空转通过」 ==')
for q, label in ((0.015, '1.5%'), (0.03, '3%'), (0.05, '5%')):
    print('  发生率 %s：check 224 例零载体命中概率 = %.3f；44 个正例里零命中概率 = %.3f' % (
        label, (1 - q) ** 224, (1 - q) ** 44))
print('  零命中时 dTP=dFP=0 → cost_check 平局通过；落差仅由 visible 侧增量决定：')
for dtpv in (2, 3, 5, 9, 10, 11):
    gap = (P0_V['tp'] + dtpv) / NPOS_V - P0_C['tp'] / NPOS_C
    print('    visible 新增 %2d TP、check 新增 0 → 召回落差 = %.4f %s' % (dtpv, gap, '(超限)' if gap > 0.10 else ''))
