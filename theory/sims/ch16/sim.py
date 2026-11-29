import numpy as np
from ds import em, vote_init
sens=np.array([.9,.75,.95]); spec=np.array([.9,.7,.5]); pi=.4
for n,seed in [(200,0),(200,1),(200,2),(2000,0)]:
    rng=np.random.default_rng(seed)
    y=(rng.random(n)<pi).astype(int)
    pr=np.where(y[:,None]==1,sens,1-spec)
    L=(rng.random((n,3))<pr).astype(int)
    h=em(L,vote_init(L),iters=5000,tol=1e-6)
    p,th,ll,g=h[-1]
    mv=(L.sum(1)>=2).astype(int); ds=(g[:,1]>.5).astype(int)
    print(n,seed,'iters',len(h),'pi',round(p[1],3),[(round(th[j,1,1],3),round(th[j,0,0],3)) for j in range(3)],'MV err',(mv!=y).mean(),'DS err',(ds!=y).mean(), 'A alone',(L[:,0]!=y).mean(), 'diff',(mv!=ds).sum())
    # which patterns flip
    pats={}
    for i in range(n):
        pats.setdefault(tuple(L[i]),round(g[i,1],3))
    print(sorted(pats.items()))
# theoretical: Bayes-optimal error with true params vs MV
import itertools
eb=0;em_=0
for v in itertools.product([1,0],repeat=3):
    p1=pi*np.prod([sens[j] if x else 1-sens[j] for j,x in enumerate(v)]); p0=(1-pi)*np.prod([1-spec[j] if x else spec[j] for j,x in enumerate(v)])
    eb+=min(p1,p0); em_+= p0 if sum(v)>=2 else p1
    print(v, round(p1/(p1+p0),3))
print('bayes err',eb,'mv err',em_)
