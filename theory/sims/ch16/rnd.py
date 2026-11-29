import numpy as np, itertools, sys
from fast_em import em_counts, P
rng=np.random.default_rng(1)
N=int(sys.argv[1]); out=[]
for t in range(30000):
    pi=rng.uniform(.3,.6); sens=rng.uniform(.6,.97,3); spec=rng.uniform(.5,.97,3)
    pp=np.array([ pi*np.prod([sens[j] if x else 1-sens[j] for j,x in enumerate(r)]) + (1-pi)*np.prod([1-spec[j] if x else spec[j] for j,x in enumerate(r)]) for r in P])
    raw=pp*N; c=np.floor(raw).astype(int); rem=N-c.sum()
    c[np.argsort(-(raw-c))[:rem]]+=1
    it,pi2,th1,g,ll=em_counts(c)
    if it>=300 or np.isnan(th1).any(): continue
    s2=th1[:,1]; p2=1-th1[:,0]
    if (s2<0.6).any() or (p2<0.5).any() or (s2>0.97).any() or (p2>0.97).any(): continue
    mv=P.sum(1)>=2; ds=g[:,1]>0.5
    nd=((mv!=ds)&(c>0)).sum()
    if nd==0: continue
    out.append((it,c.tolist(),round(pi2[1],3),np.round(s2,3).tolist(),np.round(p2,3).tolist(),np.round(g[:,1],3).tolist()))
out.sort(key=lambda r:r[0])
print(len(out))
seen=set()
for r in out:
    if tuple(r[1]) in seen: continue
    seen.add(tuple(r[1])); print(r)
    if len(seen)>12: break
