from base import *
from fractions import Fraction as F
S=frozenset(range(1,9))
def trees(s,d):
    lc,l=leafcost(s)
    yield (lc,1,l)
    if d==0: return
    for f in 'abp':
        s0,s1=split(s,f)
        if not s0 or not s1: continue
        for c0,k0,d0 in trees(s0,d-1):
            for c1,k1,d1 in trees(s1,d-1):
                yield (c0+c1,k0+k1,f'{f}?({d1}|{d0})')
for D in [1,2,3]:
    best={}
    for c,k,desc in trees(S,D):
        if k not in best or c<best[k][0]: best[k]=(c,desc)
    print(D,sorted(best.items()))
# similarity example
print('V1 {1..5}',V(frozenset({1,2,3,4,5}),1,F(2,5)), 'L',coll({1,2,3,4,5}))
print('V1 {1..6}',V(frozenset({1,2,3,4,5,6}),1,F(2,5)))
# lam=0.25 D=2 ties?
lam=F(1,4)
vals=sorted((c+lam*k,desc) for c,k,desc in trees(S,2))
print(vals[:4])
# MIP counts
def mip(n,D,m,K): 
    br=2**D-1; lv=2**D
    return dict(z=n*lv,a=m*br,d=br,l=lv,c=K*lv,total=n*lv+m*br+br+lv+K*lv)
print(mip(8,2,3,3)); print(mip(10000,4,50,3))
