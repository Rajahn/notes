from fractions import Fraction as F
from itertools import product
def bern(p,v): return p if v else 1-p
pL=F(65,100); pH={1:F(1,10),0:F(6,10)}; pR={0:F(1,10),1:F(4,10)}; pD=F(1,10)
J={}
for l,h,r,d in product((0,1),repeat=4):
    J[(l,h,r,d)]=bern(pL,l)*bern(pH[l],h)*bern(pR[h],r)*bern(pD,d)
for l in (0,1):
    num=sum(v for (L,h,r,d),v in J.items() if L==l and (r|d) and d)
    den=sum(v for (L,h,r,d),v in J.items() if L==l and (r|d))
    print('P(D=1|C=1,L=%d)'%l, float(num/den))
