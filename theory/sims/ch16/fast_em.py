import numpy as np, itertools, sys
P=np.array(list(itertools.product([1,0],repeat=3)))  # 8x3
def em_counts(c, iters=300, tol=1e-9):
    c=np.asarray(c,float); n=c.sum()
    f=P.mean(1); g=np.stack([1-f,f],1)  # vote fraction init per pattern
    prev=None
    for t in range(iters):
        w=c[:,None]*g
        pi=w.sum(0)/n
        # th[j,k,1] = P(L=1|Y=k)
        th1=np.array([[ (w[:,k]*P[:,j]).sum()/w[:,k].sum() for k in range(2)] for j in range(3)])
        lik=np.tile(pi,(8,1)).copy()
        for j in range(3):
            for k in range(2):
                lik[:,k]*=np.where(P[:,j]==1,th1[j,k],1-th1[j,k])
        tot=lik.sum(1)
        ll=(c[c>0]*np.log(tot[c>0])).sum()
        g=lik/tot[:,None]
        if prev is not None and abs(ll-prev)<tol: return t+1,pi,th1,g,ll
        prev=ll
    return iters,pi,th1,g,ll

