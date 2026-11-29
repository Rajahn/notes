import numpy as np
from scipy import stats
def kmax(n,U,a=0.05):
    ks=np.arange(0,int(n*U)+3); ks=ks[ks<n]
    up=stats.beta.ppf(1-a,ks+1,n-ks)
    ok=ks[up<=U]; return ok.max() if len(ok) else -1
def power(d,U,n):
    k=kmax(n,U); return 0.0 if k<0 else stats.binom.cdf(k,n,d)
for d,U in [(0.005,0.01),(0.01,0.02),(0.02,0.03),(0.05,0.07)]:
    ns=np.arange(50,4000); pw=np.array([power(d,U,n) for n in ns])
    first=ns[np.argmax(pw>=0.8)]
    bad=ns[pw<0.8]; stable=bad.max()+1
    print(d,U,'first',first,'stable',stable)
