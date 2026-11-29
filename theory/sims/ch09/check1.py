import itertools, math
from functools import lru_cache
from math import comb, log, lgamma

# min decision tree leaves for a function given as truth table over m vars
def min_tree_leaves(f, m):
    # state: dict of restricted vars -> function restricted; memo on frozenset of (var,val)
    @lru_cache(None)
    def best(restr):
        rd = dict(restr)
        free=[j for j in range(m) if j not in rd]
        vals=set()
        for bits in itertools.product([0,1], repeat=len(free)):
            x=[0]*m
            for j,v in rd.items(): x[j]=v
            for j,v in zip(free,bits): x[j]=v
            vals.add(f(tuple(x)))
        if len(vals)==1: return 1
        b=10**9
        for j in free:
            b=min(b, best(tuple(sorted(rd.items()|{(j,0)})))+best(tuple(sorted(rd.items()|{(j,1)}))))
        return b
    return best(tuple())

def fk(k):
    def f(x):
        return int(any(x[2*i] and x[2*i+1] for i in range(k)))
    return f
for k in [1,2,3,4]:
    print('f_k k=',k,'m=',2*k,'min leaves',min_tree_leaves(fk(k),2*k), '2^k=',2**k)
par=lambda x: sum(x)%2
for m in [2,3,4]:
    print('parity m',m,min_tree_leaves(par,m))
# min DNF size of not f_k by brute force for k=2: prime implicants
