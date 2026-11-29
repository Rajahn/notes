from fractions import Fraction as F
from itertools import combinations
from scipy.stats import binom
from scipy.optimize import brentq
Y0=[0,0,1,0,1,1,1,0]; Y1=[0,0,1,1,0,0,1,0]; N=8
tau=[a-b for a,b in zip(Y1,Y0)]
def S2(v):
    m=F(sum(v),len(v)); return sum((F(x)-m)**2 for x in v)/(len(v)-1)
# ex1
T=[2,3,4,5];C=[0,1,6,7]
print("ex1 tauhat",F(sum(Y1[i] for i in T),4)-F(sum(Y0[i] for i in C),4),"ATT",F(sum(tau[i] for i in T),4),"SB",F(sum(Y0[i] for i in T),4)-F(sum(Y0[i] for i in C),4))
# ex4 n1=2
n1,n0=2,6
V=S2(Y1)/n1+S2(Y0)/n0-S2(tau)/N
ests=[]
for T in combinations(range(N),n1):
    C=[i for i in range(N) if i not in T]
    ests.append(F(sum(Y1[i] for i in T),n1)-F(sum(Y0[i] for i in C),n0))
m=sum(ests)/len(ests); var=sum((e-m)**2 for e in ests)/len(ests)
print("ex4 formula",V,float(V),"enum",len(ests),m,var,float(var), "conservative E",S2(Y1)/n1+S2(Y0)/n0, float(S2(Y1)/n1+S2(Y0)/n0))
# ex6 Rosenbaum t=30
for t in (30,):
    print("G=1 p",binom.sf(t-1,40,0.5))
    g=brentq(lambda G: binom.sf(t-1,40,G/(1+G))-0.05,1,5); print("Gamma*",g)
    for G in (1.5,1.6,1.7,2): print(G,binom.sf(t-1,40,G/(1+G)))
# ex9 DiD
A_before=0.06; A_after=0.6*0.04+0.4*0.12; A_cf=0.09
B_before=0.06; B_after=0.8*0.05+0.2*0.15
print("ex9", A_after, B_after, (A_after-A_before)-(B_after-B_before), "true",A_after-A_cf)
# ex7 IV
print("ex7 wald",(0.110-0.130)/(0.55-0.05))
