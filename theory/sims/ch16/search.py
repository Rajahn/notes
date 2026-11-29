import numpy as np, itertools
from ds import em, vote_init
pats=list(itertools.product([1,0],repeat=3))
res=[]
for combo in itertools.combinations_with_replacement(range(8),10):
    L=np.array([pats[c] for c in combo])
    if len(set(combo))<5: continue
    h=em(L,vote_init(L),iters=200,tol=1e-10)
    if len(h)>=200: continue
    pi,th,ll,g=h[-1]
    if not ((th>0.05).all() and (th<0.95).all()): continue
    if not (0.3<pi[1]<0.6): continue
    mv=(L.sum(1)>=2); ds=g[:,1]>.5
    if (mv!=ds).sum()==0: continue
    # A best
    acc=[(th[j,1,1]+th[j,0,0])/2 for j in range(3)]
    res.append((len(h),combo,np.round(pi[1],3),[ (round(th[j,1,1],2),round(th[j,0,0],2)) for j in range(3)],np.round(g[:,1],3)))
print(len(res))
for r in sorted(res,key=lambda r:r[0])[:40]: print(r)
