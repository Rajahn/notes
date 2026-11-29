from base import *
from fractions import Fraction as F
from math import comb
lam=F(2,5)
S=frozenset(range(1,9))
print('D2',V(S,2,lam),'D3',V(S,3,lam),'D1',V(S,1,lam))
# plain DP reachable states for D=2 (no bounds) : count (s,d) states visited
seen=set(); evals=[0]
def plain(s,d):
    seen.add((s,d))
    if d==0: return
    for f in 'abp':
        s0,s1=split(s,f)
        if s0 and s1:
            evals[0]+=1; plain(s0,d-1); plain(s1,d-1)
plain(S,2); print('plain states D2',len(seen),'split evals',evals[0])
seen.clear(); evals[0]=0; plain(S,3); print('plain states D3',len(seen),'split evals',evals[0])
# distinct subsets
print('distinct subsets D3', len({s for s,d in seen}))
# greedy
def greedy(s,d):
    lc,l=leafcost(s)
    if d==0: return lc+lam,l
    best=None
    for f in 'abp':
        s0,s1=split(s,f)
        if s0 and s1:
            c=leafcost(s0)[0]+leafcost(s1)[0]
            if best is None or c<best[0]: best=(c,f,s0,s1)
    if best is None or best[0]+2*lam>=lc+lam: return lc+lam,l
    v0=greedy(best[2],d-1); v1=greedy(best[3],d-1)
    return v0[0]+v1[0], f'{best[1]}?({v1[1]}|{v0[1]})'
print('greedy D2',greedy(S,2),'greedy D3',greedy(S,3))
# leafcosts, collision bounds of all subsets in trace
for s in [S,{7,8},{1,2,3,4,5,6},{4,5,6,8},{1,2,3,7},{1,2,3,4,5,7,8},{4,5,8},{6},{7},{1,2,3},{4,5,6},{1,2,3,4,5},{8},{7,8}]:
    s=frozenset(s); print(sorted(s),'leaf',leafcost(s),'L',coll(s))
# counts for m=50
for d in [2,3,4,5]:
    st=sum(comb(50,k)*2**k for k in range(d+1)); print('m50 d',d,'states',st,'x m',st*50,'brute',50**(2**d-1))
print('words for 10000', -(-10000//64))
