from base import *
from fractions import Fraction as F
lam=F(2,5)
def fmt(s): return '{'+','.join(map(str,sorted(s)))+'}'
cache={}  # (s,d) -> ('opt',v) or ('lb',v)
log=[]
calls=[0]
def LB(s,d):
    if d==0: return leafcost(s)[0]+lam
    base=coll(s)+lam
    e=cache.get((s,d))
    if e: return max(base,e[1])
    return base
def solve(s,d,ub,ind=''):
    """return value if V_d(s)<ub (exact), else None (and store lb>=ub)"""
    calls[0]+=1
    key=(s,d)
    if key in cache:
        st,v=cache[key]
        if st=='opt':
            log.append(f'{ind}HIT {fmt(s)} d={d} V={v}')
            return v if v<ub else None
        if v>=ub:
            log.append(f'{ind}HIT-LB {fmt(s)} d={d} lb={v}>=ub={ub}')
            return None
    lc,l=leafcost(s); leafv=lc+lam
    L=coll(s)
    best=leafv; bestdesc=l
    log.append(f'{ind}solve {fmt(s)} d={d} ub={ub} leaf={l}:{leafv} L+lam={L+lam} L+2lam={L+2*lam}')
    if d==0 or leafv<=L+2*lam:
        if d>0: log.append(f'{ind}  leaf-penalty stop')
        cache[key]=('opt',leafv); return leafv if leafv<ub else None
    cur=min(best,ub)
    for f in 'abp':
        s0,s1=split(s,f)
        if not s0 or not s1: continue
        l0,l1=LB(s0,d-1),LB(s1,d-1)
        if l0+l1>=cur:
            log.append(f'{ind}  split {f}: LB {l0}+{l1}={l0+l1}>={cur} PRUNE'); continue
        log.append(f'{ind}  split {f}: {fmt(s0)}|{fmt(s1)} LB {l0}+{l1}={l0+l1}<{cur}')
        # solve the child with larger LB? keep order: s1 (f=1) then s0? use s0 first
        first,second=(s0,s1)
        lf,ls=(l0,l1)
        v0=solve(first,d-1,cur-ls,ind+'    ')
        if v0 is None:
            log.append(f'{ind}  split {f}: first child failed'); continue
        if v0+ls>=cur:
            log.append(f'{ind}  split {f}: V0+LB1={v0+ls}>={cur} PRUNE'); continue
        v1=solve(second,d-1,cur-v0,ind+'    ')
        if v1 is None:
            log.append(f'{ind}  split {f}: second child failed'); continue
        if v0+v1<cur:
            cur=v0+v1; best=cur; bestdesc=f
            log.append(f'{ind}  split {f}: total {cur} NEW BEST')
    if best<ub and best<=cur:
        cache[key]=('opt',best); log.append(f'{ind}=> {fmt(s)} d={d} V={best} via {bestdesc}'); return best
    cache[key]=('lb',ub); log.append(f'{ind}=> {fmt(s)} d={d} FAIL lb>={ub}'); return None
S=frozenset(range(1,9))
import sys
D=int(sys.argv[1]) if len(sys.argv)>1 else 2
v=solve(S,D,F(10**6))
print('\n'.join(log)); print('V=',v,'calls',calls[0],'cache',len(cache))
for k,e in cache.items(): print(fmt(k[0]),k[1],e[0],e[1])
