"""第 48 章模拟：贪心深度 2 树 vs 最优深度 2 树，在已知真相的世界族上。
事实：b, u（相关），r1..r4（无关）；共 6 个二值事实，读数各以 eps 独立翻转。
结论 S/B，代价 c(S,B)=3, c(B,S)=1。
P_lam(S | b,u) = (1-lam)*ADD + lam*XOR。
"""
import numpy as np, itertools, sys, json

M = 6
PREV = np.array([0.5, 0.5, 0.3, 0.4, 0.5, 0.6])
ADD = {(1,1):0.9,(1,0):0.7,(0,1):0.3,(0,0):0.1}
XOR = {(1,1):0.1,(1,0):0.9,(0,1):0.9,(0,0):0.1}
CSB, CBS = 3.0, 1.0
ALLX = np.array(list(itertools.product([0,1], repeat=M)))  # 64 x 6, bit j = column j
IDX_W = 2**np.arange(M-1, -1, -1)

def eta(lam, t):
    k = (int(t[0]), int(t[1]))
    return (1-lam)*ADD[k] + lam*XOR[k]

def joint(lam, eps):
    """返回长度 64 的 wS, wB：读数向量 x 与结论的联合概率。"""
    pt = np.prod(np.where(ALLX==1, PREV, 1-PREV), axis=1)
    et = np.array([eta(lam, t) for t in ALLX])
    # P(x|t)
    diff = (ALLX[:,None,:] != ALLX[None,:,:]).sum(2)  # t x x
    pxt = (eps**diff) * ((1-eps)**(M-diff))
    wS = (pt*et) @ pxt
    wB = (pt*(1-et)) @ pxt
    return wS, wB

def bayes_risk(wS, wB):
    return np.minimum(CSB*wS, CBS*wB).sum()

def sample_counts(rng, n, lam, eps):
    t = (rng.random((n, M)) < PREV).astype(int)
    et = np.array([(1-lam)*ADD[(a,b)] + lam*XOR[(a,b)] for a,b in zip(t[:,0], t[:,1])])
    y = (rng.random(n) < et).astype(int)  # 1 = S
    x = t ^ (rng.random((n, M)) < eps).astype(int)
    idx = x @ IDX_W
    cS = np.bincount(idx[y==1], minlength=64).astype(float)
    cB = np.bincount(idx[y==0], minlength=64).astype(float)
    return cS, cB

# ---- tree representation: (root j, left spec, right spec); spec = ('leaf', label) or ('split', k, labL, labR)
def leaf_label(nS, nB):
    # 1 = S; choose min cost; tie -> S? use cost: predict S costs nB*CBS, predict B costs nS*CSB
    return 1 if nB*CBS <= nS*CSB else 0

def leaf_cost(nS, nB):
    return min(nB*CBS, nS*CSB)

def masks():
    return [ALLX[:,j]==1 for j in range(M)]
MK = masks()

def best_side(cS, cB, sel, alpha, forbid, allowed=range(M)):
    """在 sel 子集上：叶子或一次拆分，最小化 代价+alpha*叶数。返回 (obj, spec)。"""
    nS, nB = cS[sel].sum(), cB[sel].sum()
    best = (leaf_cost(nS,nB)+alpha, ('leaf', leaf_label(nS,nB)))
    for k in allowed:
        if k == forbid: continue
        s1 = sel & MK[k]; s0 = sel & ~MK[k]
        a1, b1 = cS[s1].sum(), cB[s1].sum(); a0, b0 = cS[s0].sum(), cB[s0].sum()
        obj = leaf_cost(a1,b1)+leaf_cost(a0,b0)+2*alpha
        if obj < best[0] - 1e-12:
            best = (obj, ('split', k, leaf_label(a1,b1), leaf_label(a0,b0)))
    return best

def optimal_tree(cS, cB, alpha=0.0, allowed=range(M)):
    full = np.ones(64, bool)
    nS, nB = cS.sum(), cB.sum()
    best = (leaf_cost(nS,nB)+alpha, ('const', leaf_label(nS,nB)))
    for j in allowed:
        o1, sp1 = best_side(cS, cB, MK[j], alpha, j, allowed)
        o0, sp0 = best_side(cS, cB, ~MK[j], alpha, j, allowed)
        if o1+o0 < best[0]-1e-12:
            best = (o1+o0, ('root', j, sp1, sp0))
    return best[1]

def H(p):
    p = np.clip(p, 1e-15, 1-1e-15)
    return -(p*np.log2(p)+(1-p)*np.log2(1-p))

def gain(cS, cB, sel, k):
    nS, nB = cS[sel].sum(), cB[sel].sum(); n = nS+nB
    if n == 0: return -1
    s1 = sel & MK[k]; s0 = sel & ~MK[k]
    a1,b1 = cS[s1].sum(), cB[s1].sum(); a0,b0 = cS[s0].sum(), cB[s0].sum()
    n1, n0 = a1+b1, a0+b0
    if n1 == 0 or n0 == 0: return -1
    return H(nS/n) - (n1/n)*H(a1/n1) - (n0/n)*H(a0/n0)

def greedy_tree(cS, cB, alpha=0.0, allowed=range(M)):
    full = np.ones(64, bool)
    gains = [gain(cS,cB,full,j) if j in allowed else -1 for j in range(M)]
    j = int(np.argmax(gains))
    nS, nB = cS.sum(), cB.sum()
    if gains[j] <= 1e-12:
        return ('const', leaf_label(nS,nB))
    specs = []
    for sel in (MK[j], ~MK[j]):
        g2 = [gain(cS,cB,sel,k) if (k!=j and k in allowed) else -1 for k in range(M)]
        k = int(np.argmax(g2))
        a, b = cS[sel].sum(), cB[sel].sum()
        if g2[k] <= 1e-12:
            specs.append(('leaf', leaf_label(a,b)))
        else:
            s1 = sel & MK[k]; s0 = sel & ~MK[k]
            sp = ('split', k, leaf_label(cS[s1].sum(),cB[s1].sum()), leaf_label(cS[s0].sum(),cB[s0].sum()))
            # 代价复杂度剪枝（固定 alpha）：子树代价+2alpha >= 叶代价+alpha 就剪
            sub = leaf_cost(cS[s1].sum(),cB[s1].sum())+leaf_cost(cS[s0].sum(),cB[s0].sum())
            if alpha > 0 and sub + 2*alpha >= leaf_cost(a,b) + alpha:
                sp = ('leaf', leaf_label(a,b))
            specs.append(sp)
    tree = ('root', j, specs[0], specs[1])
    if alpha > 0:
        # 根也可剪：若两边都是叶子
        if specs[0][0]=='leaf' and specs[1][0]=='leaf':
            sub = leaf_cost(cS[MK[j]].sum(),cB[MK[j]].sum())+leaf_cost(cS[~MK[j]].sum(),cB[~MK[j]].sum())
            if sub + 2*alpha >= leaf_cost(nS,nB)+alpha:
                tree = ('const', leaf_label(nS,nB))
    return tree

def predict(tree):
    """返回长度 64 的预测（1=S）。"""
    if tree[0]=='const':
        return np.full(64, tree[1])
    _, j, sp1, sp0 = tree
    out = np.zeros(64, int)
    for sel, sp in ((MK[j], sp1), (~MK[j], sp0)):
        if sp[0]=='leaf':
            out[sel] = sp[1]
        else:
            _, k, l1, l0 = sp
            out[sel & MK[k]] = l1; out[sel & ~MK[k]] = l0
    return out

def risk(pred, wS, wB):
    return (CSB*wS*(pred==0) + CBS*wB*(pred==1)).sum()

def nleaves(tree):
    if tree[0]=='const': return 1
    return sum(1 if sp[0]=='leaf' else 2 for sp in tree[2:])

LEARNERS = {
    'G':  lambda cS,cB,n: greedy_tree(cS,cB,0.0),
    'O':  lambda cS,cB,n: optimal_tree(cS,cB,0.0),
    'Gp': lambda cS,cB,n: greedy_tree(cS,cB,0.01*n),
    'Op': lambda cS,cB,n: optimal_tree(cS,cB,0.01*n),
}

def run_point(lam, eps, n, R, seed, learners=('G','O','Gp','Op')):
    wS, wB = joint(lam, eps)
    rng = np.random.default_rng(seed)
    res = {k: np.zeros(R) for k in learners}
    leaves = {k: np.zeros(R) for k in learners}
    for r in range(R):
        cS, cB = sample_counts(rng, n, lam, eps)
        for k in learners:
            t = LEARNERS[k](cS, cB, n)
            res[k][r] = risk(predict(t), wS, wB)
            leaves[k][r] = nleaves(t)
    return res, leaves, bayes_risk(wS, wB)

if __name__ == '__main__':
    R = int(sys.argv[1]) if len(sys.argv)>1 else 400
    out = {}
    for lam in [0, 0.25, 0.5, 0.75, 1.0]:
        for eps in [0.0, 0.05, 0.15]:
            for n in [50, 200, 800]:
                seed = int(1000*lam)*100000 + int(100*eps)*1000 + n
                res, lv, br = run_point(lam, eps, n, R, seed)
                d = res['G'] - res['O']
                dp = res['Gp'] - res['Op']
                out[f'{lam},{eps},{n}'] = dict(bayes=br, **{k: float(v.mean()) for k,v in res.items()},
                    sdG=float(res['G'].std(ddof=1)), sdO=float(res['O'].std(ddof=1)),
                    rho=float(np.corrcoef(res['G'],res['O'])[0,1]) if res['G'].std()>0 and res['O'].std()>0 else float('nan'),
                    d=float(d.mean()), sd_d=float(d.std(ddof=1)), dp=float(dp.mean()), sd_dp=float(dp.std(ddof=1)),
                    leavesG=float(lv['G'].mean()), leavesO=float(lv['O'].mean()),
                    winO=float((d>1e-12).mean()), winG=float((d<-1e-12).mean()))
                o = out[f'{lam},{eps},{n}']
                print(f"lam={lam:4} eps={eps:4} n={n:4} bayes={br:.4f} G={o['G']:.4f} O={o['O']:.4f} Gp={o['Gp']:.4f} Op={o['Op']:.4f} d={o['d']:+.4f}({o['sd_d']:.4f}) dp={o['dp']:+.4f} rho={o['rho']:.3f} winO={o['winO']:.2f} winG={o['winG']:.2f}", flush=True)
    json.dump(out, open(f'grid_R{R}.json','w'), indent=1)
