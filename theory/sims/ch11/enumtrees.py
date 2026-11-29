from base import *
from fractions import Fraction as F
import itertools
S=frozenset(range(1,9))
lam=F(2,5)
# enumerate all trees of depth<=2 as functions: structures
def trees(s,d):
    # yield (obj, desc) for all trees of depth<=d on s (only nontrivial splits)
    lc,l=leafcost(s)
    yield (lc+lam, l)
    if d==0: return
    for f in 'abp':
        s0,s1=split(s,f)
        if not s0 or not s1: continue
        for o0,d0 in trees(s0,d-1):
            for o1,d1 in trees(s1,d-1):
                yield (o0+o1, f'{f}?({d1}|{d0})')
res=sorted(set(trees(S,2)))
for r in res[:12]: print(float(r[0]),r[1])
print(len(res))
