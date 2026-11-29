from itertools import combinations
from fractions import Fraction as F
import math
# 35.1 before/after
before = 0.9*0.05+0.1*0.15
after = 0.6*0.04+0.4*0.12
cf = 0.6*0.05+0.4*0.15
print("before",before,"after",after,"old in month2",cf,"effect",after-cf)
# B region old rule both months same mix shift
print("DiD", (after-before)-(cf-before))

# 8-unit god table
Y0=[0,0,1,0,1,1,1,0]; Y1=[0,0,1,1,0,0,1,0]
N=8; tau=[y1-y0 for y0,y1 in zip(Y0,Y1)]
ATE=F(sum(tau),N); print("tau",tau,"ATE",ATE)
def S2(v):
    m=F(sum(v),len(v)); return sum((F(x)-m)**2 for x in v)/(len(v)-1)
S1,S0,St=S2(Y1),S2(Y0),S2(tau)
print("S1^2",S1,float(S1),"S0^2",S0,float(S0),"Stau^2",St,float(St))
n1=4;n0=4
V=S1/n1+S0/n0-St/N; print("Neyman var",V,float(V))
ests=[];vhat=[]
for T in combinations(range(N),n1):
    C=[i for i in range(N) if i not in T]
    y1=[Y1[i] for i in T]; y0=[Y0[i] for i in C]
    e=F(sum(y1),n1)-F(sum(y0),n0); ests.append(e)
    vhat.append(S2(y1)/n1+S2(y0)/n0)
m=sum(ests)/len(ests); var=sum((e-m)**2 for e in ests)/len(ests)
print("n assignments",len(ests),"mean",m,"var",var,float(var),"E vhat",sum(vhat)/len(vhat),float(sum(vhat)/len(vhat)))
print("bound check", V+St/N)
from collections import Counter
print(sorted(Counter(ests).items()))
# selection example treated = {1,2,4,8}
T=[0,1,3,7];C=[2,4,5,6]
naive=F(sum(Y1[i] for i in T),4)-F(sum(Y0[i] for i in C),4)
att=F(sum(tau[i] for i in T),4)
sb=F(sum(Y0[i] for i in T),4)-F(sum(Y0[i] for i in C),4)
print("naive",naive,"ATT",att,"selbias",sb)
