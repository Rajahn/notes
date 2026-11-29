import numpy as np, itertools, math, sys
K=6
P=np.load('P.npy'); size=np.load('size.npy')
cells=np.array(list(itertools.product([0,1],repeat=K)))
W=2**np.arange(K-1,-1,-1)
def make_pool(rng,N=3000):
    b=rng.random(N)<0.4
    p=np.where(b,rng.random(N)<0.10,rng.random(N)<0.04)
    q=np.where(p,rng.random(N)<0.7,rng.random(N)<0.1)
    r=rng.random(N)<0.6
    s=rng.random(N)<0.3
    u=rng.random(N)<0.5
    F=np.stack([b,p,q,r,s,u],1).astype(int)
    c=(F*W).sum(1)
    hidden=np.where(b,r,p).astype(bool)   # S=1
    flip=rng.random(N)<0.05
    t=hidden^flip
    return F,c,t,hidden
def run(policy,rng,F,c,t,target,maxq=600,tau=1,init=10):
    N=len(c)
    # cell counts of pool
    poolcnt=np.bincount(c,minlength=64)
    nS=np.zeros(64); nB=np.zeros(64)
    asked=np.zeros(N,bool)
    order=rng.permutation(N)
    def fid_of(i):
        pred=P[i][c]; return (pred==t).mean()
    hist=[]
    nq=0
    # initial random
    for k in range(maxq):
        if policy=='random' or k<init:
            cand=np.where(~asked)[0]; j=cand[rng.integers(len(cand))]
        else:
            err=P@nB+(~P)@nS   # P bool: pred S -> errors on B labels
            # careful: P@nB means sum over cells pred S of nB
            mn=err.min(); R=err<=mn+tau
            votes=P[R].mean(0)   # fraction predicting S per cell
            dis=np.minimum(votes,1-votes)
            score=dis[c]; score[asked]=-1
            best=score.max()
            if best<=0:
                cand=np.where(~asked)[0]; j=cand[rng.integers(len(cand))]
            else:
                cand=np.where(score==best)[0]; j=cand[rng.integers(len(cand))]
        asked[j]=True; nq+=1
        if t[j]: nS[c[j]]+=1
        else: nB[c[j]]+=1
        err=P@nB+(~P)@nS
        mn=err.min(); i=np.where(err==mn)[0][0]  # smallest size first (sorted)
        f=fid_of(i); hist.append(f)
    return np.array(hist)
if __name__=='__main__':
    reps=int(sys.argv[1]) if len(sys.argv)>1 else 100
    rng=np.random.default_rng(1)
    F,c,t,hidden=make_pool(rng)
    # best achievable fidelity in class
    fids=(P[:,c]==t[None,:]).mean(1)
    print('pool S frac',t.mean(),'hidden fid',(hidden==t).mean(),'best in class',fids.max())
    print('cell p=1&b=0 frac', ((F[:,0]==0)&(F[:,1]==1)).mean())
    # fidelity of rule ignoring p : b&r
    for target in [0.93,0.94]:
        pass
    res={}
    for pol in ['random','dis']:
        H=[]
        for r in range(reps):
            H.append(run(pol,np.random.default_rng(100+r),F,c,t,None))
        H=np.array(H); res[pol]=H
        np.save(f'H_{pol}.npy',H)
    for target in [0.92,0.93,0.94,0.945]:
        for pol in res:
            H=res[pol]
            # labels needed: first index after which fid stays >= target? use first hitting & staying
            need=[]
            for h in H:
                ok=h>=target
                # first k such that all later ok
                bad=np.where(~ok)[0]
                need.append(bad[-1]+2 if len(bad) else 1)
            need=np.array(need)
            print(target,pol,'median',np.median(need),'mean',need.mean(),'p90',np.percentile(need,90),'frac>=600', (need>600).mean())
