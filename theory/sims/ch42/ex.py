import math
from math import erf,sqrt,exp,pi
Phi=lambda z:0.5*(1+erf(z/sqrt(2))); phi=lambda z:exp(-z*z/2)/sqrt(2*pi)
mu,s,fb=0.2596,0.0295,0.22
z=(fb-mu)/s; print('ex EI 0.3',z,Phi(z),phi(z),(fb-mu)*Phi(z)+s*phi(z))
# ex 42.1 points (L,E)
P=[('A',1,8),('B',2,5),('C',3,4),('D',4,2),('E',6,1),('F',3,5)]
def dom(u,v): return u[1]<=v[1] and u[2]<=v[2] and (u[1],u[2])!=(v[1],v[2])
F=[p for p in P if not any(dom(q,p) for q in P)]; print('front',[p[0] for p in F])
# supported: exists w>=0 such that p minimizes w1*L+w2*E ; scan
sup=set()
for i in range(0,10001):
    w=i/10000; vals=[(w*p[1]+(1-w)*p[2],p[0]) for p in F]; m=min(v for v,_ in vals)
    for v,n in vals:
        if abs(v-m)<1e-12: sup.add(n)
print('supported',sorted(sup))
# hv with (4,6) added
def hv(P,r):
    P=sorted(P); h=0
    for i,(E,A) in enumerate(P):
        En=P[i+1][0] if i+1<len(P) else r[0]; h+=(En-E)*(r[1]-A)
    return h
F2=[(0,20),(1,16),(2,12),(3,8),(4,6),(5,4),(6,0)]
print('hv with (4,6)',hv(F2,(10,24)))
