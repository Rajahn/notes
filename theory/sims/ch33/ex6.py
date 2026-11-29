from fractions import Fraction as F
from itertools import product
def bern(p,v): return p if v else 1-p
pU=F(3,10); pL={0:F(8,10),1:F(3,10)}
pH={(1,0):F(1,10),(1,1):F(3,10),(0,0):F(6,10),(0,1):F(8,10)}  # (L,U)
pR={(0,0):F(5,100),(1,0):F(30,100),(0,1):F(30,100),(1,1):F(60,100)}  # (H,U)
J={}
for u,l,h,r in product((0,1),repeat=4):
    J[(u,l,h,r)]=bern(pU,u)*bern(pL[u],l)*bern(pH[(l,u)],h)*bern(pR[(h,u)],r)
P=lambda f: sum(v for k,v in J.items() if f(*k))
for l in (1,0):
    obs=P(lambda u,L,h,r:L==l and r)/P(lambda u,L,h,r:L==l)
    do=sum(bern(pU,u)*bern(pH[(l,u)],h)*pR[(h,u)] for u in (0,1) for h in (0,1))
    fd=sum(P(lambda u,L,H,r:L==l and H==h)/P(lambda u,L,H,r:L==l)*sum(P(lambda u,L,H,r:L==l2 and H==h and r)/P(lambda u,L,H,r:L==l2 and H==h)*P(lambda u,L,H,r:L==l2) for l2 in (0,1)) for h in (0,1))
    print(l,'obs',float(obs),'do',float(do),'fd',float(fd))
