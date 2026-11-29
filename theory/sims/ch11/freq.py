from base import *
from fractions import Fraction as F
import itertools
lam=F(2,5)
S=range(1,9)
fs='abp'
def N(cond):
    return {k:sum(1 for i in S if data[i][3]==k and all(data[i][feat[f]]==v for f,v in cond)) for k in Y}
print('total',N([]))
for f in fs: print(f,N([(f,1)]))
for f,g in itertools.combinations(fs,2): print(f,g,N([(f,1),(g,1)]))
# derive leaf counts for tree b?(a?..|p?..)
def sub(x,y): return {k:x[k]-y[k] for k in Y}
def add(x,y): return {k:x[k]+y[k] for k in Y}
T=N([]);Nb=N([('b',1)]);Np=N([('p',1)]);Nab=N([('a',1),('b',1)]);Nbp=N([('b',1),('p',1)]);Na=N([('a',1)])
leaves=[Nab,sub(Nb,Nab),sub(Np,Nbp),add(sub(sub(T,Nb),Np),Nbp)]
print(leaves)
def lc(cnt): return min((sum(cnt[k]*C[(k,l)] for k in Y),l) for l in Y)
print([lc(x) for x in leaves], sum(lc(x)[0] for x in leaves)+4*lam)
# number of depth-2 trees (structures) m=3: root m, each child m -> m^3 = 27 incl trivial
# parity check
def parity_check(m,r):
    pts=list(itertools.product([0,1],repeat=m))
    lab={x:sum(x[:r])%2 for x in pts}
    from functools import lru_cache
    @lru_cache(None)
    def best(s,d):
        s=list(s); e=min(sum(1 for x in s if lab[x]!=c) for c in (0,1))
        if d==0: return e
        b=e
        for j in range(m):
            s0=tuple(x for x in s if x[j]==0); s1=tuple(x for x in s if x[j]==1)
            if s0 and s1: b=min(b,best(s0,d-1)+best(s1,d-1))
        return b
    return [best(tuple(pts),d) for d in range(r+1)], len(pts)
print(parity_check(4,3)); print(parity_check(5,3))
