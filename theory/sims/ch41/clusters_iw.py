exec(open('clusters.py').read().split("for strat in")[0])
def werm(xq,yq,wq):
    xs=np.sort(np.unique(xq))
    cands=np.concatenate([[xs[0]-1e-3],(xs[1:]+xs[:-1])/2,[xs[-1]+1e-3]])
    errs=np.array([np.sum(wq*((xq>=t)!=yq)) for t in cands])
    best=cands[np.isclose(errs,errs.min())]
    return rng.choice(best)
def run_iw(budget,pmin=0.1,w=0.05,weighted=True,pool=4000):
    x,y=sample(pool); order=rng.permutation(pool)
    xq=[];yq=[];wq=[]; t=0.5
    for i in order:
        p=1.0 if abs(x[i]-t)<w else pmin
        if rng.random()<p:
            xq.append(x[i]);yq.append(y[i]);wq.append(1/p if weighted else 1.0)
            if len(set(yq))==2:
                t=werm(np.array(xq),np.array(yq),np.array(wq))
            if len(xq)>=budget: break
    return true_err(werm(np.array(xq),np.array(yq),np.array(wq)))
for B in [60,200]:
    for wt in [True,False]:
        errs=np.array([run_iw(B,weighted=wt) for _ in range(300)])
        print('iw' if wt else 'noW',B,errs.mean().round(4),(errs>0.05).mean().round(3))
