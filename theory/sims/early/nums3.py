import math
from scipy import stats
L2=math.log(2)
def marg(b,k,n,d=0.05): return math.sqrt((b*L2+math.log(2*k/d))/(2*n))
Phi=stats.norm.cdf
for n,k in [(1000,100),(1000,1000),(1000,2000),(100000,1000),(100000,10**4),(100000,10**5),(100000,10**6)]:
    print(n,k,"Phi",Phi(math.sqrt(k/(math.pi*n))))
print("ex5.4",marg(50,50,2000),math.sqrt(math.log(2*50/0.05)/4000), math.log(2000))
print("ex5.5 one-sided",stats.norm.sf(2.5),stats.norm.sf(2.5)/stats.norm.sf(1.645),"two-sided",2*stats.norm.sf(2.5),2*stats.norm.sf(2.5)/(2*stats.norm.sf(1.96)))
print("ex5.7",21*(1+math.log2(501)))
# budget: n=5000 eps=0.05
for n in [1000,5000,10000]:
    for k in [100]:
        tot=2*n*0.05**2; print(n,"2n eps^2",tot,"minus ln(2k/d)",tot-math.log(2*k/0.05),"bits",(tot-math.log(2*k/0.05))/L2,"rounds of log2 6",(tot-math.log(2*k/0.05))/L2/math.log2(6))
print("ladder k=1e6 n=1e5 eta .02", 0.02+marg(51*(1+math.log2(10**6+1)),10**6,100000))
print(math.log(2*1000/0.05), math.log2(1001), math.log2(100001))
print("sel crit one-sided", stats.norm.isf(0.05*0.05))
# laplace: n=1000 gamma=0.1 scale 0.01; prob |Lap|>0.03
print("Pr|Lap(0.01)|>0.03",math.exp(-3))
# Laplace k queries basic composition: total gamma
print("e^0.5",math.exp(0.5),"e^1", math.exp(1))
