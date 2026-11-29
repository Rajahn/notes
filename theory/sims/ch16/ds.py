import numpy as np, itertools
def em(L, init_gamma, iters=500, tol=1e-8, verbose=False):
    n,m=L.shape
    g=init_gamma.copy()
    hist=[]
    prev=None
    for t in range(iters):
        pi=g.mean(0)
        th=np.zeros((m,2,2))
        for j in range(m):
            for k in range(2):
                for l in range(2):
                    th[j,k,l]=(g[:,k]*(L[:,j]==l)).sum()/g[:,k].sum()
        # E
        lik=np.tile(pi,(n,1))
        for j in range(m):
            lik*=th[j][:,L[:,j]].T
        ll=np.log(lik.sum(1)).sum()
        g=lik/lik.sum(1,keepdims=True)
        hist.append((pi.copy(),th.copy(),ll,g.copy()))
        if prev is not None and abs(ll-prev)<tol: break
        prev=ll
    return hist
def vote_init(L):
    f=L.mean(1)
    return np.stack([1-f,f],1)
if __name__=='__main__':
    rng=np.random.default_rng(0)
    sens=np.array([.9,.8,.9]); spec=np.array([.9,.75,.5])
    found=0
    for trial in range(20000):
        y=(rng.random(10)<0.4).astype(int)
        L=np.zeros((10,3),int)
        for i in range(10):
            for j in range(3):
                p1= sens[j] if y[i]==1 else 1-spec[j]
                L[i,j]=rng.random()<p1
        h=em(L,vote_init(L))
        pi,th,ll,g=h[-1]
        mv=(L.sum(1)>=2).astype(int)
        ds=(g[:,1]>.5).astype(int)
        if len(h)<60 and len(h)>8 and (th>0.03).all() and (th<0.97).all() and (mv!=ds).sum()>=1 and 0.3<pi[1]<0.6:
            found+=1
            print(trial,len(h),L.tolist(), y.tolist(), np.round(pi,3), np.round(g[:,1],3))
            if found>8: break
