import numpy as np
from gibbs import gibbs
sens=np.array([.9,.75,.95]); spec=np.array([.9,.7,.5]); pit=.4
rng=np.random.default_rng(0); n=2000
y=(rng.random(n)<pit).astype(int); pr=np.where(y[:,None]==1,sens,1-spec); L=(rng.random((n,3))<pr).astype(int)
Ys,S,Yd=gibbs(L,T=4000,burn=1000,seed=0)
for k,nm in enumerate(['sensA','sensB','sensC','specA','specB','specC','pi']):
    print(nm,round(S[:,k].mean(),3),np.round(np.percentile(S[:,k],[2.5,97.5]),3))
idx=[i for i in range(n) if tuple(L[i])==(0,1,1)][0]
print('pattern 011 post',Ys[:,idx].mean(), np.percentile(Ys[:,idx],[2.5,97.5]))
print('err', ((Ys.mean(0)>.5)!=y).mean())
