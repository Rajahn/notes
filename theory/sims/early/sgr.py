import numpy as np
from scipy import stats
from scipy.optimize import brentq
N=2000
rows=[(0.95,800,8),(0.90,1100,22),(0.85,1350,41),(0.80,1550,62),(0.75,1720,95),(0.70,1850,130)]
m=len(rows); delta=0.05; dp=delta/m
print("ln(m/delta)",np.log(m/delta))
def cp_upper(k,n,d):
    # largest p with P(Bin(n,p)<=k) >= d  == beta.ppf(1-d,k+1,n-k)
    return stats.beta.ppf(1-d,k+1,n-k)
for th,nj,kj in rows:
    hoef=kj/nj+np.sqrt(np.log(m/delta)/(2*nj))
    cp=cp_upper(kj,nj,dp)
    # check definition
    chk=stats.binom.cdf(kj,nj,cp)
    print(th,nj,nj/N,kj,round(kj/nj,4),"Hoef",round(hoef,4),"CP",round(cp,4),"chk",round(chk,5), "CP single", round(cp_upper(kj,nj,delta),4))
