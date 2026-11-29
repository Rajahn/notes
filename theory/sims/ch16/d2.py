import numpy as np
from ds import em, vote_init
from map import designs
L=np.array(designs['d2'])
h=em(L,vote_init(L),iters=100000,tol=0)
lls=[x[2] for x in h]
for tol in [1e-3,1e-4,1e-6]:
    for t in range(1,len(lls)):
        if lls[t]-lls[t-1]<tol: print('tol',tol,'iter',t+1,round(lls[t],5)); break
print('final', len(h), lls[-1])
# random inits
rng=np.random.default_rng(3)
sols={}
for r in range(200):
    g0=rng.random(10); g=np.stack([1-g0,g0],1)
    hh=em(L,g,iters=3000,tol=1e-10)
    pi,th,ll,gg=hh[-1]
    key=(round(ll,2), tuple((gg[:,1]>.5).astype(int)))
    sols.setdefault(key,[0,pi,th]); sols[key][0]+=1
for k,v in sorted(sols.items(),key=lambda kv:-kv[0][0]):
    pi,th=v[1],v[2]
    print(k,v[0],round(pi[1],3),[(round(th[j,1,1],2),round(th[j,0,0],2)) for j in range(3)])
