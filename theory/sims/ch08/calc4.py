import itertools
from functools import lru_cache
n=4
pts=list(itertools.product([0,1],repeat=n))
def fn(x): return int((x[0] and x[1]) or (x[2] and x[3]))
# min leaves of decision tree computing fn restricted to subcube
@lru_cache(None)
def best(fixed):  # fixed: tuple of -1/0/1
    sub=[x for x in pts if all(f==-1 or x[i]==f for i,f in enumerate(fixed))]
    vals={fn(x) for x in sub}
    if len(vals)==1: return 1
    m=10**9
    for i,f in enumerate(fixed):
        if f==-1:
            l=list(fixed); l[i]=0; r=list(fixed); r[i]=1
            m=min(m,best(tuple(l))+best(tuple(r)))
    return m
print('min leaves', best((-1,)*4))
# rule-list region of rule k: list of 2-literal conjunctions on disjoint vars, k-1 previous
# minimal DNF terms for  t_k AND not t1 ... not t_{k-1}: count prime implicants needed
from itertools import product
for k in range(1,6):
    nv=2*k
    P=list(product([0,1],repeat=nv))
    def g(x):
        if not (x[-2] and x[-1]): return 0
        return int(all(not(x[2*j] and x[2*j+1]) for j in range(k-1)))
    cnt=sum(g(x) for x in P)
    print(k,'region frac',cnt/2**nv,'expanded terms',2**(k-1))
