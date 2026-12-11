#!/usr/bin/env python3
"""报告 04（路线图与研究机会）用到的全部新增数字。只用标准库；全部是精确计算，没有随机数。

运行：python3 -B parta04_checks.py > parta04_checks.out
人口口径取自实验复盘公开的汇总计数：可见集 96 正 / 354 负，检查集 44 正 / 180 负；
V8 可见 41/8/55，检查 22/5/22；预算 4,000 次调用，V8 用掉 2,240 次。
"""
import math
from statistics import NormalDist

Z = NormalDist()


def pmf(n, k, p):
    return math.comb(n, k) * p ** k * (1 - p) ** (n - k)


_PMF_CACHE = {}


def pmf_list(n, p):
    """[P(Bin(n,p)=k) for k=0..n]，逐项递推，带缓存。"""
    key = (n, p)
    if key not in _PMF_CACHE:
        if p <= 0:
            v = [1.0] + [0.0] * n
        elif p >= 1:
            v = [0.0] * n + [1.0]
        else:
            v = [0.0] * (n + 1)
            # 从众数附近用对数起步，避免 (1-p)^n 下溢
            v = [math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
                          + k * math.log(p) + (n - k) * math.log(1 - p)) for k in range(n + 1)]
        _PMF_CACHE[key] = v
    return _PMF_CACHE[key]


_TAIL_CACHE = {}


def tail_list(n, p):
    """[P(Bin(n,p)>=k) for k=0..n+1]"""
    key = (n, p)
    if key not in _TAIL_CACHE:
        v = pmf_list(n, p)
        t = [0.0] * (n + 2)
        for k in range(n, -1, -1):
            t[k] = t[k + 1] + v[k]
        _TAIL_CACHE[key] = t
    return _TAIL_CACHE[key]


def tail_ge(n, k, p):
    """P(Bin(n,p) >= k)"""
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    return tail_list(n, p)[k]


def cp_lower(x, n, conf=0.95):
    """单侧 Clopper-Pearson 下界：P(Bin(n,pL) >= x) = 1-conf。"""
    if x == 0:
        return 0.0
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if tail_ge(n, x, mid) > 1 - conf:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def cp_two_sided(x, n, conf=0.95):
    a = (1 - conf) / 2
    lo = 0.0 if x == 0 else _solve(lambda p: tail_ge(n, x, p) - a)
    hi = 1.0 if x == n else _solve(lambda p: (1 - tail_ge(n, x + 1, p)) - a, decreasing=True)
    return lo, hi


def _solve(f, decreasing=False):
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        v = f(mid)
        if (v > 0) != decreasing:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


print('== S1: 转录模块并入后的检查集收益分布（发生率 1.5%，路由链 0.9*0.9*0.9=0.729）==')
chain = 0.9 * 0.9 * 0.9
for name, n in (('检查集 224 例', 224), ('可见集 450 例', 450)):
    p = 0.015 * chain
    mean = n * p
    row = ' '.join('P(=%d)=%.3f' % (k, pmf(n, k, p)) for k in range(0, 6))
    print(' %s: 期望 %.2f 个；%s；P(>=1)=%.3f P(>=2)=%.3f P(>=3)=%.3f P(>=4)=%.3f' % (
        name, mean, row, tail_ge(n, 1, p), tail_ge(n, 2, p), tail_ge(n, 3, p), tail_ge(n, 4, p)))
for rg in (0.7, 0.9, 0.97):
    c = rg * 0.9 * 0.9
    print(' 路由召回 %.2f: 链 %.3f，检查集期望 %.2f 个，被路由漏掉的机制正例占比 %.3f' % (
        rg, c, 224 * 0.015 * c, (1 - rg) * 0.81))
print(' 并入期望值后: 检查集 TP %.2f / FP 5，召回 %.3f，精确率 %.3f' % (
    22 + 224 * 0.015 * chain, (22 + 224 * 0.015 * chain) / 44, (22 + 224 * 0.015 * chain) / (27 + 224 * 0.015 * chain)))

print()
print('== S2: 配对比较的分辨率：同一批正例上两种方法的精确符号检验（单侧 0.05）==')


def crit(d, alpha=0.05):
    """最小的 w 使 P(Bin(d,1/2) >= w) <= alpha；没有则返回 d+1。"""
    t = tail_list(d, 0.5)
    for w in range(0, d + 1):
        if t[w] <= alpha:
            return w
    return d + 1


CRIT = {}


def power_sign(n, p10, p01, alpha=0.05):
    """n 个正例；每例“甲对乙错”概率 p10、“甲错乙对”概率 p01；检验甲优于乙。"""
    pd = p10 + p01
    th = p10 / pd
    pdl = pmf_list(n, pd)
    tot = 0.0
    for d in range(0, n + 1):
        pdv = pdl[d]
        if pdv < 1e-15:
            continue
        key = (d, alpha)
        if key not in CRIT:
            CRIT[key] = crit(d, alpha)
        c = CRIT[key]
        if c <= d:
            tot += pdv * tail_ge(d, c, th)
    return tot


scen = [('召回差 10pp（0.15 / 0.05）', 0.15, 0.05), ('召回差 10pp（0.12 / 0.02）', 0.12, 0.02),
        ('召回差 10pp（0.20 / 0.10）', 0.20, 0.10), ('召回差 5pp（0.10 / 0.05）', 0.10, 0.05),
        ('召回差 5pp（0.07 / 0.02）', 0.07, 0.02)]
sizes = (44, 88, 132, 220, 440, 880)
for name, a, b in scen:
    row = '  '.join('%d: %.3f' % (n, power_sign(n, a, b)) for n in sizes)
    need = None
    for n in range(20, 4001):
        if power_sign(n, a, b) >= 0.8:
            # 检验功效随 n 有锯齿，要求其后 10 个 n 都不低于 0.8
            if all(power_sign(m, a, b) >= 0.8 for m in range(n, n + 10)):
                need = n
                break
    print(' %s: 功效 %s；达到 0.8 至少需要 %s 个正例' % (name, row, need))
print(' V6 对 V8（检查集 26 对 22，差 4 例）：若不一致的正例恰为 4:0，单侧 p=%.4f；6:2 时 p=%.4f；8:4 时 p=%.4f' % (
    tail_ge(4, 4, 0.5), tail_ge(8, 6, 0.5), tail_ge(12, 8, 0.5)))

print()
print('== S3: 多种子实验每臂所需的运行次数（双侧 0.05，功效 0.8，正态近似）==')
za, zb = Z.inv_cdf(0.975), Z.inv_cdf(0.8)
for ratio in (0.5, 0.75, 1.0, 1.5, 2.0):
    n = 2 * (za + zb) ** 2 * ratio ** 2
    print(' 种子间标准差 / 待检出差值 = %.2f: 每臂 %.1f -> %d 次' % (ratio, n, math.ceil(n)))
for rho in (0.0, 0.5, 0.8):
    n = (za + zb) ** 2 * 2 * (1 - rho) * 1.0
    print(' 配对设计（两臂共用种子与回执库，相关 %.1f），比值 1.0: %d 对' % (rho, math.ceil(n)))
print(' 实验包规模: 6 种方法 x 5 个种子 x 4000 次 = %d 次调用；x 16 个种子 = %d 次' % (6 * 5 * 4000, 6 * 16 * 4000))

print()
print('== S4: 校准需要的样本量 ==')
for eps in (0.05, 0.10):
    row = '  '.join('p=%.1f: %d' % (p, math.ceil(za ** 2 * p * (1 - p) / eps ** 2)) for p in (0.5, 0.8, 0.9))
    print(' 每个分箱把校准频率定到 ±%.2f（95%%，正态近似）: %s' % (eps, row))
for x, n in ((24, 30), (40, 50), (80, 100), (160, 200)):
    lo, hi = cp_two_sided(x, n)
    print(' 分箱内 %d/%d: 双侧 95%% 精确区间 [%.3f, %.3f]，半宽 %.3f' % (x, n, lo, hi, (hi - lo) / 2))
for pi in (0.015, 0.03, 0.05, 0.10, 96 / 450):
    print(' 发生率 %.3f 的概念: 可见集 450 例里期望正例 %.1f 个；攒够 30 个正例需要 %d 例' % (
        pi, 450 * pi, math.ceil(30 / pi)))
print(' 可见集 96 个正例若每箱至少 30 例正例: 至多 %d 箱' % (96 // 30))

print()
print('== S5: 蒸馏的触发条件用到的数 ==')
for eta in (0.05, 0.10, 0.20, 0.30, 0.40):
    print(' 教师标签翻转率 %.2f: 样本量放大倍数 1/(1-2η)^2 = %.2f；完美学生在教师标签上的表观准确率 %.2f' % (
        eta, 1 / (1 - 2 * eta) ** 2, 1 - eta))
for target in (0.80, 0.85, 0.90, 0.95):
    cells = []
    for errs in (0, 1, 2, 3):
        n = errs + 1
        while cp_lower(n - errs, n) < target:
            n += 1
        cells.append('%d 错: %d 例' % (errs, n))
    print(' 认证学生在某概念上的精确率 >= %.2f（单侧 95%%）所需的独立复核例数: %s' % (target, '  '.join(cells)))
# 触发的经济条件：月调用量 V、通用算子单价 c_big、学生单价 c_small、一次性成本 C0
for V, cb, cs, C0 in ((20000, 1.0, 0.05, 30000), (100000, 1.0, 0.05, 30000), (100000, 1.0, 0.2, 30000)):
    months = C0 / (V * (cb - cs))
    print(' 示意（假设值）: 月读取量 %d、单价比 %.2f : %.2f、一次性成本折合 %d 次通用调用 -> 回本 %.1f 个月' % (
        V, cb, cs, C0, months))

print()
print('== S6: 主动载体发现 ==')
for s in (0.05, 0.10, 0.15, 0.20):
    print(' 载体在残余漏判中的真实占比 %.2f: 55 例盘点中出现 >=1 次的概率 %.3f，>=3 次的概率 %.3f，期望 %.1f 例' % (
        s, tail_ge(55, 1, s), tail_ge(55, 3, s), 55 * s))
print(' 盘点 55 例时，占比 >= %.3f 的载体以 0.95 的概率至少出现一次' % (1 - 0.05 ** (1 / 55)))
print(' 示意（假设值）：可见集 450 例、残余漏判 55 例，每次调用的期望改对数 = 漏判中含载体数 x 命中率 / (全人口含载体数 + 试读 24)')
for name, share_all, share_miss, h in (('甲：随货标牌', 0.15, 0.20, 0.6), ('乙：实物主图', 0.60, 0.60, 0.2),
                                        ('丙：称重读数', 0.03, 0.09, 0.8)):
    m = 55 * share_miss
    reads = 450 * share_all + 24
    reads_all = reads + 224 * share_all
    print('  %s: 全人口占比 %.2f（%.1f 例），漏判中占比 %.2f（%.1f 例），命中率 %.1f -> 期望改对 %.1f，读取 %.0f 次，每次 %.3f；'
          '连同检查集补读 %.0f 次共 %.0f 次，每次 %.3f' % (
        name, share_all, 450 * share_all, share_miss, m, h, m * h, reads, m * h / reads,
        224 * share_all, reads_all, m * h / reads_all))
for missed in (1, 2, 3, 5):
    for audit in (15, 30):
        p0 = math.comb(55 - missed, audit) / math.comb(55, audit)
        print(' 路由富集抽检: 55 个残余漏判里有 %d 个是被路由漏掉的机制正例，不放回抽 %d 例，至少发现一例的概率 %.3f' % (
            missed, audit, 1 - p0))
print(' 盘点与闭表面板的调用: 开放盘点 55 + 闭表面板 450 = %d 次，占总预算 %.3f，占剩余预算 %.3f' % (
    505, 505 / 4000, 505 / 1760))
print(' 只对冠军判负的 %d 例做闭表面板: %d 次，占剩余预算 %.3f' % (450 - 49, 55 + 401, 456 / 1760))

print()
print('== S7: 冻结复用的倍数 ==')
print(' 归档 52 份程序 x 可见集 450 例 = %d 次“程序-案例”求值；V8 全程 2240 次调用，每次调用支撑 %.1f 次求值' % (
    52 * 450, 52 * 450 / 2240))
print(' 每个候选都重测时，4000 次预算至多支撑 %.1f 个候选的可见集全量评估（按每案 1 次调用）；可见加检查 674 例时 %.1f 个' % (
    4000 / 450, 4000 / 674))
print(' 3 例小批门控下每个候选 3 次调用: 4000 次可试 %d 个候选，但真有 +5pp 的候选过门概率只有 0.208（报告 01 的 6.1 节）' % (4000 // 3))

print()
print('== S8: 随时有效的证据账（长期方案里的 e 过程）==')
for th in (0.75, 0.8, 0.9):
    up, dn = 2 * th, 2 * (1 - th)
    out = []
    for losses in (0, 1, 2):
        w = 0
        while up ** w * dn ** losses < 20:
            w += 1
        out.append('%d 负时需 %d 胜' % (losses, w))
    print(' 备择胜率 %.2f（每胜乘 %.1f，每负乘 %.1f），证据达到 20: %s' % (th, up, dn, '；'.join(out)))
print(' 固定样本的单侧符号检验 5:0 即 p=%.4f；随时有效的检验在同样的备择下要 %d 连胜，这是允许随时停下所付的代价' % (
    tail_ge(5, 5, 0.5), 8))
for q0, q1 in ((2 / 3, 0.85), (0.8, 0.9), (0.8, 0.95)):
    up, dn = q1 / q0, (1 - q1) / (1 - q0)
    out = []
    for fps in (0, 1, 2):
        w = 0
        while up ** w * dn ** fps < 20:
            w += 1
        out.append('%d 个误报时需 %d 个真阳性' % (fps, w))
    k = 1
    while 0.05 ** (1 / k) < q0:
        k += 1
    print(' 机制的边际精确率，原假设 q<=%.3f，备择 %.2f（每个真阳性乘 %.3f，每个误报乘 %.3f；一个误报抵 %.1f 个真阳性），证据达到 20: %s；'
          '固定样本下全对 %d 例即可' % (q0, q1, up, dn, -math.log(dn) / math.log(up), '；'.join(out), k))

print()
print('== S9: 发“证书”需要多大的封存人口（单侧精确下界 >= 0.8）==')


def cert_power(n, true, target=0.8, alpha=0.05):
    t = tail_list(n, target)
    xc = None
    for x in range(0, n + 1):
        if t[x] <= alpha:
            xc = x
            break
    if xc is None:
        return 0.0
    return tail_ge(n, xc, true)


for alpha in (0.05, 0.025):
    for true in (0.85, 0.88, 0.90, 0.92):
        res = []
        for want in (0.8, 0.9):
            n = 10
            while True:
                if cert_power(n, true, 0.8, alpha) >= want and all(
                        cert_power(m, true, 0.8, alpha) >= want for m in range(n, n + 15)):
                    break
                n += 1
            res.append('把握 %.1f: %d 例' % (want, n))
        print(' 显著性 %.3f，真实水平 %.2f: %s' % (alpha, true, '；'.join(res)))
for n in (44, 88, 132, 220, 440):
    print(' 分母 %d: 真实 0.85 时拿到证书的概率 %.3f；0.88 时 %.3f；0.90 时 %.3f；需要读数不低于 %.3f' % (
        n, cert_power(n, 0.85), cert_power(n, 0.88), cert_power(n, 0.90),
        next(x for x in range(n + 1) if tail_ge(n, x, 0.8) <= 0.05) / n))
print(' 正例率 44/224=%.3f 时，132 个正例对应 %d 例人口，220 个对应 %d 例，440 个对应 %d 例' % (
    44 / 224, math.ceil(132 / (44 / 224)), math.ceil(220 / (44 / 224)), math.ceil(440 / (44 / 224))))

print()
print('== S10: 近期动作的额度算术（与报告 03 的 S8 对应）==')


def line(tp, fp, pos, pstar=0.8, rstar=0.8):
    need = math.ceil(rstar * pos - 1e-9) - tp
    room = math.floor((tp + need) * (1 - pstar) / pstar + 1e-9) - fp
    return need, room, (need / (need + room) if need + room > 0 else float('nan'))


for label, tp, fp in (('V8 检查集现状', 22, 5), ('并入转录模块（+2 真 0 假）', 24, 5), ('再净化 1 个存量误报', 24, 4),
                      ('再净化 2 个存量误报', 24, 3), ('再净化 3 个存量误报', 24, 2)):
    need, room, lam = line(tp, fp, 44)
    print(' %s: TP/FP %d/%d，精确率 %.3f，召回 %.3f，还差 %d，还容 %d，准入线 %.3f' % (
        label, tp, fp, tp / (tp + fp), tp / 44, need, room, lam))
for q in (0.70, 0.75, 0.80, 0.85):
    # 还差 need 个真阳性、还容 room 个误报、每个新增判正独立且以概率 q 为真：在攒够 need 个真阳性之前误报不超过 room 的概率
    for label, need, room in (('现状 14/4', 14, 4), ('并入并净化 2 个后 12/6', 12, 6)):
        # 负二项：第 need 个成功之前的失败数 <= room
        pr = sum(math.comb(need - 1 + j, j) * q ** need * (1 - q) ** j for j in range(0, room + 1))
        print(' 新增判正的真实精确率 %.2f，%s: 额度够用的概率 %.3f' % (q, label, pr))

print()
print('== S11: 线上监控：由判正率反推发生率与精确率（V8 检查集的工作点：真阳性率 22/44，误报率 5/180）==')
t, f = 22 / 44, 5 / 180
for q in (0.12, 0.1137, 0.10, 0.0986, 0.075, 0.0514):
    pi = (q - f) / (t - f)
    prec = t * pi / q
    print(' 线上判正率 %.4f -> 发生率 %.3f，精确率 %.3f' % (q, pi, prec))
pi_min = 0.8 * f / (t - 0.8 * t + 0.8 * f)  # 由 t*pi/(t*pi+f*(1-pi)) >= 0.8 解出
pi_min = (0.8 * f) / (0.2 * t + 0.8 * f)
print(' 守住 0.8 的最低发生率 %.3f，对应判正率 %.4f' % (pi_min, t * pi_min + f * (1 - pi_min)))

print()
print('== S12: 相关读数的有效票数 n/(1+(n-1)r)，r=0.683 ==')
for n in (2, 3, 5, 10):
    print(' %d 道同源近义题: 有效票数 %.3f' % (n, n / (1 + (n - 1) * 0.683)))
print(' 极限 1/r = %.3f；三个各 0.25 的干扰项，“任一成立”的概率 1-0.75^3 = %.4f，取最大值只有 0.25' % (1 / 0.683, 1 - 0.75 ** 3))

print()
print('== S13: V8 那一次采用与准入线 ==')
for label, tp, fp, pos, a, b in (('可见集（父版 P0 38/7）', 38, 7, 96, 3, 1), ('检查集（父版 P0 18/4）', 18, 4, 44, 4, 1),
                                  ('两侧合并（父版 56/11）', 56, 11, 140, 7, 2)):
    need, room, lam = line(tp, fp, pos)
    print(' %s: 还差 %d，还容 %d，准入线 %.4f；增量 +%d/+%d 的边际精确率 %.4f（%s）' % (
        label, need, room, lam, a, b, a / (a + b), '线上' if a / (a + b) >= lam else '线下'))

print()
print('== S14: 近期动作的调用账 ==')
vis_neg, chk_neg = 450 - 49, 224 - 27
rest = 4000 - 2240
for label, calls in (('开放盘点（55 个残余漏判）', 55), ('路由面板（冠军判负：可见 %d + 检查 %d）' % (vis_neg, chk_neg), vis_neg + chk_neg),
                     ('专项补读', 130), ('五层诊断', 85), ('污渍半成品提纯', 21)):
    print(' %s: %d 次，占剩余预算 %.3f' % (label, calls, calls / rest))
tot = 55 + vis_neg + chk_neg + 130 + 85 + 21
print(' 合计 %d 次，占剩余预算 %.3f，余 %d 次' % (tot, tot / rest, rest - tot))

print()
print('== S15: 发生率变化时，成证阈值在参考后验尺度上的位置（参考发生率 44/224，门槛 0.8）==')
pi0 = 44 / 224
for pi1 in (0.25, 44 / 224, 0.15, 0.10, 0.05):
    k = (pi1 * (1 - pi0)) / (pi0 * (1 - pi1))
    odds0 = (0.8 / 0.2) / k
    print(' 线上发生率 %.3f: 后验赔率乘以 %.3f；参考尺度上的阈值须不低于 %.3f' % (pi1, k, odds0 / (1 + odds0)))
print(' 达标所需的平均效率: 可见集还差 36 个真阳性 / 余 %d 次调用 = %.3f 个每次' % (rest - tot, 36 / (rest - tot)))
for name, dtp, calls in (('V6（2618-815 次，可见集 +11 个真阳性）', 11, 2618 - 815), ('V8（2240-815 次，可见集 +3 个真阳性）', 3, 2240 - 815)):
    eff = dtp / calls
    print(' %s: 每次调用 %.4f 个；达标所需效率是它的 %.1f 倍' % (name, eff, (36 / (rest - tot)) / eff))
for eff in (0.02, 0.041, 0.07, 0.10):
    print(' 若此后的平均效率是每次 %.3f 个: 补齐可见集 36 个真阳性需要 %d 次调用' % (eff, math.ceil(36 / eff)))
reserve = 36 * 2.5 + 30
left = rest - tot - reserve
print(' 预留（假设值）: 交付前整案复读 36 例 x 每案 2.5 次读取 + 路由富集抽检 30 次 = %d 次；可用于搜索的 %d 次，所需效率 %.3f 个每次' % (
    reserve, left, 36 / left))
for name, dtp, calls in (('V6', 11, 2618 - 815), ('V8', 3, 2240 - 815)):
    print('  相对 %s 的实际效率: %.1f 倍' % (name, (36 / left) / (dtp / calls)))
vis_gain_tr = 450 * 0.015 * 0.729          # 转录模块并入后可见集的期望新增真阳性（S1）
print(' 第一周动作自己的产出: 转录模块期望 +%.2f 个可见集真阳性；污渍半成品提纯后新增 0 到 12 个（与现冠军的重叠未核实）' % vis_gain_tr)
print('  第一周 889 次调用的效率: %.4f 到 %.4f 个每次' % (vis_gain_tr / tot, (vis_gain_tr + 12) / tot))
for label, gap in (('第一周什么都没并入', 36.0), ('只并入转录模块', 36 - vis_gain_tr), ('转录模块加污渍分支的 12 个', 36 - vis_gain_tr - 12)):
    need = gap / left
    print('  %s: 可见集还差 %.1f 个，所需效率 %.4f 个每次，是 V6 实际效率的 %.1f 倍、V8 的 %.1f 倍；占 55 个残余漏判的 %.0f%%' % (
        label, gap, need, need / (11 / (2618 - 815)), need / (3 / (2240 - 815)), 100 * gap / 55))

print()
print('== S16: 第三种结局（转人工）的算术：检查集 V8 现状 22/5/22，冠军判负 197 例里有 22 个正例 ==')
print(' 冠军判负人口的正例浓度 22/197 = %.3f' % (22 / 197))
need_human = math.ceil(0.8 * 44) - 22          # 由人工接住的正例数（系统口径）
need_out = math.ceil(44 - 22 / 0.8)            # 移出可判人口的正例数（可判人口口径）
print(' 系统口径（转人工的正例算判对）: 需要接住 %d 个正例；可判人口口径（召回只在自动判定的人口内算）: 需要移出 %d 个正例' % (
    need_human, need_out))
for rb in (22 / 197, 0.3, 0.5, 0.7):
    n1 = math.ceil(need_human / rb)
    n2 = math.ceil(need_out / rb)
    print(' 中间档的正例浓度 %.3f: 系统口径转人工 %d 例（占 224 例的 %.1f%%）；可判人口口径转人工 %d 例（%.1f%%），自动判定覆盖 %.1f%%，'
          '可判人口内召回 %.3f、精确率 %.3f' % (rb, n1, 100 * n1 / 224, n2, 100 * n2 / 224, 100 * (1 - n2 / 224),
                                     22 / (44 - n2 * rb), 22 / 27))

print()
print('== S17: 活的评估人口：检查集退役并入可见池之后 ==')
for k in (0, 1, 2, 3):
    pool = 450 + (224 if k >= 1 else 0) + 672 * max(0, k - 1)
    print(' 退役 %d 份检查集后，可见池 %d 例: 发生率 1.5%% 的机制期望命中 %.1f 个，3%% 的 %.1f 个，5%% 的 %.1f 个；正例约 %.0f 个' % (
        k, pool, 0.015 * pool, 0.03 * pool, 0.05 * pool, pool * 96 / 450))
print(' 序贯检验（原假设 2/3 对备择 0.85，两类错误各 0.1）期望需要的命中数: Wald 近似 16.9 与 20.3，精确值 20.0 与 22.8（报告 01 第 5 节 E 线）')
for n in (224, 672, 1120):
    print(' 一份 %d 例的检查集: 五票标注 %d 票；若争议案（1–4 票）占 %.3f，五票一致的约 %.0f 例' % (
        n, 5 * n, 86 / 760, n * (1 - 86 / 760)))
print(' 每月新增 L 例带标签案例时，攒一份 672 例检查集需要 672/L 个月: L=100 -> %.1f；L=300 -> %.1f；L=1000 -> %.1f' % (
    672 / 100, 672 / 300, 672 / 1000))

print()
print('== S18: 重新采样的噪声底：同一份程序量两遍，召回读数相差多少 ==')
for phi in (0.02, 0.05, 0.08):
    d = 2 * phi * (1 - phi)
    print(' 逐案翻判率 %.2f: 两次独立评估在一个案例上不一致的概率 %.4f；96 个正例上召回差的标准差 %.4f，44 个正例上 %.4f；'
          '95%% 的波动范围（96 个正例）±%.3f' % (phi, d, math.sqrt(d / 96), math.sqrt(d / 44), 1.96 * math.sqrt(d / 96)))
print(' 冻结重放下，两份程序共用的读数逐案相同，这一项恒为 0；不同的只是它们真有差别的读数')
for d_rate in (0.03, 0.05, 0.10):
    base = 0.5      # 两份候选的召回都在 0.5 上下（V8 的现状）
    print(' 两份候选只在 %.0f%% 的正例上输出不同: 配对差的逐案方差不超过 %.3f；若两臂各抽各的样本，逐案方差是 2p(1-p)=%.3f（p=%.1f）；'
          '达到同样精度，配对所需的正例数是后者的 %.2f 倍' % (100 * d_rate, d_rate, 2 * base * (1 - base), base,
                                           d_rate / (2 * base * (1 - base))))

print()
print('== S19: 见证集的小例子：O = (g and t) or s，三个读数都为真 ==')
import itertools
def shapley(players, v):
    n = len(players)
    out = dict((p, 0.0) for p in players)
    for order in itertools.permutations(players):
        seen = set()
        for p in order:
            before = v(seen)
            seen.add(p)
            out[p] += (v(seen) - before)
    f = math.factorial(n)
    return dict((p, out[p] / f) for p in players)
v_reads = lambda S: 1.0 if ({'g', 't'} <= S or 's' in S) else 0.0
sh = shapley(['g', 't', 's'], v_reads)
print(' 读数层的 Shapley 份额: g=%.4f t=%.4f s=%.4f（和 %.4f）' % (sh['g'], sh['t'], sh['s'], sum(sh.values())))
v_br = lambda S: 1.0 if S else 0.0
sb = shapley(['B1', 'B2'], v_br)
print(' 分支层的 Shapley 份额: B1=%.4f B2=%.4f；留一边际: B1=%d B2=%d（去掉任何一条，另一条仍然判正）' % (
    sb['B1'], sb['B2'], 0, 0))
print(' 最小见证集的个数: k 条“两读数之与”的分支取“或”为 k 个；k 个“两读数之或”取“与”为 2^k 个: k=4 -> %d，k=8 -> %d，k=16 -> %d' % (
    2 ** 4, 2 ** 8, 2 ** 16))
print(' 置换重演的最小 p 值 1/(B+1): B=19 -> %.3f；B=99 -> %.3f' % (1 / 20, 1 / 100))

print()
print('== S20: 公开基准的规模（由 S2 的正例数折合，正例占比 44/224）==')
for label, lo, hi in (('相差 10 个百分点', 94, 199), ('相差 5 个百分点', 240, 398)):
    print(' %s: 需要正例 %d–%d 个，折合 %d–%d 例' % (label, lo, hi, math.ceil(lo / (44 / 224)), math.ceil(hi / (44 / 224))))

