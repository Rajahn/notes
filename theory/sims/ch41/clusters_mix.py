exec(open('clusters.py').read().split("for strat in")[0])
def run_mix(eps,budget,pool=2000,m0=4):
    x,y=sample(pool)
    idx=list(rng.choice(pool,m0,replace=False))
    while len(set(y[idx]))<2: idx.append(rng.integers(pool))
    while len(idx)<budget:
        mask=np.ones(pool,bool); mask[idx]=False; cand=np.where(mask)[0]
        if rng.random()<eps: j=rng.choice(cand)
        else:
            t=erm(x[idx],y[idx]); j=cand[np.argmin(np.abs(x[cand]-t))]
        idx.append(j)
    return true_err(erm(x[idx],y[idx]))
for B in [60,200]:
    errs=np.array([run_mix(0.2,B) for _ in range(300)])
    print('mix0.2',B,errs.mean().round(4),(errs>0.05).mean().round(3))
