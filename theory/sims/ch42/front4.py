from c24 import *
from itertools import product
def show(t):
    if t=='leaf': return '*'
    j,l,r=t; return '%s?(%s|%s)'%('bpq'[j],show(l),show(r))
T=trees([0,1,2])
pts={}
for t in T:
    Ls,opts=evaluate(t,3)
    for choice in product(*opts):
        E=sum(o[1] for o in choice); A=sum(o[2] for o in choice); R=sum(o[3] for o in choice)/24
        key=(E,len(Ls),round(R,4),A)
        lab=''.join(o[0] for o in choice)
        pts.setdefault(key,[]).append((show(t),lab))
F=front(pts)
print(len(pts),len(F))
for f in F: print(f, pts[f][:3], len(pts[f]))
