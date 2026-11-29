import itertools
from functools import lru_cache
from collections import Counter
# facts order a,b,p
def T1(a,b,p): return 'S' if b else ('B' if a else 'O')
def T2(a,b,p): return 'O' if not a else ('S' if p else 'B')
def T3(a,b,p): return 'O' if not a else 'S'
def ens(x):
    v=Counter([T1(*x),T2(*x),T3(*x)]); m=max(v.values()); w=[k for k in v if v[k]==m]
    assert len(w)==1, (x,v)
    return w[0]
cells=list(itertools.product([0,1],repeat=3))
for x in cells: print(x, T1(*x),T2(*x),T3(*x), ens(x))
# regions as tuples with None = free
@lru_cache(None)
def label(R):
    vals={ens(x) for x in cells if all(r is None or r==xi for r,xi in zip(R,x))}
    return vals
@lru_cache(None)
def PhiL(R):
    if len(label(R))==1: return 1
    best=None
    for j in range(3):
        if R[j] is None:
            R0=R[:j]+(0,)+R[j+1:]; R1=R[:j]+(1,)+R[j+1:]
            v=PhiL(R0)+PhiL(R1); best=v if best is None else min(best,v)
    return best
@lru_cache(None)
def PhiD(R):
    if len(label(R))==1: return 0
    best=None
    for j in range(3):
        if R[j] is None:
            R0=R[:j]+(0,)+R[j+1:]; R1=R[:j]+(1,)+R[j+1:]
            v=1+max(PhiD(R0),PhiD(R1)); best=v if best is None else min(best,v)
    return best
full=(None,None,None)
print('min leaves',PhiL(full),'min depth',PhiD(full))
for j,n in enumerate('abp'):
    R0=full[:j]+(0,)+full[j+1:]; R1=full[:j]+(1,)+full[j+1:]
    print('root',n,PhiL(R0),PhiL(R1),PhiL(R0)+PhiL(R1), 'depth',1+max(PhiD(R0),PhiD(R1)))
print('regions',3**3,'constant regions',sum(1 for R in itertools.product([None,0,1],repeat=3) if len(label(R))==1))
for R in itertools.product([None,0,1],repeat=3):
    print(R, label(R), PhiL(R))
# naive grafting: replace leaves of T1 with T2 then T3, simplifying redundant tests (tests already decided on path), leaves count = number of consistent paths, before merging
def paths_T1(): return [((('b',1),),'S'),((('b',0),('a',1)),'B'),((('b',0),('a',0)),'O')]
def paths_T2(): return [((('a',0),),'O'),((('a',1),('p',1)),'S'),((('a',1),('p',0)),'B')]
def paths_T3(): return [((('a',0),),'O'),((('a',1),),'S')]
def consistent(c):
    d={}
    for k,v in c:
        if k in d and d[k]!=v: return False
        d[k]=v
    return True
cnt=0; leaves=[]
for c1,l1 in paths_T1():
    for c2,l2 in paths_T2():
        for c3,l3 in paths_T3():
            c=c1+c2+c3
            if consistent(c): leaves.append((dict(c),(l1,l2,l3)))
print('naive leaves',len(leaves))
for d,l in leaves: print(d,l)
