from fractions import Fraction
# 案例 1–8：(a, b, p, 结论)
X = [(1,1,0,'S'),(1,1,0,'S'),(1,1,0,'B'),(1,0,0,'B'),
     (1,0,0,'B'),(1,0,1,'S'),(0,1,0,'O'),(0,0,0,'O')]
c = {('S','B'):3}                      # 其余错误为 1，对角为 0
cost = lambda y, l: 0 if y == l else c.get((y, l), 1)
lam, INF = Fraction(2, 5), Fraction(10**9)

def leaf(s):                           # 整组判同一个结论的最小代价
    return min(sum(cost(X[i][3], l) for i in s) for l in 'SBO')
def L(s):                              # 碰撞下界（代价之和）
    g = {}
    for i in s: g.setdefault(X[i][:3], []).append(i)
    return sum(leaf(G) for G in g.values())
def LB(s, d):                          # 有效下界
    if d == 0: return leaf(s) + lam
    e = cache.get((s, d))
    return max(L(s) + lam, e[1] if e else 0)

cache = {}                             # (s, d) -> ('opt', V) 或 ('lb', 下界)
def solve(s, d, u):                    # 若 V_d(s) < u 返回 V_d(s)，否则返回 None
    e = cache.get((s, d))
    if e and e[0] == 'opt': return e[1] if e[1] < u else None
    if e and e[1] >= u: return None
    best = leaf(s) + lam
    if d > 0 and leaf(s) > L(s) + lam:          # 推论 11.4 不成立才拆
        for j in range(3):
            s1 = frozenset(i for i in s if X[i][j]); s0 = s - s1
            if not s0 or not s1: continue
            cur = min(best, u)
            if LB(s0, d-1) + LB(s1, d-1) >= cur: continue
            v0 = solve(s0, d-1, cur - LB(s1, d-1))
            if v0 is None: continue
            v1 = solve(s1, d-1, cur - v0)
            if v1 is not None: best = min(best, v0 + v1)
    cache[(s, d)] = ('opt', best) if best < u else ('lb', u)
    return best if best < u else None

print(solve(frozenset(range(8)), 2, INF), len(cache))
