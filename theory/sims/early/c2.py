from math import *
import numpy as np
from scipy import stats
# learning-curve bias e(n')=0.12+1.5/sqrt(n')
n=500
for k in [2,5,10,500]:
    nt=n*(k-1)/k; print(k, nt, 0.12+1.5/sqrt(nt))
print('full',0.12+1.5/sqrt(500))
# LOO majority pathology
y=np.array([1]*50+[0]*50); errs=0
for i in range(100):
    tr=np.delete(y,i); pred=1 if tr.mean()>0.5 else 0 if tr.mean()<0.5 else None
    errs+= pred!=y[i]
print('LOO err',errs/100)
# CV variance decomposition
n,k=500,10; m=n//k; s2=0.16; om=0.002; ga=0.001
V=s2/n+(m-1)/n*om+(n-m)/n*ga
print('V',V,sqrt(V),'naive iid sd',sqrt(s2/n),'naive E',V-ga,sqrt(V-ga), 'gamma/s2',ga/s2, 'omega/s2',om/s2)
# check by simulation: build covariance matrix
idx=np.repeat(np.arange(k),m)
same=idx[:,None]==idx[None,:]
Sig=np.where(same,om,ga); np.fill_diagonal(Sig,s2)
mu=0.2
L=np.linalg.cholesky(Sig)
rng=np.random.default_rng(1)
Z=rng.standard_normal((40000,n))@L.T+mu
mh=Z.mean(1); print('sim Var',mh.var())
fold=Z.reshape(-1,k,m).mean(2)
naive=fold.var(axis=1,ddof=1)/k
print('sim naive',naive.mean())
# n -> large with gamma fixed
for nn in [500,5000,50000]:
    mm=nn//10; print(nn, sqrt(s2/nn+(mm-1)/nn*om+(nn-mm)/nn*ga))
