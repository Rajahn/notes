from math import comb
from itertools import permutations
def tail(m,e): return sum(comb(m,k)*e**k*(1-e)**(m-k) for k in range(m+1) if k>m/2)
print("ex18.4")
pS1,pS0,cSB,d=0.9,0.1,3,0.25
D1=pS1*cSB-(1-pS1); D0=(1-pS0)-pS0*cSB
t=D0/(D0+D1); crit=D0*D1/(D0+D1); print(D1,D0,t,crit,1-d/D0,d/D1)
print("ex18.6")
rho,eps=0.03,0.15
s=rho+(1-rho)*eps; print("single",s,"maj5",rho+(1-rho)*tail(5,eps),"maj3",rho+(1-rho)*tail(3,eps))
rho0=0.01; e2=(s-rho0)/(1-rho0); print("e2",e2,"div3",rho0+(1-rho0)*tail(3,e2))
print("ex18.7")
sens,spec=0.98,0.90; pb=0.5
po=pb*sens+(1-pb)*spec; r1=pb*sens+(1-pb)*(1-spec); pe=pb*r1+(1-pb)*(1-r1)
print("po",po,"r1",r1,"pe",pe,"kappa",(po-pe)/(1-pe),"regret",pb*(1-sens)*2.4+(1-pb)*(1-spec)*0.4)
print("ex18.8 disjunction, stop when true")
facts={'u':(1,0.2),'v':(2,0.6),'w':(4,0.5)}
best=None
for perm in permutations(facts):
    cost=0; pcont=1
    for f in perm:
        c,p=facts[f]; cost+=pcont*c; pcont*=(1-p)
    print(perm, round(cost,4))
print({f:c/p for f,(c,p) in facts.items()})
