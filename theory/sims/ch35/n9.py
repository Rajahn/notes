import numpy as np
cells=[(a,b) for a in (0,1) for b in (0,1)]
e=lambda u1,u2:0.2+0.3*u1+0.3*u2
m0=lambda u1,u2:0.06+0.10*u1+0.30*u2
m1=lambda u1,u2:m0(u1,u2)-0.05-0.10*u2
P=0.25
for c in cells: print(c,"e",e(*c),"m0",m0(*c),"m1",m1(*c),"tau",m1(*c)-m0(*c))
Et=sum(P*e(*c) for c in cells)
c1=sum(P*e(*c)*m1(*c) for c in cells)/Et
c0=sum(P*(1-e(*c))*m0(*c) for c in cells)/(1-Et)
print("P(W=1)",Et,"E[Y|W=1]",c1,"E[Y|W=0]",c0,"naive",c1-c0)
# bias formula both bad: mu~ = const c1,c0 ; e~ = 0.5
b1=sum(P*(e(*c)/0.5-1)*(m1(*c)-c1) for c in cells)
b0=sum(P*((1-e(*c))/0.5-1)*(m0(*c)-c0) for c in cells)
print("bias Y1 part",b1,"Y0 part",b0,"total",b1-b0,"psi",-0.1+b1-b0)
# propensity strata: stratum e=0.5 cells (0,1),(1,0)
