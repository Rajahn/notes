from functools import lru_cache
from itertools import product
f=lambda x:(x[0]&x[1])|(x[2]&x[3])
@lru_cache(None)
def best(fixed):  # fixed: tuple of -1/0/1
    pts=[x for x in product((0,1),repeat=4) if all(fx<0 or fx==xi for fx,xi in zip(fixed,x))]
    vals={f(x) for x in pts}
    if len(vals)==1: return 1
    r=10**9
    for j in range(4):
        if fixed[j]<0:
            l=list(fixed); l[j]=0; a=best(tuple(l)); l[j]=1; b=best(tuple(l))
            r=min(r,a+b)
    return r
print('min leaves',best((-1,-1,-1,-1)))
# DNF with 2 terms; count terms needed in rule list: 2 rules + default
