import math
from math import comb, log, sqrt, exp
# 1. maximal inequality bound
for k in [1,5,20,100,400]:
    for n in [50,100,200,1000]:
        print("bound k=%d n=%d: %.4f"%(k,n,sqrt(log(k)/(2*n))))
# exact E[max of k iid Bin(n,p)/n] - p
def emax(k,n,p):
    pmf=[comb(n,j)*p**j*(1-p)**(n-j) for j in range(n+1)]
    cdf=[];s=0
    for q in pmf: s+=q; cdf.append(s)
    e=0
    for j in range(n+1):
        F=cdf[j]; Fm=cdf[j-1] if j>0 else 0
        e+= (j/n)*(F**k-Fm**k)
    return e
for (k,n) in [(20,50),(20,200),(100,50),(400,100),(5,50)]:
    print("exact bias k=%d n=%d p=0.8: %.4f ; sd %.4f"%(k,n,emax(k,n,0.8)-0.8, sqrt(0.16/n)))
