"""第 7 章全部新增数字（以及共用数字的复核）。运行：python3 -B ch07.py > ch07.out
只读导入仓库 cli/iteration 的纯函数（choose.select / parse_goal），不写仓库任何文件。"""
import math
import sys
from decimal import Decimal
from fractions import Fraction as Fr

import numpy as np
from scipy import integrate, stats

sys.dont_write_bytecode = True
sys.path.insert(0, str(__import__('pathlib').Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')) / 'cli' / 'iteration'))
import choose as C  # noqa: E402

LN20 = math.log(20)


def h(title):
    print('\n======== ' + title + ' ========')


def log2c(n, k):
    return math.log2(math.comb(n, k))


# ------------------------------------------------------------------ 小世界 A
h('A 瞎猜的学生')
p9 = Fr(math.comb(10, 9) + math.comb(10, 10), 1024)
print('单人 >=9/10: C(10,9)+C(10,10) = %d+%d = %d ; /1024 = %.5f' % (math.comb(10, 9), 1, 11, float(p9)))
for m in (1, 10, 100, 1000):
    print('  m=%4d 人里最好者 >=9: 1-(1-11/1024)^m = %.4f ; 最好者 =10/10: 1-(1023/1024)^m = %.4f'
          % (m, 1 - (1 - float(p9)) ** m, 1 - (1023 / 1024) ** m))
# 100 人最好成绩的期望
pmf = np.array([math.comb(10, k) / 1024 for k in range(11)])
cdf = np.cumsum(pmf)
for m in (1, 100):
    emax = sum(1 - cdf[k - 1] ** m for k in range(1, 11))
    print('  m=%d 人最好成绩的期望 = %.3f 题' % (m, emax))
# 反例：n=10, delta=0.05 的 Hoeffding/Occam 宽度
for lab, bits in (('当作事先固定(0 比特)', 0), ('事后 1 比特码', 1), ('事先均匀码 log2(100)', math.log2(100))):
    w = math.sqrt((bits * math.log(2) + LN20) / 20)
    print('  n=10 宽度 %-22s = %.4f' % (lab, w))
print('  0 比特宽度 0.387: 得 9/10 (经验错误 0.1) 的上界 = %.3f < 0.5' % (0.1 + math.sqrt(LN20 / 20)))
print('  均匀码宽度: 9/10 的上界 = %.3f >= 0.5' % (0.1 + math.sqrt((math.log(100) + LN20) / 20)))
print('  事后 1 比特码: 9/10 上界 = %.3f ; 10/10 上界 = %.3f' % (0.1 + math.sqrt((math.log(2) + LN20) / 20),
                                                       math.sqrt((math.log(2) + LN20) / 20)))

# ------------------------------------------------------------------ 小世界 B
h('B 选择乐观')
pm4 = [Fr(math.comb(4, k), 16) for k in range(5)]
cdf4 = [sum(pm4[:k + 1]) for k in range(5)]
terms = [1 - cdf4[k - 1] ** 2 for k in range(1, 5)]
emax2 = sum(terms)
print('手算：两候选、各 4 个正例、真召回 0.5')
print('  P(max>=k), k=1..4 =', [str(t) for t in terms], ' 和 =', emax2, '=', float(emax2))
print('  E[max 召回] = %s/4 = %.4f ; 虚高 = %+.1fpp' % (emax2, float(emax2) / 4, 100 * (float(emax2) / 4 - 0.5)))
r = 38 / 96
sig = math.sqrt(r * (1 - r) / 96)
print('P0 级召回 r=38/96=%.4f, sigma=sqrt(r(1-r)/96)=%.4f' % (r, sig))


def emaxn(m):
    f = lambda x: x * m * stats.norm.pdf(x) * stats.norm.cdf(x) ** (m - 1)
    return integrate.quad(f, -12, 12)[0]


rng = np.random.default_rng(2026)
REPS = 200000
for m in (10, 30, 50, 200):
    best = rng.binomial(96, r, size=(REPS, m)).max(axis=1) / 96
    sim = best.mean() - r
    print('  m=%3d: 模拟 E[max]-r = %+.2fpp (%.1f 个正例) ; sigma*E[max N]=%.2fpp ; sigma*sqrt(2ln m)=%.2fpp (%.1f 个正例) ; E[max N]=%.3f'
          % (m, 100 * sim, 96 * sim, 100 * sig * emaxn(m), 100 * sig * math.sqrt(2 * math.log(m)),
             96 * sig * math.sqrt(2 * math.log(m)), emaxn(m)))
print('相似候选 (父版 + D 个硬币翻转, 零效应):')
for d, m in ((8, 50), (8, 10), (4, 10)):
    f = rng.binomial(d, 0.5, size=(REPS, m))
    gain = (2 * f - d).max(axis=1)
    print('  D=%d, m=%d: E[最好者召回增益] = %.2fpp = %.2f 个正例' % (d, m, 100 * gain.mean() / 96, gain.mean()))
print('代价口径 L=2FP+FN, visible 96 正 / 354 负, P0 级 (FN 率 58/96, FP 率 7/354):')
for m in (10, 50):
    fn = rng.binomial(96, 58 / 96, size=(REPS // 4, m))
    fp = rng.binomial(354, 7 / 354, size=(REPS // 4, m))
    L = 2 * fp + fn
    print('  m=%d: E[L]=%.1f, E[min L]=%.1f, 乐观 %.1f' % (m, 2 * 7 + 58, L.min(axis=1).mean(), 72 - L.min(axis=1).mean()))

# ------------------------------------------------------------------ 小世界 C
h('C 两段码')


def two_part(bits, n, k):
    return bits + log2c(n, k) + math.log2(n + 1)


for n, errs in ((8, (3, 2, 0)), (80, (30, 20, 0))):
    print('n=%d: log2(n+1)=%.3f' % (n, math.log2(n + 1)))
    for name, bits, k in zip(('h0', 'hA', 'hB'), (2, 12, 30), errs):
        print('  %s: %2d 比特 + log2 C(%d,%d)=log2 %d=%.3f + %.3f = %.2f'
              % (name, bits, n, k, math.comb(n, k), log2c(n, k), math.log2(n + 1), two_part(bits, n, k)))
print('练习 L2(a):')
for n, errs in ((20, (5, 1)), (200, (50, 10))):
    for name, bits, k in zip(('hX', 'hY'), (18, 40), errs):
        print('  n=%d %s: %d + log2 C(%d,%d)=%.3f + log2(%d)=%.3f -> %.2f'
              % (n, name, bits, n, k, log2c(n, k), n + 1, math.log2(n + 1), two_part(bits, n, k)))

# ------------------------------------------------------------------ 小世界 D：直接调用仓库的 choose.select
h('D 风险窗口（调用 choose.select）')
goal = C.parse_goal('precision>=0.8,recall>=0.8')
# 40 个正例；计数只为让四者都不达标（GOAL_NOT_MET），L=2FP+FN 与正文的数值一致
spec = [('Pa', 20, 5, 20, 4900), ('Pb', 17, 4, 23, 4700), ('Pc', 13, 3, 27, 4500), ('Pd', 23, 6, 17, 5200)]


def points(rows):
    pts = []
    for order, (name, tp, fp, fn, k) in enumerate(rows):
        pts.append({'id': name, 'order': order, 'eligible': True, 'tp': tp, 'fp': fp, 'fn': fn,
                    '_cost': Decimal(2 * fp + fn), 'complexity_bytes': k})
    return pts


for name, tp, fp, fn, k in spec:
    print('  %s: L=2*%d+%d=%d, K=%d' % (name, fp, fn, 2 * fp + fn, k))
for eps in (0, 1, 2, 3, 4):
    s = C.select(points(spec), goal, Decimal(eps))
    print('  eps=%d: status=%s Lmin=%s 窗口=%s -> %s' % (eps, s['status'], s['lowest_cost'],
                                                     [p['id'] for p in s['window']], s['chosen']['id']))
# L + lambda K 的分界点
lk = {n: (2 * fp + fn, k) for n, tp, fp, fn, k in spec}
for a, b in (('Pd', 'Pa'), ('Pa', 'Pb'), ('Pb', 'Pc')):
    (la, ka), (lb, kb) = lk[a], lk[b]
    print('  L+lambda*K: %s 与 %s 相等于 lambda = %s = %.5f' % (a, b, Fr(lb - la, ka - kb), (lb - la) / (ka - kb)))

# ------------------------------------------------------------------ 定理 1、2 与 K
h('定理 1 有限类一致界 (单侧, delta=0.05)')
for lab, H, n in (('单个固定程序', 1, 450), ('2^16', 2 ** 16, 450), ('2^32', 2 ** 32, 450), ('44 网格', 44, 24),
                  ('44 网格', 44, 450)):
    print('  |H|=%s (%s), n=%d: sqrt((ln|H|+ln20)/(2n)) = %.4f' % (H, lab, n, math.sqrt((math.log(H) + LN20) / (2 * n))))
h('定理 2 Occam 与 K')
for kb in (4928, 4840, 88):
    bits = 8 * kb
    print('  K=%d B = %d 比特: sqrt((%d ln2 + ln20)/900) = %.3f' % (kb, bits, bits, math.sqrt((bits * math.log(2) + LN20) / 900)))
print('  宽度<=0.10 的最大码长: (0.01*900 - ln20)/ln2 = %.2f 比特' % ((0.01 * 900 - LN20) / math.log(2)))
print('  n 需多大才让 88 B 宽度<=0.10: n >= (704 ln2+ln20)/(2*0.01) = %d' % math.ceil((704 * math.log(2) + LN20) / 0.02))
# 窗口保证的数值演示：B(h)=L/n + 2*sqrt((8K ln2+ln20)/(2n)) （每例代价取值 [0,2]）
for name in ('Pd', 'Pb'):
    L, K = lk[name]
    B = L / 450 + 2 * math.sqrt((8 * K * math.log(2) + LN20) / 900)
    print('  示意 B(%s) = %d/450 + 2*sqrt((8*%d ln2+ln20)/900) = %.3f' % (name, L, K, B))

# ------------------------------------------------------------------ L + lambda K
h('两段码汇率与 L+lambda*K')
k = 65
per_err = math.log2((450 - k) / (k + 1))
print('  n=450, 错判 65 -> 66: 多一个错判的码长 = log2((450-65)/66) = %.3f 比特; 1 字节=8 比特 ≈ %.2f 个错判; 88 B ≈ %.0f 个错判'
      % (per_err, 8 / per_err, 88 * 8 / per_err))
design = {'P': (45, 1200), 'A': (37, 1350), 'B': (34, 1500), 'C': (38, 1450), 'D': (45, 1300), 'E': (60, 1250),
          'F': (35, 1600), 'G': (33, 1700)}
for lam in (0.01, 0.05, 0.06):
    vals = {n: L + lam * K for n, (L, K) in design.items()}
    best = min(vals, key=vals.get)
    print('  lambda=%.2f: 最小 %s = %.2f ; A=%.2f P=%.2f' % (lam, best, vals[best], vals['A'], vals['P']))
# 非凸包点
xyz = {'X': (33, 4500), 'Y': (32, 4900), 'Z': (29, 5200)}
lam_grid = np.linspace(0, 0.05, 50001)
chosen = {min(xyz, key=lambda n: xyz[n][0] + lam * xyz[n][1]) for lam in lam_grid}
line_y = 33 + (29 - 33) * (4900 - 4500) / (5200 - 4500)
print('  非凸包例: X(33,4500) Y(32,4900) Z(29,5200); 线段 XZ 在 K=4900 处 L=%.2f < 32; lambda 扫描选中 %s' % (line_y, sorted(chosen)))
rows = [('X', 10, 4, 25, 4500), ('Y', 11, 4, 24, 4900), ('Z', 14, 4, 21, 5200)]
for eps in (3,):
    s = C.select(points(rows), goal, Decimal(eps))
    print('  eps=%d: 窗口=%s -> %s' % (eps, [p['id'] for p in s['window']], s['chosen']['id']))

# ------------------------------------------------------------------ 风险窗口不是置信带
h('风险窗口 vs 噪声')
R0, f0 = 38 / 96, 7 / 354
var_fn, var_fp = 96 * R0 * (1 - R0), 4 * 354 * f0 * (1 - f0)
print('  sd(L) P0 visible = sqrt(%.2f + %.2f) = %.2f (FN %.2f, 2FP %.2f)' % (var_fn, var_fp, math.sqrt(var_fn + var_fp),
                                                                       math.sqrt(var_fn), math.sqrt(var_fp)))


def mech(q, dr):
    rho = dr / 0.6
    phi = 0.0 if q >= 1 else 140 * dr * (1 - q) / (523 * q)
    return rho, phi


def d_dist(rho, phi):
    a = np.arange(59); pa = stats.binom.pmf(a, 58, rho)
    b = np.arange(348); pb = stats.binom.pmf(b, 347, phi) if phi > 0 else (b == 0).astype(float)
    D = (a[:, None] - 2 * b[None, :]).ravel(); W = (pa[:, None] * pb[None, :]).ravel()
    return D, W


for q, dr in ((0.8, 0.05), (0.8, 0.09), (0.8, 0.15), (0.9, 0.05), (1.0, 0.02)):
    rho, phi = mech(q, dr)
    D, W = d_dist(rho, phi)
    mu = (D * W).sum(); sd = math.sqrt(((D - mu) ** 2 * W).sum())
    ps = {e: W[D <= e].sum() for e in (0, 1, 2, 7)}
    print('  q=%.1f dr=%.2f: E[a_v]=%.2f E[b_v]=%.2f Delta=%.2f sd(D)=%.2f eps/sd(eps=1)=%.2f | P(留父版) eps0=%.3f eps1=%.3f eps2=%.3f eps7=%.3f'
          % (q, dr, 58 * rho, 347 * phi, mu, sd, 1 / sd, ps[0], ps[1], ps[2], ps[7]))

# ------------------------------------------------------------------ §8.4
h('ITERATION_DESIGN §8.4 精确二项 (严格 <)')
for n in (30, 60, 100, 200):
    row = []
    for g in (0.10, 0.05):
        kmax = math.ceil(round((0.7 - g) * n, 9)) - 1
        row.append((kmax, stats.binom.cdf(kmax, n, 0.7)))
    print('  n=%d: g=.10 X<=%d -> %.4f ; g=.05 X<=%d -> %.4f' % (n, row[0][0], row[0][1], row[1][0], row[1][1]))
n = 100
print('  n=100,g=.05 逐项: P(X=64)=%.4f P(X=63)=%.4f P(X=62)=%.4f P(X=61)=%.4f P(X=60)=%.4f ; P(X<=59)=%.4f ; 和 P(X<=64)=%.4f'
      % tuple([stats.binom.pmf(k, n, 0.7) for k in (64, 63, 62, 61, 60)] + [stats.binom.cdf(59, n, 0.7), stats.binom.cdf(64, n, 0.7)]))
mu, sd = 70, math.sqrt(100 * 0.7 * 0.3)
print('  正态近似(连续性校正) P(X<=64.5) = Phi((64.5-70)/%.3f) = %.4f' % (sd, stats.norm.cdf((64.5 - mu) / sd)))
print('  若误用 <= 口径: P(X<=65) = %.4f' % stats.binom.cdf(65, n, 0.7))

# ------------------------------------------------------------------ 练习 L3：同分压缩与 eps
h('练习 L3：同分压缩候选与 eps（调用 choose.select，数字为设想）')
for rows in ([('冠军', 41, 8, 55, 4928), ('压缩', 41, 8, 55, 4840), ('新机制+3TP+1FP', 44, 9, 52, 5010)],
             [('冠军', 41, 8, 55, 4928), ('压缩', 41, 8, 55, 4840), ('新机制+2TP', 43, 8, 53, 5010)]):
  for eps in (0, 1, 2):
    s = C.select(points(rows), goal, Decimal(eps))
    print('  eps=%d: Lmin=%s 窗口=%s -> %s' % (eps, s['lowest_cost'], [(p['id'], int(p['_cost'])) for p in s['window']],
                                            s['chosen']['id']))
rows2 = [('冠军', 41, 8, 55, 4928), ('有损压缩(-1TP)', 40, 8, 56, 4790)]
for eps in (0, 1):
    s = C.select(points(rows2), goal, Decimal(eps))
    print('  有损压缩 eps=%d: 窗口=%s -> %s' % (eps, [(p['id'], int(p['_cost'])) for p in s['window']], s['chosen']['id']))
par = {'fixed_groups': 0, 'fp': 8}
print('  claims_no_gain(有损压缩: fixed_groups=0, fp=8 vs 父 8) =', C.claims_no_gain({'fixed_groups': 0, 'fp': 8}, par))
print('  claims_no_gain(把 1 个 FP 变成无输出: fixed_groups=0, fp=7) =', C.claims_no_gain({'fixed_groups': 0, 'fp': 7}, par))
print('  V8 visible L = 2*8+55 = %d ; 每多 1 个 FN 代价 +1，每多 1 个 FP 代价 +2' % (2 * 8 + 55))

# ------------------------------------------------------------------ 补充
h('补充')
sh = math.sqrt(1 / (4 * 96))
print('  Hoeffding 代理 sigma_H = sqrt(1/(4*96)) = %.4f ; sigma_H*sqrt(2 ln m): m=10 %.2fpp, 50 %.2fpp, 200 %.2fpp'
      % (sh, 100 * sh * math.sqrt(2 * math.log(10)), 100 * sh * math.sqrt(2 * math.log(50)), 100 * sh * math.sqrt(2 * math.log(200))))
print('  查表程序: visible 召回 1.0, 新案例退回 P0 水平 0.3958 -> 虚高 %.1fpp' % (100 * (1 - 38 / 96)))
print('  外部实证比值 0.202/0.079 = %.2f' % (0.202 / 0.079))
for lab, (fp, fn), (cfp, cfn) in (('P0', (7, 58), (4, 26)), ('V8', (8, 55), (5, 22)), ('V6', (7, 47), (5, 18))):
    print('  %s: visible L=2*%d+%d=%d ; check L=2*%d+%d=%d' % (lab, fp, fn, 2 * fp + fn, cfp, cfn, 2 * cfp + cfn))
# 命题 3 的反例：窗口按 2:1 代价，证书按 0-1 错误数
for lab, fp, fn in (('h_Lmin', 14, 1), ('h*', 0, 30)):
    print('  %s: FP=%d FN=%d L=2FP+FN=%d 错判数=%d 错误率=%.4f' % (lab, fp, fn, 2 * fp + fn, fp + fn, (fp + fn) / 450))
print('  错误率之差 = %.4f  vs  eps/n = 1/450 = %.4f' % (15 / 450, 1 / 450))
for kb in (4928, 88):
    print('  K=%d B: 每个 visible 案例摊到 8K ln2/450 = %.2f 奈特' % (kb, 8 * kb * math.log(2) / 450))
print('  m=100 学生: 最好者期望 8.75 题 vs 新卷期望 5 题 -> 乐观 %.1fpp' % (100 * (8.75 - 5) / 10))


# =================================================================== 审稿后新增
# 以下各节在审稿时追加：把正文里原先靠模拟给出的数换成精确值，并补上新增论证用到的数。

h('R1 小世界 B 的精确值（二项分布逐点求和，不用模拟）')


def emax_binom(n, p, m):
    """m 个独立 Bin(n,p) 的最大值的期望：sum_{k>=1} [1 - F(k-1)^m]。"""
    cdf = stats.binom.cdf(np.arange(n + 1), n, p)
    return float(np.sum(1 - cdf[:-1] ** m))


sH = math.sqrt(1 / (4 * 96))
for m in (10, 30, 50, 200):
    ex = emax_binom(96, r, m) / 96 - r
    hb = sH * math.sqrt(2 * math.log(m))
    nb = sig * math.sqrt(2 * math.log(m))
    print('  m=%3d: 精确 E[max]-r = %+.2fpp (%.2f 个正例) ; Hoeffding 界 %.2fpp 高出 %.1f%% ; 正态近似界 %.2fpp 高出 %.1f%%'
          % (m, 100 * ex, 96 * ex, 100 * hb, 100 * (hb / ex - 1), 100 * nb, 100 * (nb / ex - 1)))


def emax_flips(d, m):
    """父版 + D 处硬币翻转：增益 = 2*Bin(D,1/2) - D，m 个里取最大。"""
    cdf = stats.binom.cdf(np.arange(d + 1), d, 0.5)
    emax_heads = float(np.sum(1 - cdf[:-1] ** m))
    return 2 * emax_heads - d


for d, m in ((8, 50), (8, 10), (4, 10)):
    g = emax_flips(d, m)
    print('  相似候选 D=%d, m=%d: 精确 E[最好者增益] = %.2f 个正例 = %.2fpp' % (d, m, g, 100 * g / 96))

h('R2 代价口径的精确值：L = 2*Bin(354,7/354) + Bin(96,58/96)，m 个里取最小')
pf = stats.binom.pmf(np.arange(355), 354, 7 / 354)
pn = stats.binom.pmf(np.arange(97), 96, 58 / 96)
pL = np.zeros(2 * 354 + 96 + 1)
for b in range(355):
    pL[2 * b:2 * b + 97] += pf[b] * pn
assert abs(pL.sum() - 1) < 1e-12
vals = np.arange(len(pL))
print('  E[L] = %.2f ; sd(L) = %.2f' % ((vals * pL).sum(), math.sqrt(((vals - (vals * pL).sum()) ** 2 * pL).sum())))
surv = 1 - np.cumsum(pL)            # P(L > k)
for m in (10, 50):
    emin = float(np.sum(surv ** m))  # E[min] = sum_{k>=0} P(min > k)
    print('  m=%d: 精确 E[min L] = %.2f ; 乐观 = %.2f' % (m, emin, 72 - emin))

h('R3 Hoeffding 引理的数值核对：ln E[exp(lam*(X-p))] <= lam^2/8，X~Bernoulli(p)')
worst = -1e9
for p in np.linspace(0.01, 0.99, 99):
    for lam in np.linspace(-30, 30, 1201):
        psi = math.log(p * math.exp(lam * (1 - p)) + (1 - p) * math.exp(-lam * p))
        worst = max(worst, psi - lam * lam / 8)
print('  网格上 psi(lam) - lam^2/8 的最大值 = %.3e (应不大于 0)' % worst)
print('  Chernoff 取 lam=4nt: -lam*t + lam^2/(8n) = -2nt^2 ; 例 n=450,t=0.0577: exp(-2nt^2) = %.4f'
      % math.exp(-2 * 450 * 0.0577 ** 2))

h('R4 克拉夫特不等式的两个小例子')
for code in (('0', '10', '110', '111'), ('0', '01', '1')):
    pref = any(a != b and b.startswith(a) for a in code for b in code)
    print('  码 %s: 是否有码字是别的码字的开头 = %s ; sum 2^-len = %s'
          % (list(code), pref, sum(Fr(1, 2 ** len(c)) for c in code)))

h('R5 zlib 流自带结尾：码字后接任意字节，解码器在原处停下（用仓库锁定的参数）')
import pathlib  # noqa: E402
import zlib  # noqa: E402
import fit_structure as FS  # noqa: E402

lock = FS.lock_background()
zd = FS._dictionary(lock)
print('  锁定参数: level=%s wbits=%s mem_level=%s 字典 %d 字节 (%s)'
      % (lock['level'], lock['wbits'], lock['mem_level'], len(zd), lock['background']))


def zcode(raw):
    c = zlib.compressobj(lock['level'], zlib.DEFLATED, lock['wbits'], lock['mem_level'], lock['strategy'], zdict=zd)
    return c.compress(raw) + c.flush()


kdir = pathlib.Path(__file__).resolve().parents[1] / 'a1' / 'kdesc'
texts = [p.read_bytes() for p in sorted(kdir.glob('*.txt'))]
rg = np.random.default_rng(7)
texts += [bytes(rg.integers(32, 127, size=int(n)).tolist()) for n in rg.integers(1, 400, size=200)]
codes = [zcode(t) for t in texts]
stops_ok = 0
for raw, code in zip(texts, codes):
    junk = bytes(rg.integers(0, 256, size=int(rg.integers(1, 40))).tolist())
    d = zlib.decompressobj(wbits=lock['wbits'], zdict=zd)
    out = d.decompress(code + junk)
    stops_ok += int(out == raw and d.eof and d.unused_data == junk)
distinct = len(set(texts))
prefix_pairs = sum(1 for a in set(codes) for b in set(codes) if a != b and b.startswith(a))
print('  %d 份输入（其中 %d 份互不相同）: 接上随机尾巴后仍在原处停下并还原原文的有 %d 份 ; 不同码字数 %d ; 互为前缀的码字对 %d'
      % (len(texts), distinct, stops_ok, len(set(codes)), prefix_pairs))

h('R6 命题 7.5 的反例：证书改用错误率，K 只差 1 字节')
root = lambda K: math.sqrt((8 * K * math.log(2) + LN20) / 900)
dk = root(4900) - root(4899)
print('  根号项 K=4900 与 4899 之差 = %.5f' % dk)
print('  B\'(h*) - B\'(h_Lmin) = (30-15)/450 - %.5f = %.4f ; 是 eps/n = %.4f 的 %.1f 倍'
      % (dk, 15 / 450 - dk, 1 / 450, (15 / 450 - dk) / (1 / 450)))

h('R7 风险窗口表新增一行 (q=0.8, 召回 +2pp)，并复核区间 1.4-6.9')
for q, dr in ((0.8, 0.02),):
    rho, phi = mech(q, dr)
    D, W = d_dist(rho, phi)
    mu = (D * W).sum(); sd = math.sqrt(((D - mu) ** 2 * W).sum())
    ps = {e: W[D <= e].sum() for e in (0, 1, 2, 7)}
    print('  q=%.1f dr=%.2f: E[a]=%.2f E[b]=%.2f E[Delta]=%.2f sd=%.2f | P(留父版) eps0=%.3f eps1=%.3f eps2=%.3f eps7=%.3f'
          % (q, dr, 58 * rho, 347 * phi, mu, sd, ps[0], ps[1], ps[2], ps[7]))
sds = []
for q in (0.6, 0.7, 0.8, 0.9, 1.0):
    for dr in (0.02, 0.05, 0.09, 0.15):
        rho, phi = mech(q, dr)
        D, W = d_dist(rho, phi)
        mu = (D * W).sum(); sds.append(math.sqrt(((D - mu) ** 2 * W).sum()))
print('  q 在 0.6-1.0、召回增量 2-15pp 的网格上: sd(配对差) 在 %.2f - %.2f 之间 ; eps=1 相当于 %.2f - %.2f 个标准差'
      % (min(sds), max(sds), 1 / max(sds), 1 / min(sds)))

h('R8 盲测额度与 V6 的符号检验')
print('  P(Bin(11,0.8)>=8) = %.4f ; P(Bin(10,0.8)>=8) = %.4f ; 差 %.1f 个百分点'
      % (stats.binom.sf(7, 11, 0.8), stats.binom.sf(7, 10, 0.8), 100 * (stats.binom.sf(7, 11, 0.8) - stats.binom.sf(7, 10, 0.8))))
print('  V6 检查集相对 P0: TP %d -> %d (+%d), FP %d -> %d (+%d)' % (44 - 26, 44 - 18, 8, 4, 5, 1))
print('  若恰好 8 处改对、1 处改错: 单侧符号检验 p = P(Bin(9,1/2)>=8) = %s = %.4f' % (Fr(10, 512), 10 / 512))
print('  V6 召回增量: 检查集 8/44 = %+.1fpp ; 两侧合并 (11+8)/140 = %+.1fpp' % (100 * 8 / 44, 100 * 19 / 140))

h('R9 外部实证（Lumer 等 2026 表 6 的三个种子）')
for s, (v, t) in enumerate(((0.202, 0.079), (0.290, 0.130), (0.147, 0.112))):
    print('  种子 %d: 验证增益 %+.3f, 留出增益 %+.3f, 比值 %.2f, 差 %.3f' % (s, v, t, v / t, v - t))

h('R10 K 的抖动外推（测试描述上的实测见 sim/a1/kmeasure.out）')
print('  or 的 24 种排列 715-719: 相对幅度 %.2f%% ; 按比例放到 4928 字节约 %.0f 字节' % (100 * 4 / 715, 4928 * 4 / 715))
print('  删字节试验最多 +10（基准 644）: 相对幅度 %.2f%% ; 按比例放到 4928 字节约 %.0f 字节' % (100 * 10 / 644, 4928 * 10 / 644))

h('R11 练习 2(c) 的正态近似核对')
print('  Phi((64.5-70)/4.583) = %.4f (精确 %.4f) ; Phi((59.5-70)/4.583) = %.4f (精确 %.4f)'
      % (stats.norm.cdf((64.5 - 70) / math.sqrt(21)), stats.binom.cdf(64, 100, 0.7),
         stats.norm.cdf((59.5 - 70) / math.sqrt(21)), stats.binom.cdf(59, 100, 0.7)))
