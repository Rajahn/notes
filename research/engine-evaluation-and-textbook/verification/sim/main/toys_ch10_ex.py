# 第 10 章练习用到的数字
import itertools
from fractions import Fraction as Fr

def un(M, names):
    t = set().union(*[M[n][0] for n in names]) if names else set()
    f = set().union(*[M[n][1] for n in names]) if names else set()
    return t, f

def report(title, M, base_tp, base_fp, npos, fp_budgets=()):
    print('==', title)
    names = list(M)
    for n in names:
        t, f = M[n]
        print('  %s 单独: %d TP / %d FP = %.4f' % (n, len(t), len(f), len(t) / (len(t) + len(f))))
    print('  单独相加: TP %d FP %d' % (sum(len(M[n][0]) for n in names), sum(len(M[n][1]) for n in names)))
    # sequential increments
    cur_t, cur_f = set(), set()
    for n in names:
        t, f = M[n]
        dt, df = len(t - cur_t), len(f - cur_f)
        cur_t |= t; cur_f |= f
        print('  依次加入 %s: 增量 +%d TP / +%d FP (增量精确率 %s) → 新增累计 %d/%d ; 连父版 %d/%d = %.4f' % (
            n, dt, df, ('%.4f' % (dt / (dt + df))) if dt + df else 'n/a', len(cur_t), len(cur_f),
            base_tp + len(cur_t), base_fp + len(cur_f), (base_tp + len(cur_t)) / (base_tp + len(cur_t) + base_fp + len(cur_f))))
    T, F = un(M, names)
    v = lambda S: len(un(M, S)[0]) - 2 * len(un(M, S)[1])
    print('  v(全) = %d (TP %d, FP %d)' % (v(names), len(T), len(F)))
    mult = {}
    for n in names:
        for c in M[n][0] | M[n][1]:
            mult[c] = mult.get(c, 0) + 1
    tot_loo = 0; tot_sh = Fr(0)
    for n in names:
        rest = [m for m in names if m != n]
        loo = v(names) - v(rest)
        t, f = M[n]
        ut = [c for c in t if mult[c] == 1]; uf = [c for c in f if mult[c] == 1]
        mp = (len(ut) / (len(ut) + len(uf))) if (ut or uf) else None
        sh = sum(Fr(1, mult[c]) for c in t) - 2 * sum(Fr(1, mult[c]) for c in f)
        tot_loo += loo; tot_sh += sh
        print('  %s: 留一 lost_tp=%d removed_fp=%d → 贡献(=遮后 ΔL) %+d, 留一边际精确率 %s ; Shapley %s' % (
            n, len(ut), len(uf), loo, ('%.3f' % mp) if mp is not None else 'n/a', sh))
    print('  留一合计 %d ; Shapley 合计 %s ; v(全) %d' % (tot_loo, tot_sh, v(names)))
    for B in fp_budgets:
        best = None
        for r in range(0, len(names) + 1):
            for S in itertools.combinations(names, r):
                t, f = un(M, S)
                if len(f) <= B:
                    key = (len(t), -len(f), -len(S))
                    if best is None or key > best[0]:
                        best = (key, S)
        ties = [S for r in range(0, len(names) + 1) for S in itertools.combinations(names, r)
                if len(un(M, S)[1]) <= B and len(un(M, S)[0]) == best[0][0]]
        # individual-precision greedy with individual FP accounting
        order = sorted(names, key=lambda n: -len(M[n][0]) / (len(M[n][0]) + len(M[n][1])))
        chosen, spent = [], 0
        for n in order:
            if spent + len(M[n][1]) <= B:
                chosen.append(n); spent += len(M[n][1])
        gt, gf = un(M, chosen)
        print('  新增 FP 预算 %d: 精确最优 TP=%d (解: %s) ; 单独口径贪心 %s → %d TP / %d FP' % (B, best[0][0], ties, chosen, len(gt), len(gf)))

T = lambda a, b: {'t%d' % i for i in range(a, b + 1)}
L2 = {'N1': (T(1, 6), {'f1'}), 'N2': (T(4, 9), {'f2'}), 'N3': (T(10, 13), {'f1'}), 'N4': (T(14, 16), {'f3'})}
report('L2 四个模块 (父版 visible P0 38/7, 96 正)', L2, 38, 7, 96, fp_budgets=(1, 2, 3))

L3 = {'G1': (T(1, 9), {'fa'}), 'G2': (T(4, 9) | T(10, 11), {'fb'}), 'G3': (T(12, 16), {'fa'}), 'G4': (T(17, 20), {'fd'})}
report('L3 四个 CLEAN 模块 (父版 visible V8 41/8, 96 正)', L3, 41, 8, 96, fp_budgets=(2, 3))
def stat(tp, fp, npos=96):
    fn = npos - tp
    return 'TP/FP/FN %d/%d/%d 精确率 %.4f 召回 %.4f L=%d 余量 s=%.1f allowed=%d' % (tp, fp, fn, tp / (tp + fp), tp / npos, 2 * fp + fn, 0.2 * tp - 0.8 * fp, tp // 4 - fp)
print('  V8 :', stat(41, 8))
print('  V8+G1..G4 :', stat(41 + 20, 8 + 3))
print('  V8+G1+G3+G4 :', stat(41 + 18, 8 + 2))
print('  表上天真相加 V8+26/4 :', stat(41 + 26, 8 + 4))
print('  再加 G5(2/0) :', stat(41 + 18 + 2, 8 + 2))
print('  再加提纯后的 G6 (6/1) :', stat(41 + 18 + 2 + 6, 8 + 2 + 1))
print('  G6 原样 (6/3) 并入 V8+G1+G3+G4+G5 :', stat(41 + 18 + 2 + 6, 8 + 2 + 3))
