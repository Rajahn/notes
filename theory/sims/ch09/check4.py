import itertools
from math import comb, log
for (a,b,p) in itertools.product([0,1],repeat=3):
    f = int(a and (b or p)); sc=int(2*a+b+p>=3); F=4*a+2*b-5
    print((a,b,p),f,sc, int(a and b), F, int(F>0))
for m,r in [(64,6),(256,8),(1024,10)]:
    D=comb(m,r); print(m,r,D, 0.01**2*(D-2))
# 1-DL example from exercise: x1->1, x2->0, x3->1, else 0
f=lambda x: 1 if x[0] else (0 if x[1] else (1 if x[2] else 0))
print([ (x,f(x)) for x in itertools.product([0,1],repeat=3)])
# AND m influence
print(2**-(10-1))
# majority influence
