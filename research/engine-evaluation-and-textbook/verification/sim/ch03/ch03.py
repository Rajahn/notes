"""第 3 章全部新增数字的核算脚本。运行：python3 -B ch03.py > ch03.out"""
from fractions import Fraction as Fr
from itertools import combinations

def h(t): print('\n======== ' + t + ' ========')

# ---------------------------------------------------------------- 阶段 1
h('阶段1 事件数字')
print('dossier 冷重放/热运行 倍数: %.1f – %.1f' % (210 / 0.71, 274 / 0.71))
print('惰性守卫 41 vs 1020: 节省 %.4f' % (1 - 41 / 1020))

# ---------------------------------------------------------------- 小世界 A
h('小世界A 三种程序的调用账')
g = [1, 0, 0, 1, 0, 0, 0, 1, 0, 0]
jia = [2] * 10
yi = [1 + gi for gi in g]
yi_new = [gi for gi in g]            # g 已有回执时只需新读 r2
print('甲 每案', jia, '合计', sum(jia))
print('乙 每案', yi, '合计', sum(yi), ' 静态下界', 10 * 1, '上界', 10 * 2)
print('乙(g 有回执) 新调用', sum(yi_new), ' 对比无守卫全读 r2 的 10 次, 节省 %.0f%%' % (100 * (1 - sum(yi_new) / 10)))
# 丙：第二问的颜色取值空间
for m in (2, 5, 12):
    print('丙: 第一问返回 %d 值枚举时, 每案第二问可能的不同请求 %d 个, 10 案合计可能键 %d 个, 实际只用 10 个' % (m, m, 10 * m))

# ---------------------------------------------------------------- 小世界 B
h('小世界B 回执库与三种修改')
pyes = [0.93, 0.41, 0.12, 0.88, 0.30, 0.05, 0.22, 0.81, 0.15, 0.08]
pno  = [0.04, 0.55, 0.85, 0.09, 0.66, 0.93, 0.75, 0.15, 0.80, 0.90]
def decode(py, pn, ty, tn):
    if py >= ty: return 'T'
    if pn >= tn: return 'F'
    return 'U'
k2 = {1: 'T', 4: 'T', 8: 'T'}        # k2 回执只在案例 1,4,8
def run(ty, tn, k1_receipts=True):
    rows = []
    for i in range(10):
        c = i + 1
        if not k1_receipts:
            # k1 新身份，无回执：条件待答；then=k2(若有)、else=false，两支不同值 → 待答
            then = k2.get(c)
            if then == 'F':
                rows.append((c, 'pending', 'F(两支同值)'))
            else:
                rows.append((c, 'pending', 'incomplete'))
            continue
        gv = decode(pyes[i], pno[i], ty, tn)
        if gv == 'T':
            out = k2[c] if c in k2 else 'incomplete(缺 k2)'
        elif gv == 'F':
            out = 'F'
        else:
            out = 'unresolved'
        rows.append((c, gv, out))
    return rows
for label, args in (('原程序 tau_yes=.80 tau_no=.50', (0.80, 0.50)),
                    ('(i) tau_yes .80→.75', (0.75, 0.50)),
                    ('(ii) tau_yes .80→.40', (0.40, 0.50)),
                    ('(iii) 改 k1 题面', (0.80, 0.50, False))):
    rows = run(*args)
    print(label, rows)
    print('   incomplete 案例:', [c for c, _, o in rows if str(o).startswith('incomplete')])
print('原程序守卫为真的案例:', [i + 1 for i in range(10) if decode(pyes[i], pno[i], .8, .5) == 'T'])
print('概率和检查:', [round(pyes[i] + pno[i], 2) for i in range(10)])
# 让守卫翻转所需的最大 tau_yes
print('案例2 翻成真所需 tau_yes <= ', pyes[1])

# ---------------------------------------------------------------- 小世界 C
h('小世界C 溯源多项式与留一')
world = [(1, 1, 1, 1), (1, 1, 1, 1), (1, 1, 0, 1), (1, 0, 1, 0)]
def outC(a, b, c, r1, r2): return bool((a and b and r1) or (a and c and r2))
def costC(pred, y): return (0 if pred else 1) if y else (2 if pred else 0)
for r1, r2, name in ((1, 1, '全开'), (0, 1, '遮R1'), (1, 0, '遮R2'), (0, 0, '都遮')):
    preds = [outC(a, b, c, r1, r2) for a, b, c, y in world]
    costs = [costC(p, y) for p, (a, b, c, y) in zip(preds, world)]
    print('%s: 输出 %s 逐案代价 %s L=%d' % (name, ['正' if p else '负' for p in preds], costs, sum(costs)))
base = [costC(outC(a, b, c, 1, 1), y) for a, b, c, y in world]
for r1, r2, name in ((0, 1, '遮R1'), (1, 0, '遮R2'), (0, 0, '都遮')):
    d = [costC(outC(a, b, c, r1, r2), y) - bb for (a, b, c, y), bb in zip(world, base)]
    print('  %s 逐案差 %s 合计 %+d' % (name, d, sum(d)))

# ---------------------------------------------------------------- 定理 A 反例：问到回答为止
h('定理A 反例：循环重问的调用数分布')
for q in (0.3, 0.5):
    print('q=%.1f: E[N]=%.4f  P(N>5)=%.5f  P(N>10)=%.7f' % (q, 1 / (1 - q), q ** 5, q ** 10))

# ---------------------------------------------------------------- 定理 D 一般式检查（小世界 C 与练习表）
def loo_table(H, labels, wfp=2, wfn=1):
    rules = sorted(H)
    n = len(labels)
    def L(active):
        tot = 0
        for x in range(n):
            pred = any(x in H[r] for r in active)
            y = labels[x]
            tot += (0 if pred else wfn) if y else (wfp if pred else 0)
        return tot
    full = L(rules)
    res = {'full': full}
    for k in range(1, len(rules) + 1):
        for U in combinations(rules, k):
            res[U] = L([r for r in rules if r not in U]) - full
    return res

h('练习 L2 第二部分：6 案三规则命中表')
# 案例 1..6 (0-based 0..5)
H = {'R1': {0, 1, 2}, 'R2': {0, 1, 3, 4}, 'R3': {1, 2, 4, 5}}
labels = [1, 1, 1, 0, 0, 1]
res = loo_table(H, labels)
print('L(全开)=', res['full'])
for U, d in res.items():
    if U != 'full': print('  遮', U, '差 %+d' % d)
single = sum(res[(r,)] for r in ('R1', 'R2', 'R3'))
print('单独遮蔽差值之和 %+d, 三条同时遮蔽 %+d' % (single, res[('R1', 'R2', 'R3')]))
for x in range(6):
    m = sum(x in H[r] for r in H)
    print('  案例%d 标签%d 被 %d 条规则覆盖, 翻负时代价变化 %+d' % (x + 1, labels[x], m, 1 if labels[x] else -2))
# TP/FP 计数
tp = sum(1 for x in range(6) if labels[x] and any(x in H[r] for r in H))
fp = sum(1 for x in range(6) if not labels[x] and any(x in H[r] for r in H))
print('全开 TP=%d FP=%d' % (tp, fp))
# 留一边际精确率
for r in ('R1', 'R2', 'R3'):
    only = [x for x in H[r] if all(x not in H[s] for s in H if s != r)]
    lt = sum(labels[x] for x in only); rf = len(only) - lt
    print('  %s 独占命中 %s lost_tp=%d removed_fp=%d mp=%s' % (r, [x + 1 for x in only], lt, rf,
          Fr(lt, lt + rf) if lt + rf else None))

# ---------------------------------------------------------------- 练习 L2 第一部分：调用数
h('练习 L2 第一部分：守卫三种写法')
n, q = 450, Fr(9, 100)
e_hit = n * q
print('守卫期望命中 %s = %.1f 例' % (e_hit, float(e_hit)))
full = n
lazy_free = e_hit
lazy_paid = n + e_hit
print('无守卫全读: %d' % full)
print('惰性守卫(守卫来自已有回执): %.1f, 节省 %.1f%%' % (float(lazy_free), 100 * float(1 - lazy_free / full)))
print('守卫也要新读: %.1f, 相对全读 %+.1f%%' % (float(lazy_paid), 100 * float(lazy_paid / full - 1)))
print('若命中恰为 41 例: 41 次 节省 %.2f%%, 守卫新读 491 次 %+.2f%%' % (100 * (1 - 41 / 450), 100 * (491 / 450 - 1)))
# 加权单价：守卫单价 c_g，专项单价 c_s；惰性 c_g n + c_s q n < c_s n ⇔ c_g/c_s < 1-q
print('守卫自读仍划算的单价比 c_g/c_s < 1 - q = %s = %.2f' % (1 - q, float(1 - q)))
for ratio in (Fr(1, 4), Fr(1, 2)):
    tot = ratio * n + e_hit
    print('  c_g/c_s=%s: 以专项单价计 %.1f 单位, 节省 %.1f%%' % (ratio, float(tot), 100 * float(1 - tot / n)))

# ---------------------------------------------------------------- 练习 L3
h('练习 L3：污渍分支反证三写法')
n, hits, tp0, fp0 = 450, 21, 15, 6
print('原分支 %d/%d = %.4f' % (tp0, hits, tp0 / hits))
print('(a) 加进面板: 面板全部重测 %d 次' % n)
print('(b) 独立读取 and: 冻结补测 21 + u 次 (u=原分支读数为 unknown 的案例数); 新案在线每案 2 次 → 450 案 %d 次' % (2 * n))
print('(c) $if 守卫: 冻结补测 %d 次; 新案在线 450 + 命中数, 若命中率同为 21/450: %d 次' % (hits, n + hits))
print('    (b) 对 (c) 的在线多出 %d 次, 即 %.1f%%' % (2 * n - (n + hits), 100 * (2 * n - (n + hits)) / (n + hits)))
print('反证去掉 f 个 FP、t 个 TP 时: ΔL = t - 2f ; 分支精确率 (15-t)/(21-t-f)')
for t in range(0, 3):
    for f in range(0, 7):
        P = Fr(tp0 - t, hits - t - f)
        print('  t=%d f=%d ΔL=%+d 分支精确率=%.4f %s' % (t, f, t - 2 * f, float(P), '≥0.8' if P >= Fr(4, 5) else ''))
# 被去掉的命中集合的边际精确率 t/(t+f) < 2/3 ⇔ ΔL<0
print('ΔL<0 ⇔ t/(t+f) < 2/3 (例 t=2,f=1: %s ; t=1,f=1: %s)' % (Fr(2, 3), Fr(1, 2)))

h('陷阱1 假想：自由脚本下重评 52 份程序')
calls = 52 * 450
print('52 份程序 × visible 450 例 × 每案 1 次 = %d 次, 是预算 B=4000 的 %.2f 倍' % (calls, calls / 4000))
