import numpy as np
from scipy import stats
from s1_winner import ek
def cp(k,n,a): return stats.beta.ppf(1-a,k+1,n-k)
d=0.05/3
print('ex budget nu 24/1200',cp(24,1200,d),'total',cp(120,1000,d)+cp(24,1200,d)+cp(3,400,d))
n=400;p=0.85;k=50
s=np.sqrt(p*(1-p)/n);print('ex4 sigma',s,'normal bias',s*ek(k),'bound',np.sqrt(np.log(k)/(2*n)))
print('ex7',0.1+0.8*0.10,0.1+0.8*0.13,1/0.64)
print('e2',ek(2),1/np.sqrt(np.pi))
# ex 6: solve
lam=(0.275-0.05)/(0.8-0.05);print('lam',lam)
sh=lam*0.2/(lam*0.2+(1-lam)*0.95)
# overall=(1-lam)A0+lam A1 =0.775; clean=A0+sh(A1-A0)=0.72069
A=np.array([[1-lam,lam],[1-sh,sh]]);print(np.linalg.solve(A,[0.775,0.7206896551724138]))
