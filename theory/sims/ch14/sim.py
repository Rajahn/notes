import numpy as np
rng=np.random.default_rng(20261127)
def best_stump(X,y):
    n,m=X.shape; best=(-1,None)
    for j in range(m):
        o=np.argsort(X[:,j]); xs=X[o,j]; ys=y[o]
        # cut after position k: left = first k
        c1=np.cumsum(ys); k=np.arange(1,n)
        L1=c1[:-1]; L0=k-L1; R1=c1[-1]-L1; R0=(n-k)-R1
        acc=np.maximum(L1,L0)+np.maximum(R1,R0)
        kk=np.argmax(acc)
        if acc[kk]>best[0]:
            thr=(xs[kk]+xs[kk+1])/2
            best=(acc[kk],(j,thr))
    return best[1]
def fit_leaves(X,y,j,thr):
    left=X[:,j]<=thr
    def maj(v): return int(v.mean()>=0.5) if len(v) else 0
    return maj(y[left]),maj(y[~left])
def pred(X,j,thr,l,r): return np.where(X[:,j]<=thr,l,r)
R=300; n=100; m=50; accA=[]; accB=[]; trainacc=[]
for rep in range(R):
    X=rng.random((n,m)); y=rng.integers(0,2,n)
    j,thr=best_stump(X,y)
    l,r=fit_leaves(X,y,j,thr); trainacc.append((pred(X,j,thr,l,r)==y).mean())
    folds=np.array_split(rng.permutation(n),10)
    cA=cB=0
    for te in folds:
        tr=np.setdiff1d(np.arange(n),te)
        l,r=fit_leaves(X[tr],y[tr],j,thr); cA+=(pred(X[te],j,thr,l,r)==y[te]).sum()
        j2,t2=best_stump(X[tr],y[tr]); l2,r2=fit_leaves(X[tr],y[tr],j2,t2); cB+=(pred(X[te],j2,t2,l2,r2)==y[te]).sum()
    accA.append(cA/n); accB.append(cB/n)
print(np.mean(trainacc),np.mean(accA),np.mean(accB))
