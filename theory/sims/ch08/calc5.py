import itertools
from functools import lru_cache
for k in [1,2,3]:
    n=2*k
    pts=list(itertools.product([0,1],repeat=n))
    fn=lambda x: int(any(x[2*j] and x[2*j+1] for j in range(k)))
    @lru_cache(None)
    def best(fixed):
        sub=[x for x in pts if all(f==-1 or x[i]==f for i,f in enumerate(fixed))]
        if len({fn(x) for x in sub})==1: return 1
        m=10**9
        for i,f in enumerate(fixed):
            if f==-1:
                l=list(fixed); l[i]=0; r=list(fixed); r[i]=1
                m=min(m,best(tuple(l))+best(tuple(r)))
        return m
    print(k,best((-1,)*n))
