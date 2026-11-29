from fractions import Fraction as F
from itertools import product
# U: poor source freshness (unobserved); X: cold chain; M: temperature excursion; Y: rot
pU=F(3,10)
pX={0:F(8,10),1:F(3,10)}           # P(X=1|U)
pM={1:F(1,10),0:F(6,10)}           # P(M=1|X)
pY={(0,0):F(5,100),(1,0):F(30,100),(0,1):F(30,100),(1,1):F(60,100)}  # P(Y=1|M,U)
def bern(p,v): return p if v else 1-p
J={}
for u,x,m,y in product((0,1),repeat=4):
    J[(u,x,m,y)]=bern(pU,u)*bern(pX[u],x)*bern(pM[x],m)*bern(pY[(m,u)],y)
def P(cond):
    return sum(v for k,v in J.items() if cond(*k))
for x in (1,0):
    obs=P(lambda u,X,m,y: X==x and y==1)/P(lambda u,X,m,y: X==x)
    do=sum(bern(pU,u)*bern(pM[x],m)*pY[(m,u)] for u in (0,1) for m in (0,1))
    # front-door from observed (x,m,y)
    fd=0
    for m in (0,1):
        Pm_x=P(lambda u,X,M,y: X==x and M==m)/P(lambda u,X,M,y: X==x)
        inner=0
        for x2 in (0,1):
            Py=P(lambda u,X,M,y: X==x2 and M==m and y==1)/P(lambda u,X,M,y: X==x2 and M==m)
            inner+=Py*P(lambda u,X,M,y: X==x2)
        fd+=Pm_x*inner
    print('x',x,'obs',float(obs),'do',float(do),'fd',float(fd), fd==do)
print('P(X=1)',float(P(lambda u,x,m,y:x==1)))
# observed tables
for x in (0,1):
  for m in (0,1):
    print('P(Y=1|X=%d,M=%d)'%(x,m), float(P(lambda u,X,M,y:X==x and M==m and y==1)/P(lambda u,X,M,y:X==x and M==m)))
for x in (0,1):
    print('P(M=1|X=%d)'%x, float(P(lambda u,X,M,y:X==x and M==1)/P(lambda u,X,M,y:X==x)))
# inner terms
for m in (0,1):
    inner=sum(P(lambda u,X,M,y: X==x2 and M==m and y==1)/P(lambda u,X,M,y: X==x2 and M==m)*P(lambda u,X,M,y: X==x2) for x2 in (0,1))
    print('inner m',m,float(inner), 'true sum_u', float(sum(bern(pU,u)*pY[(m,u)] for u in (0,1))))
# naive backdoor-free?? P(U=1|X)
for x in (0,1):
    print('P(U=1|X=%d)'%x, float(P(lambda u,X,m,y:X==x and u==1)/P(lambda u,X,m,y:X==x)))
