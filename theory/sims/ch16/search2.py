import numpy as np, itertools,sys
from ds import em, vote_init
pats=list(itertools.product([1,0],repeat=3))
N=int(sys.argv[1])
res=[]
for combo in itertools.combinations_with_replacement(range(8),N):
    L=np.array([pats[c] for c in combo])
    h=em(L,vote_init(L),iters=150,tol=1e-9)
    if len(h)>=150: continue
    pi,th,ll,g=h[-1]
    if not ((th>0.02).all() and (th<0.98).all()): continue
    if not (0.3<pi[1]<0.6): continue
    sens=th[:,1,1]; spec=th[:,0,0]
    if (sens<0.6).any() or (spec<0.55).any(): continue
    mv=(L.sum(1)>=2); ds=g[:,1]>.5
    nd=(mv!=ds).sum()
    res.append((nd,len(h),combo,round(pi[1],3),[(round(a,2),round(b,2)) for a,b in zip(sens,spec)],np.round(g[:,1],3).tolist()))
print(len(res))
res.sort(key=lambda r:(-r[0],r[1]))
for r in res[:25]: print(r)
