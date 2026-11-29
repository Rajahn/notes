from c24 import trees, evaluate, front
from itertools import product
def show(t):
    if t=='leaf': return '*'
    j,l,r=t; return '%s?(%s|%s)'%('bpq'[j],show(l),show(r))
for free in [[0,1,2],[0,1]]:
    pts={}
    for t in trees(free):
        Ls,opts=evaluate(t,3)
        for ch in product(*opts):
            key=(sum(o[1] for o in ch),len(Ls),round(sum(o[3] for o in ch)/24,4),sum(o[2] for o in ch))
            pts.setdefault(key,(show(t),''.join(o[0] for o in ch)))
    F=front(pts)
    print(free,len(F))
    for f in F:
        if f[3]<=8: print(' ',f,pts[f])
    # Rashomon-like: rules with A=0 and E<=7
    print('  A=0,E<=8:',sorted((k,v) for k,v in pts.items() if k[3]==0 and k[0]<=8))
