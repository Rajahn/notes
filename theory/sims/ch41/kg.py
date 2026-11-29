import numpy as np
from scipy.stats import norm
mu=np.array([0.80,0.78,0.70]); sd=np.array([0.02,0.04,0.08]); se=0.05
def kg(mu,sd,se):
    out=[]
    for i in range(len(mu)):
        st=sd[i]**2/np.sqrt(sd[i]**2+se**2)
        c=max(np.delete(mu,i))
        z=-abs(mu[i]-c)/st
        f=z*norm.cdf(z)+norm.pdf(z)
        out.append((st,z,f,st*f))
    return out
for r in kg(mu,sd,se): print([round(x,5) for x in r])
# Monte Carlo check
rng=np.random.default_rng(0)
for i in range(3):
    st=sd[i]**2/np.sqrt(sd[i]**2+se**2)
    Z=rng.standard_normal(2_000_000)
    m2=np.tile(mu,(len(Z),1)); m2[:,i]=mu[i]+st*Z
    print(i, m2.max(1).mean()-mu.max())
