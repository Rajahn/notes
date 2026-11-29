exec(open('e.py').read().split('groups=')[0])
import itertools
rs=[]
for labs in itertools.product('SB',repeat=4):
    rule=dict(zip(cells,labs)); rs.append((labs,err(P,rule),err(Q,rule)))
mP=min(r[1] for r in rs); mQ=min(r[2] for r in rs); print(mP,mQ)
# minimax over mixtures: grid over pairs suffices for 2 constraints (LP with 2 objectives -> mixture of 2 rules)
best=(9,None)
for a in rs:
    for b in rs:
        for t in [i/1000 for i in range(1001)]:
            e1=t*(a[1]-mP)+(1-t)*(b[1]-mP); e2=t*(a[2]-mQ)+(1-t)*(b[2]-mQ)
            if max(e1,e2)<best[0]: best=(max(e1,e2),(a[0],b[0],t))
print(best)
print("2-rule", 0.10/0.45, 0.35*0.10/0.45)
from fractions import Fraction as F
# exact: minimize s subject to sum t_i e1_i <= s, sum t_i e2_i <= s; check all pairs exactly
best=None
E=[(F(round(r[1]*10000),10000)-F(1,20), F(round(r[2]*10000),10000)-F(3,20)) for r in rs]
for (a1,a2) in E:
    for (b1,b2) in E:
        cands=[F(0),F(1)]
        den=(a1-b1)-(a2-b2)
        if den!=0:
            t=(b2-b1)/den
            if 0<=t<=1: cands.append(t)
        for t in cands:
            v=max(t*a1+(1-t)*b1,t*a2+(1-t)*b2)
            if best is None or v<best: best=v
print("exact",best,float(best))
