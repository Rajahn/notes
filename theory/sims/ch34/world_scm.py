"""第 34 章的世界模型 W：精确枚举外生变量，计算干预与反事实。"""
from fractions import Fraction as F
from itertools import product

# 外生变量及其为 1 的概率
PR = {
    'UP': F(1, 10),   # 包装破损
    'U1': F(1, 2),    # 破损后会腐烂
    'U2': F(12, 100), # 其他原因腐烂
    'U3': F(9, 10),   # 腐烂后会申请售后
    'U4': F(6, 10),   # 渗汁后会申请售后
    'U5': F(5, 100),  # 无论如何都会申请
    'U6': F(1, 2),    # 没看到问题时也在 48 小时内申请
}
NAMES = list(PR)


def prior(u):
    p = F(1)
    for k, v in u.items():
        p *= PR[k] if v else 1 - PR[k]
    return p


def solve(u, do=None):
    do = do or {}
    v = {}
    v['P'] = do.get('P', u['UP'])
    v['B'] = do.get('B', int((v['P'] and u['U1']) or u['U2']))
    v['C'] = do.get('C', int((v['B'] and u['U3']) or (v['P'] and u['U4']) or u['U5']))
    v['A'] = do.get('A', int(v['B'] or v['P'] or u['U6']))
    return v


def rule_wu(a, b, p):  # 规则戊
    if not a:
        return 'O'
    return 'S' if (b or p) else 'B'


ALL_U = [dict(zip(NAMES, bits)) for bits in product([0, 1], repeat=len(NAMES))]


def prob(event, do=None, given=None):
    num = den = F(0)
    for u in ALL_U:
        w = prior(u)
        fact = solve(u)
        if given and not given(fact, u):
            continue
        den += w
        if event(solve(u, do), fact, u):
            num += w
    return num / den


def show(name, x):
    print(f"{name}: {x} = {float(x):.4f}")


if __name__ == '__main__':
    show('Pr(B=1)', prob(lambda v, f, u: v['B'] == 1))
    show('Pr(B=1|P=1)', prob(lambda v, f, u: v['B'] == 1, given=lambda f, u: f['P'] == 1))
    show('Pr(B=1|P=0)', prob(lambda v, f, u: v['B'] == 1, given=lambda f, u: f['P'] == 0))
    show('Pr(B=1|do(P=0))', prob(lambda v, f, u: v['B'] == 1, do={'P': 0}))
    # 三步计算：P=1,B=1 时，如果包装完好会不会腐烂
    g = lambda f, u: f['P'] == 1 and f['B'] == 1
    show('Pr(B_{P=0}=1 | P=1,B=1)', prob(lambda v, f, u: v['B'] == 1, do={'P': 0}, given=g))
    # 后验 (U1,U2)
    for a1, a2 in product([0, 1], repeat=2):
        show(f'  post U1={a1},U2={a2}', prob(lambda v, f, u: u['U1'] == a1 and u['U2'] == a2, given=g))
    # 孪生网络例子：P=1,B=1,C=1，如果包装完好，还会申请吗
    g2 = lambda f, u: f['P'] == 1 and f['B'] == 1 and f['C'] == 1
    show('Pr(C=1)', prob(lambda v, f, u: v['C'] == 1))
    show('Pr(P=1,B=1,C=1)', prob(lambda v, f, u: f['P'] == 1 and f['B'] == 1 and f['C'] == 1))
    show('Pr(C_{P=0}=1 | P=1,B=1,C=1)', prob(lambda v, f, u: v['C'] == 1, do={'P': 0}, given=g2))
    show('Pr(B_{P=0}=1 | P=1,B=1,C=1)', prob(lambda v, f, u: v['B'] == 1, do={'P': 0}, given=g2))
    show('Pr(C=1|do(P=0))', prob(lambda v, f, u: v['C'] == 1, do={'P': 0}))
    show('Pr(C=1|do(P=1))', prob(lambda v, f, u: v['C'] == 1, do={'P': 1}))
    for k in ['U2', 'U3', 'U5']:
        show(f'  post {k}', prob(lambda v, f, u: u[k] == 1, given=g2))
    show('  post U2&U3', prob(lambda v, f, u: u['U2'] and u['U3'], given=g2))
    # 模型反事实与世界反事实：案例 (a,b,p)=(1,1,0) 申请了
    g3 = lambda f, u: f['P'] == 0 and f['B'] == 1 and f['C'] == 1 and f['A'] == 1
    print('--- 案例 (a=1,b=1,p=0), 规则戊判', rule_wu(1, 1, 0), '; 模型反事实 b<-0:', rule_wu(1, 0, 0))
    def outcome(v):
        if not v['C']:
            return 'none'
        return rule_wu(v['A'], v['B'], v['P'])
    for o in ['none', 'S', 'B', 'O']:
        show(f'  world CF B<-0 outcome={o}', prob(lambda v, f, u: outcome(v) == o, do={'B': 0}, given=g3))
    show('  Pr(C=1|do(B=0))', prob(lambda v, f, u: v['C'] == 1, do={'B': 0}))
    show('  Pr(C=1|B=0)', prob(lambda v, f, u: v['C'] == 1, given=lambda f, u: f['B'] == 0))
    show('  post U5 given case', prob(lambda v, f, u: u['U5'] == 1, given=g3))
    # 案例 6 型 (a=1,b=0,p=1)
    g4 = lambda f, u: f['P'] == 1 and f['B'] == 0 and f['C'] == 1 and f['A'] == 1
    print('--- 案例 (a=1,b=0,p=1), 规则戊判', rule_wu(1, 0, 1), '; 模型反事实 p<-0:', rule_wu(1, 0, 0))
    for o in ['none', 'S', 'B', 'O']:
        show(f'  world CF P<-0 outcome={o}', prob(lambda v, f, u: outcome(v) == o, do={'P': 0}, given=g4))
    # 申请案例中 (a,b,p) 的分布
    print('--- 申请售后的案例中事实分布')
    pc = prob(lambda v, f, u: f['C'] == 1)
    for a, b, p in product([0, 1], repeat=3):
        show(f'  (a,b,p)=({a},{b},{p})', prob(lambda v, f, u: (f['A'], f['B'], f['P']) == (a, b, p),
                                               given=lambda f, u: f['C'] == 1))
    # PN of rot for complaint in case (P=0,B=1,C=1)
    gg = lambda f, u: f['P'] == 0 and f['B'] == 1 and f['C'] == 1
    show('PN rot->complaint, P=0 case', prob(lambda v, f, u: v['C'] == 0, do={'B': 0}, given=gg))
