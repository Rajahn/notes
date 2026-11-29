import numpy as np, math
from math import erf, sqrt, exp, pi
X=np.array([0.1,0.5,0.9]); y=np.array([0.30,0.22,0.26])
m0=0.26; s2=0.05**2; ell=0.2; noise=0.0
def k(a,b): return s2*np.exp(-(a[:,None]-b[None,:])**2/(2*ell**2))
K=k(X,X)+noise*np.eye(3)
Kinv=np.linalg.inv(K)
alpha=Kinv@(y-m0)
print('K',K); print('alpha',alpha)
def post(x):
    kx=k(np.array([x]),X)[0]
    mu=m0+kx@alpha
    var=s2-kx@Kinv@kx
    return mu, sqrt(max(var,0))
Phi=lambda z:0.5*(1+erf(z/sqrt(2))); phi=lambda z:exp(-z*z/2)/sqrt(2*pi)
fb=0.22
def EI(x):
    mu,s=post(x)
    if s<1e-12: return max(fb-mu,0)
    z=(fb-mu)/s
    return (fb-mu)*Phi(z)+s*phi(z)
for x in [0.0,0.2,0.3,0.4,0.5,0.6,0.7,1.0]:
    mu,s=post(x); print(x,round(mu,4),round(s,4),'EI',round(EI(x),5),'LCB',round(mu-2*s,4))
g=np.linspace(0,1,1001); e=[EI(x) for x in g]; i=int(np.argmax(e)); print('argmax EI',g[i],e[i],post(g[i]))
# exploitation vs exploration: pure mean min
mm=[post(x)[0] for x in g]; j=int(np.argmin(mm)); print('argmin mu',g[j],mm[j])
# check EI formula by MC at x=0.4
rng=np.random.default_rng(0); mu,s=post(0.4); Y=rng.normal(mu,s,10**6); print('MC EI 0.4',np.maximum(fb-Y,0).mean(),EI(0.4))
