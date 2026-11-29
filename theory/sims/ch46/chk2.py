import math, itertools
from world import *
J=world()
from collections import defaultdict
cell=defaultdict(float)
for k,p in J.items(): cell[vv(k)]+=p
for z in sorted(cell): print(z, round(cell[z]*3000,1))
# TV(P1,P0) and likelihood ratios
J1=world(pp=1.0); J0=world(pp=0.0)
def joint(J):
    D=defaultdict(float)
    for k,pr in J.items():
        py=py_given(*k[:4])
        for y in LABELS: D[(vv2(k),y)]+=pr*py[y]
    return D
D1,D0=joint(J1),joint(J0)
print('TV(P1,P0)',0.5*sum(abs(D1[z]-D0[z]) for z in set(D1)|set(D0)))
# ratios of Y-and-other part
# CEGIS exact count
s=0
for k in range(6):
    s+=16**k; print(k,s)
n=3000;d=0.05
for T in (8,9):
    e=math.sqrt((16*math.log(3)+T*math.log(5)+math.log(2/d))/(2*n)); print(T,2*e)
