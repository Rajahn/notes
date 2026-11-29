import itertools, math
# 8 cases with (a,b,p,q,y)
cases=[(1,1,0,0,'S'),(1,1,0,0,'S'),(1,1,0,0,'B'),(1,0,0,0,'B'),(1,0,0,0,'B'),(1,0,1,1,'S'),(0,1,0,0,'O'),(0,0,0,1,'O')]
cells=sorted(set(c[:4] for c in cases))
print("observed cells",len(cells),cells)
K=3
from collections import Counter
mins=0; ties=1
for c in cells:
    cnt=Counter(x[4] for x in cases if x[:4]==c)
    best=max(cnt.values()); n=sum(cnt.values())
    mins+=n-best
    ties*=sum(1 for k in 'SBO' if cnt.get(k,0)==best)
unseen=16-len(cells)
print("min errors",mins,"#opt functions",ties*K**unseen, "total",K**16, "ratio",ties*K**unseen/K**16, 3**-5)
# (a,b,p) only
cells3=sorted(set(c[:3] for c in cases)); print(len(cells3),cells3, 3**(8-len(cells3)))
# rules
def r_wu(a,b,p,q): return 'O' if a==0 else ('S' if (b or p) else 'B')
def r_ji(a,b,p,q): return 'S' if p else ('O' if a==0 else ('S' if b else 'B'))
def r_geng(a,b,p,q): return 'O' if a==0 else ('S' if (b or q) else 'B')
for r in (r_wu,r_ji,r_geng):
    print(r.__name__, sum(r(*c[:4])!=c[4] for c in cases), [r(*x) for x in [(0,0,1,0),(0,0,1,1),(1,0,1,0),(1,0,0,1),(1,1,1,1)]])
