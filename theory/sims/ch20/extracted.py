import itertools, numpy as np
from collections import Counter
cells = list(itertools.product([0, 1], repeat=6))        # (a, b, q, p, u, r)
def prob(x, synth=False):                                 # synth=True：各事实独立的合成分布
    a, b, q, p, u, r = x
    pq = 0.4 if synth else (0.85 if b else 0.1)
    return ((0.8 if a else 0.2) * (0.4 if b else 0.6) * (pq if q else 1 - pq)
            * (0.15 if p else 0.85) * 0.25)
def teacher(x):
    a, b, q, p, u, r = x
    return 'O' if not a else ('S' if 2*b + 2*p + q + u - r >= 2 else 'B')
def p_true(x, k):                                         # 参考结论的条件概率
    a, b, q, p, u, r = x
    if not a: return float(k == 'O')
    s = 0.85 if b else (0.8 if p else 0.1)
    return {'S': s, 'B': 1 - s, 'O': 0.0}[k]
Q  = {x: prob(x) for x in cells}; Q2 = {x: prob(x, True) for x in cells}
T  = {x: teacher(x) for x in cells}
def fid(g, D, cond=lambda x: True):
    m = sum(D[x] for x in cells if cond(x))
    return sum(D[x] for x in cells if cond(x) and g(x) == T[x]) / m
rng = np.random.default_rng(20)
draw = lambda n: [cells[i] for i in rng.choice(64, size=n, p=[Q[x] for x in cells])]
train, test = draw(1000), draw(2000)                      # 转移集与留出集
def gini(L):
    return 1 - sum((v / len(L))**2 for v in Counter(L).values())
def label(pts):
    c = Counter(T[x] for x in pts); return max(sorted(c), key=c.get)
leaves = [((), train)]                                    # (路径, 到达的转移点)
def predict(x):
    for path, pts in leaves:
        if all(x[j] == v for j, v in path): return label(pts)
while True:
    g = predict
    print(len(leaves), *(f'{v:.4f}' for v in (
        fid(g, Q), np.mean([g(x) == T[x] for x in test]), fid(g, Q2),
        fid(g, Q, lambda x: x[5] == 1), sum(Q[x] * p_true(x, g(x)) for x in cells))))
    best = None                                           # 最好优先：全树里基尼下降最大的一刀
    for i, (path, pts) in enumerate(leaves):
        L = [T[x] for x in pts]
        for j in set(range(6)) - {j for j, _ in path}:
            L0 = [T[x] for x in pts if x[j] == 0]; L1 = [T[x] for x in pts if x[j] == 1]
            if not L0 or not L1: continue
            gain = len(L)*gini(L) - len(L0)*gini(L0) - len(L1)*gini(L1)
            if gain > 1e-9 and (best is None or gain > best[0] + 1e-12): best = (gain, i, j)
    if best is None: break
    _, i, j = best; path, pts = leaves.pop(i)
    leaves[i:i] = [(path + ((j, 0),), [x for x in pts if x[j] == 0]),
                   (path + ((j, 1),), [x for x in pts if x[j] == 1])]
