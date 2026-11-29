import numpy as np, sys
from sim3 import *
def run2(policy,rng,c,t,cost,maxq,tau=1,init=10):
    N=len(c); nS=np.zeros(len(cells)); nB=np.zeros(len(cells))
    asked=np.zeros(N,bool); hist=[]; spent=[]; dm=[]; trainagree=[]; tot=0.0
    for k in range(maxq):
        if policy=='random' or k<init:
            cand=np.flatnonzero(~asked); j=cand[rng.integers(len(cand))]
        else:
            err=Pf@nB+Pn@nS; R=err<=err.min()+tau
            votes=P[R].mean(0); dis=np.minimum(votes,1-votes)
            score=dis[c].copy()
            if policy=='dispercost': score=score/cost
            score[asked]=-1; best=score.max()
            cand=np.flatnonzero(score==best) if best>0 else np.flatnonzero(~asked)
            j=cand[rng.integers(len(cand))]
        asked[j]=True; tot+=cost[j]
        if t[j]: nS[c[j]]+=1
        else: nB[c[j]]+=1
        err=Pf@nB+Pn@nS; i=np.flatnonzero(err==err.min())[0]
        g=P[i][c]
        hist.append((g==t).mean()); spent.append(tot)
        trainagree.append((g[asked]==t[asked]).mean())
        R=err<=err.min()+tau; votes=P[R].mean(0)
        dm.append(((votes>0)&(votes<1))[c].mean())
    return np.array(hist),np.array(spent),np.array(dm),np.array(trainagree)
if __name__=='__main__':
    reps=int(sys.argv[1]); maxq=int(sys.argv[2]); tau=int(sys.argv[3])
    rng=np.random.default_rng(7)
    F,c,t,hidden=make_pool(rng)
    # cost: material length in thousand chars, lognormal; leak cases longer
    L=np.exp(rng.normal(0,0.6,len(c)))*np.where(F[:,1]==1,2.0,1.0)
    cost=0.05+0.10*L
    print('mean cost',cost.mean(),'mean cost leak',cost[F[:,1]==1].mean(),'nonleak',cost[F[:,1]==0].mean())
    out={}
    for pol in ['random','dis','dispercost']:
        R_=[run2(pol,np.random.default_rng(1000+r),c,t,cost,maxq,tau) for r in range(reps)]
        out[pol]=[np.array([x[k] for x in R_]) for k in range(4)]
    np.save('out4.npy',out,allow_pickle=True)
    for target in [0.94,0.948]:
        for pol in out:
            H,S=out[pol][0],out[pol][1]
            n=np.array([need(h,target) for h in H])
            money=np.array([S[r,min(n[r],maxq)-1] for r in range(reps)])
            print(target,pol,'labels median',np.median(n),'p90',np.percentile(n,90),'>max',(n>maxq).mean(),'money median',round(np.median(money),2),'p90',round(np.percentile(money,90),2))
    for pol in out:
        H,S,D,T=out[pol]
        print(pol,[(k,round(H[:,k-1].mean(),4),round(T[:,k-1].mean(),4),round(D[:,k-1].mean(),4)) for k in [20,50,100,200,300]])
