import numpy as np, itertools, math, sys
def build(K):
    cells=np.array(list(itertools.product([0,1],repeat=K)))
    L=[(np.zeros(len(cells),bool),1),(np.ones(len(cells),bool),1)]
    T1=list(L)
    for j in range(K):
        for a in [0,1]:
            for b_ in [0,1]:
                T1.append((np.where(cells[:,j]==1,bool(b_),bool(a)),2))
    T=list(L)
    for j in range(K):
        for vl,sl in T1:
            for vr,sr in T1:
                T.append((np.where(cells[:,j]==1,vr,vl),sl+sr))
    d={}
    for i,(v,s) in enumerate(T):
        k=v.tobytes()
        if k not in d or s<T[d[k]][1]: d[k]=i
    idx=sorted(d.values(),key=lambda i:(T[i][1],i))
    P=np.array([T[i][0] for i in idx]); size=np.array([T[i][1] for i in idx])
    return cells,P,size,len(T)
K=8
cells,P,size,nT=build(K)
W=2**np.arange(K-1,-1,-1)
Pf=P.astype(float); Pn=(~P).astype(float)
def make_pool(rng,N=4000,prare=0.015,noise=0.05):
    b=rng.random(N)<0.4
    p=np.where(b,rng.random(N)<0.05,rng.random(N)<prare)
    q=np.where(p,rng.random(N)<0.6,rng.random(N)<0.1)
    r=rng.random(N)<0.6
    others=rng.random((N,K-4))<0.4
    F=np.column_stack([b,p,q,r,others]).astype(int)
    c=(F*W).sum(1)
    hidden=np.where(b,r,p).astype(bool)
    flip=rng.random(N)<noise
    return F,c,hidden^flip,hidden
def run(policy,rng,c,t,maxq,tau=1,init=10):
    N=len(c); nS=np.zeros(len(cells)); nB=np.zeros(len(cells))
    asked=np.zeros(N,bool); hist=[]; Rsize=[]; dismass=[]
    for k in range(maxq):
        if policy=='random' or k<init:
            cand=np.flatnonzero(~asked); j=cand[rng.integers(len(cand))]
        else:
            err=Pf@nB+Pn@nS; R=err<=err.min()+tau
            votes=P[R].mean(0); dis=np.minimum(votes,1-votes)
            score=dis[c].copy(); score[asked]=-1; best=score.max()
            cand=np.flatnonzero(score==best) if best>0 else np.flatnonzero(~asked)
            j=cand[rng.integers(len(cand))]
        asked[j]=True
        if t[j]: nS[c[j]]+=1
        else: nB[c[j]]+=1
        err=Pf@nB+Pn@nS; i=np.flatnonzero(err==err.min())[0]
        hist.append((P[i][c]==t).mean())
        R=err<=err.min()+tau; votes=P[R].mean(0)
        dismass.append(((votes>0)&(votes<1))[c].mean())
    return np.array(hist),np.array(dismass),asked
def need(h,target):
    bad=np.flatnonzero(h<target); return bad[-1]+2 if len(bad) else 1
if __name__=='__main__':
    reps=int(sys.argv[1]); maxq=int(sys.argv[2]); tau=int(sys.argv[3])
    rng=np.random.default_rng(7)
    F,c,t,hidden=make_pool(rng)
    fids=(P[:,c]==t[None,:]).mean(1)
    print('K',K,'trees',nT,'distinct',len(P),'N',len(c),'S frac',t.mean())
    print('hidden fid',(hidden==t).mean(),'best',fids.max(),'rare cell frac',((F[:,0]==0)&(F[:,1]==1)).mean())
    ign=np.where(F[:,0]==1,F[:,3]==1,False)
    print('fid of b&r (ignore p)',(ign==t).mean())
    out={}
    for pol in ['random','dis']:
        Hs=[];Ds=[]
        for r in range(reps):
            h,dm,_=run(pol,np.random.default_rng(1000+r),c,t,maxq,tau)
            Hs.append(h);Ds.append(dm)
        out[pol]=(np.array(Hs),np.array(Ds))
    np.save('out.npy',out,allow_pickle=True)
    for target in [0.935,0.94,0.945,0.95]:
        for pol in out:
            n=np.array([need(h,target) for h in out[pol][0]])
            print(target,pol,'median',np.median(n),'mean',round(n.mean(),1),'p90',np.percentile(n,90),'>max',(n>maxq).mean())
    for pol in out:
        H=out[pol][0]; print(pol,'mean fid at',[ (k,round(H[:,k-1].mean(),4)) for k in [20,50,100,200,400,maxq]])
