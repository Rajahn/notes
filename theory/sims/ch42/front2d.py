from trees import *
T=trees([0,1,2],3)
print(len(T))
pts={}
for t in T:
    o=objs(t)
    pts.setdefault(o,t)
import itertools
def dominates(u,v): return all(x<=y for x,y in zip(u,v)) and u!=v
P=list(pts)
for proj,name in [((0,1),'E,L'),((0,2),'E,R'),((1,2),'L,R'),((0,1,2),'E,L,R')]:
    Q=set(tuple(p[i] for i in proj) for p in P)
    F=sorted(q for q in Q if not any(dominates(r,q) for r in Q))
    print(name,F)
