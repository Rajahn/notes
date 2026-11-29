import numpy as np
rng=np.random.default_rng(1)
groups=[(0.0,0.2,0.45,0),(0.3,0.4,0.03,1),(0.6,0.7,0.07,0),(0.8,1.0,0.45,1)]  # label 1=S
def sample(n):
    g=rng.choice(4,size=n,p=[x[2] for x in groups])
    x=np.array([rng.uniform(groups[i][0],groups[i][1]) for i in g]); y=np.array([groups[i][3] for i in g])
    return x,y
def true_err(t):
    e=0
    for lo,hi,m,lab in groups:
        # fraction of group predicted S: x>=t
        fracS=np.clip((hi-t)/(hi-lo),0,1)
        e+= m*(fracS if lab==0 else 1-fracS)
    return e
def erm(xq,yq):
    xs=np.sort(np.unique(xq))
    cands=np.concatenate([[xs[0]-1e-3],(xs[1:]+xs[:-1])/2,[xs[-1]+1e-3]])
    errs=np.array([np.sum((xq>=t)!=yq) for t in cands])
    best=cands[errs==errs.min()]
    return rng.choice(best)
def run(strategy,budget=60,pool=2000,m0=4):
    x,y=sample(pool)
    idx=list(rng.choice(pool,m0,replace=False))
    while len(set(y[idx]))<2:
        idx.append(rng.integers(pool))
    while len(idx)<budget:
        t=erm(x[idx],y[idx])
        mask=np.ones(pool,bool); mask[idx]=False
        if strategy=='unc':
            cand=np.where(mask)[0]; j=cand[np.argmin(np.abs(x[cand]-t))]
        else:
            j=rng.choice(np.where(mask)[0])
        idx.append(j)
    t=erm(x[idx],y[idx]); return true_err(t)
for strat in ['unc','rand']:
    for B in [20,60,200]:
        errs=np.array([run(strat,budget=B) for _ in range(400)])
        print(strat,B,'mean err',errs.mean().round(4),'P(err>0.05)',(errs>0.05).mean().round(3),'P(err<=0.035)',(errs<=0.035).mean().round(3))
print(true_err(0.25),true_err(0.75),true_err(0.5))
