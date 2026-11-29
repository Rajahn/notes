exec(open('dp2.py').read().split('def solve')[0])
from functools import lru_cache
@lru_cache(None)
def best(state,k):
    idx=members(state)
    r=leaf(idx)[0] if k>=1 else float('inf')
    for j in range(3):
        if state[j] is None:
            s0=list(state);s0[j]=0;s1=list(state);s1[j]=1;s0=tuple(s0);s1=tuple(s1)
            if not members(s0) or not members(s1): continue
            for k0 in range(1,k):
                r=min(r,best(s0,k0)+best(s1,k-k0))
    return r
for k in range(1,7): print(k,best((None,None,None),k))
