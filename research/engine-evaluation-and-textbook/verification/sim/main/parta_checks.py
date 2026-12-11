"""Part A 报告中新增数字的核对脚本（纯算术与小型枚举，不读取任何业务数据、不调用任何外部服务）。"""
from fractions import Fraction as F
from math import comb, log, sqrt, ceil, floor


def section(title):
    print('\n== ' + title)


# ---------------------------------------------------------------- 02 §1
section('02 §1.5 复读 0/36 翻转的二项上界')
print(' 单侧 95%% 上界 = %.4f ; 双侧 95%% 上界 = %.4f' % (1 - 0.05 ** (1 / 36), 1 - 0.025 ** (1 / 36)))
print(' 若逐案翻判率恰为该上界，224 例检查集的期望翻判数 = %.1f' % (224 * (1 - 0.05 ** (1 / 36))))

section('02 §1.4 合取的并行派发与顺序派发（每次调用计 1）')
for p_false in (0.5, 0.8, 0.91):
    seq = 1 + (1 - p_false)          # 先问 a；a 为真才问 b
    print(' P(a=false)=%.2f: 并行 2.00 次/案, 顺序 %.2f 次/案, 节省 %.1f%%' % (p_false, seq, 100 * (1 - seq / 2)))
# 串联检验的最优顺序：按 c_i / P(第 i 项终止) 升序
tests = [('a', 1.0, 0.30), ('b', 1.0, 0.70), ('c', 2.0, 0.90)]   # (名, 单价, 终止概率=该项为 false 的概率)
import itertools
best = None
for order in itertools.permutations(tests):
    cost, alive = 0.0, 1.0
    for _, c, stop in order:
        cost += alive * c
        alive *= (1 - stop)
    if best is None or cost < best[0]:
        best = (cost, [t[0] for t in order])
    print('  顺序 %s 期望代价 %.3f' % (''.join(t[0] for t in order), cost))
print(' 最优顺序', best[1], '期望代价 %.3f' % best[0], '; 按 c/stop 升序 =',
      [t[0] for t in sorted(tests, key=lambda t: t[1] / t[2])])

section('02 §1.7 阶梯：实现的“帐篷” vs 保序投影（PAVA），y_e=0.50, s=0.10')
ye, s = 0.50, 0.10
for yt in (0.55, 0.60, 0.70, 0.80, 0.90, 0.99):
    upper = min(yt, ye + s)
    viol = max(0.0, yt - ye - s)
    net = upper - viol
    pava = yt if yt <= ye + s else (yt + ye + s) / 2
    print('  y_t=%.2f: 实现 net=%.3f ; 保序投影=%.3f' % (yt, net, pava))

section('02 §1.7 多干扰项：max、和（Bonferroni/Fréchet 下界）、noisy-OR')
yt = 0.90
for cs in ((0.25,), (0.25, 0.25), (0.25, 0.25, 0.25)):
    mx, sm = max(cs), sum(cs)
    prod = 1.0
    for c in cs:
        prod *= (1 - c)
    print('  干扰 %s: y_t-max=%.3f ; max(0,y_t-sum)=%.3f ; noisy-OR P_any=%.4f' % (cs, yt - mx, max(0.0, yt - sm), 1 - prod))

section('02 §1.8 K 作为绝对泛化证书：Occam 界在 n=450 时的数值')
from math import log as ln
for kbytes in (4840, 4928, 88):
    bits = 8 * kbytes
    eps = sqrt((bits * ln(2) + ln(1 / 0.05)) / (2 * 450))
    print('  K=%d 字节=%d 比特: sqrt((K ln2 + ln(1/δ))/(2n)) = %.2f' % (kbytes, bits, eps))


# ---------------------------------------------------------------- 02 §2
from math import exp, lgamma


def binom_pmf(n, p):
    return [comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)]


def hyper_tail_ge(N, K, n, x):
    """P(X >= x), X ~ 超几何(总体 N, 其中 K 个“检查集”案例，抽 n 个)"""
    return sum(comb(K, j) * comb(N - K, n - j) for j in range(x, min(K, n) + 1)) / comb(N, n)


def cp_interval(k, n, alpha=0.05):
    """Clopper–Pearson 区间，二分法求解（不依赖 scipy）"""
    def cdf(p, kk):
        return sum(comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(kk + 1))
    lo, hi = 0.0, 1.0
    if k > 0:
        a, b = 0.0, 1.0
        for _ in range(80):
            m = (a + b) / 2
            if 1 - cdf(m, k - 1) < alpha / 2:
                a = m
            else:
                b = m
        lo = (a + b) / 2
    if k < n:
        a, b = 0.0, 1.0
        for _ in range(80):
            m = (a + b) / 2
            if cdf(m, k) > alpha / 2:
                a = m
            else:
                b = m
        hi = (a + b) / 2
    return lo, hi


section('02 §2.1 四个版本计数的代价与增量（复盘 4.1 表）')
book = {'P0': ((38, 7, 58), (18, 4, 26)), 'V8': ((41, 8, 55), (22, 5, 22)), 'V6': ((49, 7, 47), (26, 5, 18))}
for name, (vis, chk) in book.items():
    for role, (tp, fp, fn) in (('visible', vis), ('check', chk)):
        print('  %s %-7s TP/FP/FN=%d/%d/%d  P=%.4f R=%.4f  L=FN+2FP=%d' % (name, role, tp, fp, fn, tp / (tp + fp), tp / (tp + fn), fn + 2 * fp))
for name in ('V8', 'V6'):
    (tv, fv, _), (tc, fc, _) = book[name]
    (tv0, fv0, nv0), (tc0, fc0, nc0) = book['P0']
    av, bv, ac, bc = tv - tv0, fv - fv0, tc - tc0, fc - fc0
    tot = av + ac
    print('  %s 相对 P0: visible +%d TP/%+d FP（可救回 %d，救回率 %.3f）; check +%d TP/%+d FP（可救回 %d，救回率 %.3f）'
          % (name, av, bv, nv0, av / nv0, ac, bc, nc0, ac / nc0))
    print('     两侧救回率相同时 P(check 救回 >= %d | 合计 %d) = %.4f ; 合并救回率 %.4f → 召回增量估计 %+.4f（check 读数 %+.4f）'
          % (ac, tot, hyper_tail_ge(nv0 + nc0, nc0, tot, ac), tot / (nv0 + nc0), tot / (nv0 + nc0) * (nv0 + nc0) / (96 + 44), ac / 44))
    lo, hi = cp_interval(ac, nc0)
    print('     check 救回率 %d/%d 的 95%% Clopper–Pearson 区间 [%.4f, %.4f] → 召回增量区间 [%+.4f, %+.4f]'
          % (ac, nc0, lo, hi, lo * nc0 / 44, hi * nc0 / 44))
print('  V8 在 check 上 4 例改对 / 1 例改错的单侧符号检验 p = %.4f' % (sum(comb(5, j) for j in (4, 5)) / 32))

section('02 §2.2 模型口径下的门禁通过率（候选 = 父版 OR 新分支；Δr 为召回增量，q 为新增判正的真实精确率）')


def rates(dr, q):
    return dr / 0.6, 140 * dr * (1 - q) / (523 * q)


def pass_tables(dr, q, eps=1):
    rho, phi = rates(dr, q)
    av, bv = binom_pmf(58, rho), binom_pmf(347, phi)
    ac, bc = binom_pmf(26, rho), binom_pmf(176, phi)
    judge = sum(ac[a] * bc[b] for a in range(27) for b in range(min(177, a // 2 + 1)))          # a_c >= 2 b_c
    choose = sum(av[a] * bv[b] for a in range(3, 59) for b in range(0, 60) if a - 2 * b > eps)      # 支持>=3 且严格胜出窗口
    support = sum(av[a] for a in range(3))
    return judge, choose, judge * choose, support


for q in (0.5, 0.6, 2 / 3, 0.8, 0.9):
    j, c, chain, sup = pass_tables(0.05, q)
    print('  Δr=5pp q=%.3f: judge 代价条件 %.3f ; choose(支持>=3 且 a-2b>1) %.3f ; 两道串联 %.3f ; P(a_v<3)=%.3f' % (q, j, c, chain, sup))

section('02 §2.3 两道门槛串联 vs 合并统计量（Δr=5pp；合并要求可见侧数据未被挑选污染）')
import itertools as it


def pooled(dr, q, rule):
    rho, phi = rates(dr, q)
    a, b = binom_pmf(84, rho), binom_pmf(523, phi)
    return sum(a[i] * b[j] for i in range(85) for j in range(0, 80) if rule(i, j))


rules = [('合并代价 a-2b>=1', lambda a, b: a - 2 * b >= 1), ('合并代价 a-2b>=3', lambda a, b: a - 2 * b >= 3),
         ('合并 FP 计数 b<=2', lambda a, b: b <= 2), ('合并 FP 计数 b<=3', lambda a, b: b <= 3)]
print('  %-22s %s' % ('规则', '  '.join('q=%.3f' % q for q in (0.5, 0.6, 2 / 3, 0.8, 0.9))))
row = []
for q in (0.5, 0.6, 2 / 3, 0.8, 0.9):
    row.append(pass_tables(0.05, q)[2])
print('  %-22s %s' % ('现行串联(ε=1)', '  '.join('%.3f  ' % v for v in row)))
row = []
for q in (0.5, 0.6, 2 / 3, 0.8, 0.9):
    row.append(pass_tables(0.05, q)[0])
print('  %-22s %s' % ('只看 check 代价条件', '  '.join('%.3f  ' % v for v in row)))
for name, rule in rules:
    print('  %-22s %s' % (name, '  '.join('%.3f  ' % pooled(0.05, q, rule) for q in (0.5, 0.6, 2 / 3, 0.8, 0.9))))

section('02 §2.4 落差：水平差规则 vs 增量的精确检验（只在可见集成立的 k 个改对，check 上 0 个）')
gp0, gr0 = 38 / 45 - 18 / 22, 38 / 96 - 18 / 44
print('  P0 自带落差: 精确率 %+.4f, 召回 %+.4f' % (gp0, gr0))
for k in range(3, 13):
    level = (38 + k) / 96 - 18 / 44
    p = comb(58, k) / comb(84, k)          # P(check 救回 0 | 合计 k 个，两侧救回率相同)
    print('  k=%2d: 召回水平落差 %.4f %s ; 精确检验 p=%.4f %s' % (k, level, '超限' if level > 0.10 else '    ', p, '<0.05' if p < 0.05 else ''))
for k in range(1, 6):
    print('  只在可见集去掉 %d 个 FP: 精确率水平落差 %.4f %s' % (k, 38 / (45 - k) - 18 / 22, '超限' if 38 / (45 - k) - 18 / 22 > 0.10 else ''))

section('02 §2.5 一次付费提问的结果数与比特')
print('  verdict 5 值 × cost_check 2 值 × gap_check 2 值 = 20 种 = %.3f 比特；12 次 = %.1f 比特；20 次 = %.1f 比特' % (log(20, 2), 12 * log(20, 2), 20 * log(20, 2)))
print('  只记通过/不通过且至多 f 次不通过：f=1 → %d 种 = %.2f 比特；f=2 → %d 种 = %.2f 比特' % (13, log(13, 2), 79, log(79, 2)))

section('02 §3.7 从 V8 到双 80%：+14 TP 途中 FP 不超过 4 的概率（新增判正逐个独立、真实精确率 q）')
for q in (14 / 18, 0.80, 0.85, 0.90, 0.95):
    p = sum(comb(13 + j, j) * q ** 14 * (1 - q) ** j for j in range(5))
    print('  q=%.3f: P(FP<=4) = %.3f' % (q, p))

section('02 §2.3 合并判定的保守口径：可见侧只计机制冻结之后才测的案例')


def pooled_n(dr, q, n_fn, n_tn, rule):
    rho, phi = rates(dr, q)
    a, b = binom_pmf(n_fn, rho), binom_pmf(n_tn, phi)
    return sum(a[i] * b[j] for i in range(n_fn + 1) for j in range(0, 80) if rule(i, j))


for label, n_fn, n_tn in (('全部可见集+检查集（84 个可救回正例, 523 个真负例）', 84, 523),
                          ('可见集去掉 24 例试读后+检查集（72, 511）', 72, 511),
                          ('只有扩量批 168 例+检查集（48, 306）', 48, 306)):
    print('  ' + label)
    for name, rule in (('a-2b>=1', lambda a, b: a - 2 * b >= 1), ('b<=2', lambda a, b: b <= 2), ('b<=1', lambda a, b: b <= 1)):
        print('     %-8s %s' % (name, '  '.join('q=%.2f:%.3f' % (q, pooled_n(0.05, q, n_fn, n_tn, rule)) for q in (0.5, 0.6, 2 / 3, 0.8, 0.9))))

section('02 §2.6 真实水平为 (p, r) 的程序在 check（44 正 / 180 负）上读出双 80% 的概率')
for p, r in ((0.80, 0.80), (0.83, 0.83), (0.85, 0.85), (0.88, 0.88), (0.90, 0.90), (0.90, 0.80), (0.80, 0.90)):
    e_tp = 44 * r
    fpr = e_tp * (1 - p) / p / 180          # 使期望精确率（按期望计数）为 p 的误报率
    tp_pmf, fp_pmf = binom_pmf(44, r), binom_pmf(180, fpr)
    ok = sum(tp_pmf[t] * fp_pmf[f] for t in range(36, 45) for f in range(0, 181) if 4 * f <= t)
    rec = sum(tp_pmf[36:])
    print('  真实 P=%.2f R=%.2f: 召回读数>=0.8 的概率 %.3f ; 双 80%% 的概率 %.3f' % (p, r, rec, ok))

section('02 §2.8 分诊：P(真阳性 | 参考可疑) = τm / (τm + (1-τ)s), m = (1-R_r) + κ R_r, R_r = 0.4')
for tau in (0.70, 0.85):
    for kappa in (0.0, 1.0):
        m = 0.6 + kappa * 0.4
        vals = ['s=%.2f:%.3f' % (s, tau * m / (tau * m + (1 - tau) * s)) for s in (1.0, 0.7, 0.41)]
        print('  τ=%.2f κ=%.0f: %s ; η(s=0.7)=%.3f' % (tau, kappa, '  '.join(vals), tau * m + (1 - tau) * 0.7))
print('  τ=0.70 时要达到 0.85 所需的 m/s = %.2f' % (0.85 * 0.30 / (0.15 * 0.70)))
for eta in (0.70, 0.85, 0.95):
    print('  η=%.2f: 救回 k 例、扣减后不足 3 例的概率 ' % eta + '  '.join(
        'k=%d:%.3f' % (k, sum(comb(k, j) * (1 - eta) ** j * eta ** (k - j) for j in range(3))) for k in (5, 8, 10)))


# ---------------------------------------------------------------- 02 §3
section('02 §3.3 单个模块能否被“认证”为精确率 >= 0.8：n 例全对时的单侧 95% Clopper–Pearson 下界')
for n in (5, 8, 9, 10, 13, 14, 15, 20):
    print('  %2d/%2d 全对: 下界 = %.3f' % (n, n, 0.05 ** (1 / n)))

section('02 §3.3 并集层面的规划线：可见集最终 TP=77 时，不同 FP 数下 P(真实精确率 >= 0.8)（Jeffreys 先验）')


def beta_sf(x, a, b, steps=20000):
    """P(Beta(a,b) >= x)，数值积分（辛普森），不依赖 scipy"""
    from math import lgamma, exp, log
    lnB = lgamma(a) + lgamma(b) - lgamma(a + b)
    def pdf(t):
        if t <= 0 or t >= 1:
            return 0.0
        return exp((a - 1) * log(t) + (b - 1) * log(1 - t) - lnB)
    h = (1 - x) / steps
    total = pdf(x) + pdf(1.0)
    for i in range(1, steps):
        total += (4 if i % 2 else 2) * pdf(x + i * h)
    return total * h / 3


for fp in (19, 17, 15, 14, 13, 12, 10):
    p_hat = 77 / (77 + fp)
    new_fp = fp - 7
    print('  FP=%2d（新增 %2d，新增部分边际精确率 %.3f）: 点估计 %.3f, P(真实>=0.8)=%.3f'
          % (fp, new_fp, 39 / (39 + new_fp), p_hat, beta_sf(0.8, 77 + 0.5, fp + 0.5)))

section('02 §3.6 九次尝试只采用一个：若其中 n 个是真有效机制、每个整链通过率为 p，至多采用 1 个的概率')
for n in (3, 5, 9):
    for p in (0.19, 0.35, 0.49):
        print('  n=%d p=%.2f: P(至多 1 个) = %.3f' % (n, p, (1 - p) ** n + n * p * (1 - p) ** (n - 1)))

section('02 §3.6 每次调用的代价下降（假设 P0 的 815 次计入各版总数）')
for name, total, dl_vis, dl_chk in (('V8', 2240, 72 - 71, 34 - 32), ('V6', 2618, 72 - 61, 34 - 28)):
    extra = total - 815
    print('  %s: 额外调用 %d，可见集 ΔL=-%d（%.4f/调用），检查集 ΔL=-%d（%.4f/调用）' % (name, extra, dl_vis, dl_vis / extra, dl_chk, dl_chk / extra))

section('02 §3.4 踏脚石提纯门槛 η >= 1 - σ q0 (1-p) / (p (1-q0))，p=0.8')
for q0 in (0.40, 0.50, 0.625, 0.70):
    print('  q0=%.3f: ' % q0 + '  '.join('σ=%.1f:%.3f' % (sg, 1 - sg * q0 * 0.2 / (0.8 * (1 - q0))) for sg in (1.0, 0.9, 0.8, 0.7)))
for q0, sg, eta in ((0.4, 0.9, 0.85), (0.625, 0.9, 0.8)):
    print('  q0=%.3f σ=%.2f η=%.2f: 每个命中案例的期望代价下降 = %.3f ; 提纯后精确率 = %.3f'
          % (q0, sg, eta, sg * q0 - 2 * (1 - eta) * (1 - q0), sg * q0 / (sg * q0 + (1 - eta) * (1 - q0))))
print('  surfaceResidue 3 个误报、真实剔除率 0.85：至少剔除 2 个的概率 = %.3f' % (0.85 ** 3 + 3 * 0.85 ** 2 * 0.15))

section('02 §3.5 稀有机制：无守卫随机批的零命中概率，与载体守卫的调用数')
for pi in (0.01, 0.015, 0.03, 0.05):
    p48 = (1 - pi) ** 48
    alive, killed = 1.0, 0.0
    for batch in (48, 96, 192, 90):
        z = (1 - pi) ** batch
        killed += alive * z
        alive *= (1 - z)
    print('  发生率 %.1f%%: 首批 48 例零命中 %.3f ; 翻倍序列(48,96,192,90)中途遇零 %.3f' % (100 * pi, p48, killed))
N, pic, fg, r, rm = 450, 0.15, 0.05, 0.9, 0.9
for rg in (0.9, 0.7):
    print('  路由召回 %.1f: 专项调用 %.0f 次（全量为 %d），机制召回上限 %.3f，路由漏掉且不留回执的机制正例占 %.3f'
          % (rg, N * (pic * rg + (1 - pic) * fg), N, rg * r * rm, (1 - rg) * r * rm))
for m in (3, 5):
    for n in (15, 30):
        miss = comb(55 - m, n) / comb(55, n)
        print('  55 个残余漏判里有 %d 个被路由漏掉：富集抽检 %d 例至少发现 1 例的概率 %.3f' % (m, n, 1 - miss))
