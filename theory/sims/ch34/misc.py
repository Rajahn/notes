from fractions import Fraction as F
from itertools import product

print('=== 命题：同一干预分布、不同反事实（反应类型）')
for name, q in [('M1', dict(a=F(12, 100), c=F(44, 100), d=F(0), n=F(44, 100))),
                ('M2', dict(a=F(0), c=F(56, 100), d=F(12, 100), n=F(32, 100)))]:
    p1 = q['a'] + q['c']; p0 = q['a'] + q['d']
    PN = q['c'] / (q['a'] + q['c'])        # 给定 X=1,Y=1：类型 a 或 c
    PS = q['c'] / (q['c'] + q['n'])        # 给定 X=0,Y=0：类型 c 或 n
    print(name, 'P(B_1)=', float(p1), 'P(B_0)=', float(p0), 'PN=', float(PN), 'PS=', float(PS), 'PNS=', float(q['c']))

print('=== 反事实公平：纯文字渠道（老年用户） G=1 敏感度 0.6，图文 G=0 敏感度 0.9，特异度都是 0.95，腐烂先验 0.5')
pb = F(1, 2); sens = {0: F(9, 10), 1: F(6, 10)}; spec = F(95, 100)
post_b = pb * (1 - sens[1]) / (pb * (1 - sens[1]) + (1 - pb) * spec)
print('P(b=1 | G=1, tb=0) =', post_b, float(post_b))
# 单调耦合：同一个均匀噪声 V，tb = b and V<=sens_G  或 (not b) and V' > spec
mono = post_b * (sens[0] - sens[1]) / (1 - sens[1]) + (1 - post_b) * 0
indep = post_b * sens[0] + (1 - post_b) * (1 - spec)
print('单调耦合 CF P(tb_{G<-0}=1 | ev) =', mono, float(mono))
print('独立耦合 CF P(tb_{G<-0}=1 | ev) =', indep, float(indep))

print('=== ETT / 练习：U2=0.2 时的 PN')
p1 = 1 - F(1, 2) * F(8, 10); p0 = F(2, 10)
print('p1=', float(p1), 'PN=', float((p1 - p0) / p1), 'PS=', float((p1 - p0) / (1 - p0)))

print('=== 系统内部反事实：规则甲（无 p）与规则戊')
def jia(a, b, p):
    return 'O' if not a else ('S' if b else 'B')
def wu(a, b, p):
    return 'O' if not a else ('S' if (b or p) else 'B')
cases = [
    ('一：真实(1,0,1)，读对，规则甲', (1, 0, 1), (1, 0, 1), 'S'),
    ('二：真实(1,1,0)，b 读成 0，规则戊', (1, 1, 0), (1, 0, 0), 'S'),
    ('三：真实(1,1,1)，b 读成 0，规则甲', (1, 1, 1), (1, 0, 1), 'S'),
    ('四：真实(1,1,0)，a、b 都读成 0，规则戊', (1, 1, 0), (0, 0, 0), 'S'),
]
for name, true, read, y in cases:
    for rname, r in [('甲', jia), ('戊', wu)]:
        pass
    rule = jia if '规则甲' in name else wu
    actual = rule(*read)
    fix_read = rule(*true)
    fix_rule = wu(*read)
    both = wu(*true)
    print(name, '实际', actual, '| 只改读数', fix_read, '| 只改规则', fix_rule, '| 都改', both, '| 真', y)
    if '四' in name:
        r_a = list(read); r_a[0] = true[0]
        r_b = list(read); r_b[1] = true[1]
        print('   只改 a:', wu(*r_a), ' 只改 b:', wu(*r_b))

print('=== 对比解释：规则戊下各输入，到各 foil 的极小改动集')
facts = ['a', 'b', 'p']
for z in product([0, 1], repeat=3):
    y = wu(*z)
    out = []
    for foil in 'SBO':
        if foil == y:
            continue
        sets = []
        for k in range(1, 4):
            for E in product(range(3), repeat=k):
                if len(set(E)) < k or list(E) != sorted(E):
                    continue
                # 存在只在 E 上不同的 z'
                for vals in product([0, 1], repeat=k):
                    z2 = list(z)
                    ok = True
                    for i, v in zip(E, vals):
                        if z2[i] == v:
                            ok = False
                        z2[i] = v
                    if ok and wu(*z2) == foil:
                        sets.append(E); break
            if sets:
                break
        out.append(f"{foil}:{[''.join(facts[i] for i in E) for E in sets]}")
    print(z, y, out)
