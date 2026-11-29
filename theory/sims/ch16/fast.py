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
N=int(sys.argv[1])
out=[]
for combo in itertools.combinations_with_replacement(range(8),N):
    c=np.bincount(combo,minlength=8)
    it,pi,th1,g,ll=em_counts(c)
    if it>=300 or np.isnan(th1).any(): continue
    sens=th1[:,1]; spec=1-th1[:,0]
    if (sens<0.6).any() or (spec<0.55).any() or (sens>0.98).any() or (spec>0.98).any(): continue
    if not (0.3<pi[1]<0.6): continue
    mv=P.sum(1)>=2; ds=g[:,1]>0.5
    nd=((mv!=ds)&(c>0)).sum()
    out.append((nd,it,c.tolist(),round(pi[1],3),np.round(sens,2).tolist(),np.round(spec,2).tolist(),np.round(g[:,1],3).tolist()))
out.sort(key=lambda r:(-r[0],r[1]))
print(len(out))
for r in out[:15]: print(r)
