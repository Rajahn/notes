import numpy as np
from ds import vote_init
from map import designs
def onecoin(L,iters=5000,tol=1e-8):
    n,m=L.shape; g=vote_init(L); prev=None
    for t in range(iters):
        pi=g.mean(0)
        p=np.array([ (g[np.arange(n),L[:,j]]).mean() for j in range(m)])
        lik=np.tile(pi,(n,1))
        for j in range(m):
            for k in range(2): lik[:,k]*=np.where(L[:,j]==k,p[j],1-p[j])
        ll=np.log(lik.sum(1)).sum(); g=lik/lik.sum(1,keepdims=True)
        if prev is not None and abs(ll-prev)<tol: break
        prev=ll
    return t+1,pi,p,g,ll
L=np.array(designs['d2'])
it,pi,p,g,ll=onecoin(L); print('d2 onecoin',it,np.round(pi,3),np.round(p,3),np.round(g[:,1],3),round(ll,4))
sens=np.array([.9,.75,.95]); spec=np.array([.9,.7,.5]); pit=.4
rng=np.random.default_rng(0); n=2000
y=(rng.random(n)<pit).astype(int); pr=np.where(y[:,None]==1,sens,1-spec); L=(rng.random((n,3))<pr).astype(int)
it,pi,p,g,ll=onecoin(L); print('sim onecoin',it,np.round(pi,3),np.round(p,3),'err',((g[:,1]>.5)!=y).mean())
pats={}
for i in range(n): pats.setdefault(tuple(L[i]),round(g[i,1],3))
print(sorted(pats.items()))
# Rogan-Gladen with uncertainty
rng=np.random.default_rng(1)
a=rng.beta(1+90,1+10,100000); b=rng.beta(1+95,1+5,100000); q=0.22
pis=(q+b-1)/(a+b-1); print('RG',np.mean(pis),np.percentile(pis,[2.5,97.5]))
from scipy.special import expit
print([round(expit(x),3) for x in [2,0.4,-1, 0]])
