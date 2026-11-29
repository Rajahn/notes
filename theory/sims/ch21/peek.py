import numpy as np
from scipy import stats
U=0.01; n_max=3000
# threshold kmax(n): largest k with CP upper <=U
ks=np.arange(0,60)
kmax=np.full(n_max+1,-1)
for n in range(1,n_max+1):
    kk=ks[ks<n]; up=stats.beta.ppf(0.95,kk+1,n-kk); ok=kk[up<=U]; kmax[n]=ok.max() if len(ok) else -1
for d in [0.01,0.012,0.015]:
    # exact DP over k: probability of ever having k_n <= kmax[n]
    # state: distribution over k for paths not yet certified
    dist=np.zeros(200); dist[0]=1.0; cert=0.0
    for n in range(1,n_max+1):
        new=np.zeros_like(dist); new[1:]+=dist[:-1]*d; new+=dist*(1-d); dist=new
        km=kmax[n]
        if km>=0:
            cert+=dist[:km+1].sum(); dist[:km+1]=0
    single=stats.binom.cdf(kmax[n_max],n_max,d) if kmax[n_max]>=0 else 0
    print(d,'ever certify',round(cert,4),'single look at 3000',round(single,6))
