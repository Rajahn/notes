import itertools
from fractions import Fraction as F
data={1:(1,1,0,'S'),2:(1,1,0,'S'),3:(1,1,0,'B'),4:(1,0,0,'B'),5:(1,0,0,'B'),6:(1,0,1,'S'),7:(0,1,0,'O'),8:(0,0,0,'O')}
feat={'a':0,'b':1,'p':2}
C={('S','S'):0,('S','B'):3,('S','O'):1,('B','S'):1,('B','B'):0,('B','O'):1,('O','S'):1,('O','B'):1,('O','O'):0}
Y='SBO'
def leafcost(s):
    if not s: return 0,None
    return min((sum(C[(data[i][3],l)] for i in s),l) for l in Y)
def coll(s,fs=('a','b','p')):
    g={}
    for i in s: g.setdefault(tuple(data[i][feat[f]] for f in fs),[]).append(i)
    return sum(leafcost(v)[0] for v in g.values())
def split(s,f):
    s0=frozenset(i for i in s if data[i][feat[f]]==0); s1=frozenset(i for i in s if data[i][feat[f]]==1)
    return s0,s1
from functools import lru_cache
def V(s,d,lam,fs=('a','b','p')):
    @lru_cache(None)
    def v(s,d):
        best=(leafcost(s)[0]+lam,'leaf')
        if d==0: return best
        for f in fs:
            s0,s1=split(s,f)
            if not s0 or not s1: continue
            val=v(s0,d-1)[0]+v(s1,d-1)[0]
            if val<best[0]-1e-12: best=(val,f)
        return best
    return v(frozenset(s),d)
