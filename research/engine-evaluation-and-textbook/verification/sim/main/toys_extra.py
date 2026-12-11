"""toys.py 之外的补充手算数字，供各章引用。"""
import math, itertools
from fractions import Fraction as Fr
import numpy as np
from scipy import stats

print('== CH1 三种记账口径（8 案例）==')
T, F, U = 'T', 'F', 'U'
cases = [(1, T, F, 1), (2, T, F, 1), (3, T, U, 1), (4, U, F, 1), (5, T, U, 0), (6, T, T, 0), (7, U, T, 0), (8, F, U, 0)]
def k_not(a): return {T: F, F: T, U: U}[a]
def k_and(a, b): return F if F in (a, b) else (T if (a, b) == (T, T) else U)
def account(outs):
    tp = sum(o == T and y for (_, _, _, y), o in zip(cases, outs)); fp = sum(o == T and not y for (_, _, _, y), o in zip(cases, outs))
    fn = sum(o != T and y for (_, _, _, y), o in zip(cases, outs)); un_neg = sum(o == U and not y for (_, _, _, y), o in zip(cases, outs)); un = sum(o == U for o in outs)
    prec = Fr(tp, tp + fp) if tp + fp else None
    return dict(TP=tp, FP=fp, FN=fn, unresolved=un, precision=str(prec), recall=str(Fr(tp, 4)), L_engine=2 * (fp + un_neg) + fn, L_naive_resolved_only=2 * fp + sum(o == F and y for (_, _, _, y), o in zip(cases, outs)))
kle = [k_and(d, k_not(b)) for (_, d, b, _) in cases]
fill = [k_and(F if d == U else d, k_not(F if b == U else b)) for (_, d, b, _) in cases]
# 显式按代价选默认：B 未知→视为 true（不判责）；D 未知保持未决
expl = [k_and(d, k_not(T if b == U else b)) for (_, d, b, _) in cases]
expl2 = [k_and(T if d == U else d, k_not(T if b == U else b)) for (_, d, b, _) in cases]
for nm, o in (('Kleene 保留未决', kle), ('未知一律当否', fill), ('B 未知→true, D 未知保留', expl), ('B 未知→true, D 未知→true', expl2)):
    print(' ', nm, o, account(o))
print('  (D=T,B=U) 格: 案 3(正) 与案 5(负)。默认 B=false→判责: 代价 2 ; 默认 B=true→不判责: 代价 1 ; 保留未决: 代价 1+2=3')
print('  一般式: 格内正例率 q, 判责代价 2(1-q), 不判责代价 q, 未决代价 q+2(1-q); 判责更优 ⇔ q > 2/3')

print('== CH2 多任务压缩推理捷径 ==')
states = list(itertools.product([0, 1], repeat=2))
def count(rules):
    return sum(all(all(r(*assign[i]) == r(*states[i]) for r in rules) for i in range(4)) for assign in itertools.product(states, repeat=4))
OR = lambda a, b: a | b; AND = lambda a, b: a & b; XOR = lambda a, b: a ^ b
print('  OR:', count([OR]), ' AND:', count([AND]), ' XOR:', count([XOR]), ' OR+AND:', count([OR, AND]), ' OR+AND+XOR:', count([OR, AND, XOR]), ' OR+AND+第一位:', count([OR, AND, lambda a, b: a]))
print('  色差分支: ΔL=-10, removed_fp=18 ⇒ 若无未决变化 lost_tp = 2*18-10 =', 2 * 18 - 10, ' 边际精确率 =', Fr(26, 44), float(Fr(26, 44)))

print('== CH7 有限类 ==')
for H, lab in ((2 ** 16, '4 个布尔事实的全部规则表 2^16'), (2 ** 32, '5 个布尔事实 2^32'), (44, '44 个网格点')):
    print('  |H|=%s (%s): n=450, 单侧 δ=.05 → %.4f ; n=24 → %.4f' % (H, lab, math.sqrt((math.log(H) + math.log(20)) / 900), math.sqrt((math.log(H) + math.log(20)) / 48)))
sig = math.sqrt(38 / 96 * 58 / 96 / 96)
print('  P0 级召回在 96 正例上的标准差 = %.4f ; sqrt(2 ln m)·σ 上界: m=10 → %.1fpp, 50 → %.1fpp, 200 → %.1fpp' % (sig, 100 * sig * math.sqrt(2 * math.log(10)), 100 * sig * math.sqrt(2 * math.log(50)), 100 * sig * math.sqrt(2 * math.log(200))))

print('== CH8 ==')
print('  Ladder 量级 (ln(kn)/n)^(1/3): n=224,k=12 → %.3f ; n=44,k=12 → %.3f' % ((math.log(12 * 224) / 224) ** (1 / 3), (math.log(12 * 44) / 44) ** (1 / 3)))
gp = Fr(41, 49) - Fr(29, 1323); gr = Fr(41, 96) - Fr(-7, 96)
print('  V8: visible 精确率 41/49, 落差 29/1323 ⇒ check 精确率 =', gp, ' ; 召回 41/96, 落差 -7/96 ⇒ check 召回 =', gr)
pairs = [(tp, fp) for tp in range(0, 45) for fp in range(0, 181) if tp + fp and Fr(tp, tp + fp) == gp]
print('  与精确率值相容的 (TP,FP):', pairs, ' ; 再加召回 = TP/44 ⇒', [(tp, fp) for tp, fp in pairs if Fr(tp, 44) == gr])
print('  只知道 max(gap_p,gap_r)=29/1323 (精确率落差较大) 时: 召回落差 ≤ 29/1323 ⇒ TP ≥', math.ceil((Fr(41, 96) - Fr(29, 1323)) * 44), '→ 相容集合:', [(tp, fp) for tp, fp in pairs if Fr(41, 96) - Fr(tp, 44) <= Fr(29, 1323)])
for Q in (6, 12, 20):
    B = Q * math.log2(20)
    print('  Q=%d 问 × 4.32 比特 = %.1f 比特 → n=224: ±%.3f ; 44 正例: ±%.3f' % (Q, B, math.sqrt((B * math.log(2) + math.log(40)) / 448), math.sqrt((B * math.log(2) + math.log(40)) / 88)))

print('== CH9 对偶间隙（A,B,C 小例：min FN s.t. FP ≤ 2）==')
pts = {'A': (0, 3), 'B': (2, 2), 'C': (3, 0)}
lam = np.linspace(0, 5, 50001); D = np.min([fn + lam * (fp - 2) for fp, fn in pts.values()], axis=0)
print('  p*=2 (B) ; d*=max_λ D(λ) = %.4f at λ=%.3f ; 间隙 = %.4f' % (D.max(), lam[D.argmax()], 2 - D.max()))
for lab, tp, fp in (('visible P0', 38, 7), ('visible V8', 41, 8), ('visible V6', 49, 7), ('check P0', 18, 4), ('check V8', 22, 5), ('check V6', 26, 5)):
    npos = 96 if lab.startswith('visible') else 44
    for q in (Fr(3, 4), Fr(2, 3), Fr(7, 10)):
        s = Fr(1, 5) * tp - Fr(4, 5) * fp
        a = s * q / (Fr(4, 5) - q)
        print('  %s %d/%d 余量 s=%s: 只加边际精确率 %s 的分支最多 +%s TP → TP≤%s, 召回≤%.4f' % (lab, tp, fp, s, q, a, tp + a, min(1, float((tp + a) / npos))))
print('  先去 k 个父版 FP 后, visible P0 到 TP=77 所需新增边际精确率: ', {k: '%d/%d=%.4f' % (39, 39 + (77 // 4 - (7 - k)), 39 / (39 + (77 // 4 - (7 - k)))) for k in (0, 2, 4)})
print('  check P0 同理 (TP=36, FP≤9):', {k: '%d/%d=%.4f' % (18, 18 + (9 - (4 - k)), 18 / (18 + (9 - (4 - k)))) for k in (0, 2, 4)})

print('== CH11 SPRT 手算轨迹 (α=β=0.1, 界 ±%.3f) ==' % math.log(9))
for p0, p1 in ((0.5, 0.8), (2 / 3, 0.8)):
    s1, s0 = math.log(p1 / p0), math.log((1 - p1) / (1 - p0))
    print('  %.3f vs 0.8: TP %+.4f, FP %+.4f ; 全 TP 需 %d 个命中越上界 ; 全 FP 需 %d 个越下界' % (p0, s1, s0, math.ceil(math.log(9) / s1), math.ceil(math.log(9) / -s0)))
seq = 'TTFTTTTT'; llr = 0; out = []
for c in seq:
    llr += math.log(0.8 / 0.5) if c == 'T' else math.log(0.2 / 0.5); out.append(round(llr, 4))
print('  序列 %s (0.5 vs 0.8) 累计对数似然比:' % seq, out)
print('  零命中批次的似然比: P(48 例 0 命中 | 发生率 1.5%%) = %.3f vs P(· | 机制无效)=1 → LR = %.2f (≈ %.2f 比特)' % (0.985 ** 48, 1 / 0.985 ** 48, math.log2(1 / 0.985 ** 48)))
from scipy.special import comb
def hyper_detect(N, m, n): return 1 - comb(N - m, n) / comb(N, n)
print('  富集抽检(55 个残余 FN 中 m 个被路由漏掉, 抽 n): ', {(m, n): round(float(hyper_detect(55, m, n)), 3) for m in (3, 5) for n in (15, 30)})

print('== CH6 ==')
print('  理想程序(=多数决)对单人标签: 召回 = 49/62 = %.4f (标注员精确率) ; 精确率 = 49/M, M=检查集多数决正例数(仓库未给)' % (49 / 62))
rho = 0.683
for k in (2, 3, 5):
    d1 = math.sqrt(2) * stats.norm.ppf(0.606)
    for r in (0.683, 0.2, 0.0):
        print('   k=%d ρ=%.3f: k_eff=%.3f, 平均后 AUC=%.4f' % (k, r, k / (1 + (k - 1) * r), stats.norm.cdf(d1 / math.sqrt(2) * math.sqrt(k / (1 + (k - 1) * r)))))
print('  r=0.683, n=390 的标准误 ≈ (1-r^2)/sqrt(n-1) = %.4f ; Fisher z 95%% 区间 = [%.3f, %.3f]' % ((1 - rho ** 2) / math.sqrt(389), math.tanh(math.atanh(rho) - 1.96 / math.sqrt(387)), math.tanh(math.atanh(rho) + 1.96 / math.sqrt(387))))
print('== CH12 ==')
for q0, sg in ((0.55, 0.9), (0.625, 0.8), (0.7, 1.0)):
    print('  q0=%.3f σ=%.2f → η ≥ %.4f' % (q0, sg, 1 - sg * q0 / (4 * (1 - q0))))
print('  污渍分支 15TP/6FP: ΔL(加入)=2*6-15=%d ; 到 80%% 需 FP ≤ floor(15/4)=%d → 至少剔 %d 个 ; 若丢 1 TP: FP ≤ floor(14/4)=%d' % (2 * 6 - 15, 15 // 4, 6 - 15 // 4, 14 // 4))
