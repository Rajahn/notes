import numpy as np
from scipy import stats, optimize
from sim import joint
N=stats.norm; z=N.ppf(0.975)
for eps in [0,0.05,0.15]:
    a=joint(0,eps); b=joint(1,eps)
    tv=0.5*(np.abs(a[0]-b[0]).sum()+np.abs(a[1]-b[1]).sum()); print('TV eps',eps,tv, 'L n=200', 2*3*201*tv)
print('spacing', 2*0.01/(2*3*201*0.4))
# ex4
for s in [1,0.5]:
    a=z-1/s; p=1-N.cdf(a); m=1+s*N.pdf(a)/p; print('ex4 s',s,'a',a,'power',p,'ratio',N.pdf(a)/p,'E',m)
# ex5
for sd in [np.sqrt(0.0005), np.sqrt(0.005)]: print('ex5', sd, (z*sd/0.002)**2)
# ex6
f=lambda r:(2.28-z/np.sqrt(r))/np.sqrt(1+1/r)-N.ppf(0.9)
r=optimize.brentq(f,1,1e6); print('ex6 r',r, N.ppf(0.9))
for rr in [10,20,30]: print(rr, N.cdf((2.28-z/np.sqrt(rr))/np.sqrt(1+1/rr)))
print('limit', N.cdf(2.28), 1-N.cdf(2.28))
# ex3 check
v={'':0,'C':0.02,'H':0.05,'CH':0.09}
print('48.1 phi/(1-Phi) at 1.127', N.pdf(1.127)/(1-N.cdf(1.127)))
# confusion noise
print('noise sd 6 cells', np.sqrt(6*2*2**2), np.sqrt(6*8)/1500)
