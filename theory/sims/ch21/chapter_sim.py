import itertools, numpy as np
K = 8                                    # 事实 b,p,q,r 加 4 个无关事实
cells = np.array(list(itertools.product([0, 1], repeat=K)))
def split(j, L, R): return np.where(cells[:, j] == 1, R, L)
leaf = [np.zeros(len(cells), bool), np.ones(len(cells), bool)]
T1 = leaf + [split(j, l, r) for j in range(K) for l in leaf for r in leaf]
T2 = leaf + [split(j, l, r) for j in range(K) for l in T1 for r in T1]
P = np.unique(np.array(T2), axis=0)      # 深度≤2 的树，按函数去重；True 表示 S
rng = np.random.default_rng(7)
N = 4000
b = rng.random(N) < 0.4
p = np.where(b, rng.random(N) < 0.05, rng.random(N) < 0.015)
q = np.where(p, rng.random(N) < 0.6, rng.random(N) < 0.1)
r = rng.random(N) < 0.6
F = np.column_stack([b, p, q, r, rng.random((N, K - 4)) < 0.4]).astype(int)
c = F @ (2 ** np.arange(K - 1, -1, -1))  # 每个案例所在的事实格子
teacher = np.where(b, r, p) ^ (rng.random(N) < 0.05)   # 隐藏规则 + 5% 例外

def run(policy, seed, budget=300, tau=1, init=10):
    g = np.random.default_rng(seed)
    nS, nB = np.zeros(len(cells)), np.zeros(len(cells))
    asked, fid = np.zeros(N, bool), []
    for t in range(budget):
        score = g.random(N) * 1e-9          # 极小的随机数用来打破平局
        if policy == 'dis' and t >= init:
            err = P @ nB + (~P) @ nS
            R = P[err <= err.min() + tau]   # 容差为 tau 个错误的 Rashomon 集
            v = R.mean(0)
            score += np.minimum(v, 1 - v)[c]
        score[asked] = -1
        j = score.argmax(); asked[j] = True
        if teacher[j]: nS[c[j]] += 1
        else: nB[c[j]] += 1
        err = P @ nB + (~P) @ nS
        fid.append((P[err.argmin()][c] == teacher).mean())
    return np.array(fid)

def labels_needed(f, target):
    bad = np.flatnonzero(f < target)
    return bad[-1] + 2 if len(bad) else 1

for pol in ['random', 'dis']:
    need = [labels_needed(run(pol, s), 0.948) for s in range(200)]
    print(pol, np.median(need), np.percentile(need, 90), np.mean(np.array(need) > 300))
