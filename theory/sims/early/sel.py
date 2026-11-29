import numpy as np
from scipy import stats
conf=[0.98,0.97,0.95,0.94,0.92,0.90,0.88,0.85,0.83,0.80,0.78,0.75,0.72,0.70,0.66,0.62,0.58,0.55,0.52,0.50]
wrong=[0,0,0,0,0,1,0,0,0,0,1,0,0,1,0,1,0,1,1,0]
n=len(conf); print("n",n,"wrong",sum(wrong))
cum=np.cumsum(wrong)
for d in [0.3,0.2]:
  best=None
  for k in range(0,n+1):
    errs=cum[k-1] if k>0 else 0
    cost=(errs+d*(n-k))/n
    if best is None or cost<best[0]-1e-12: best=(cost,k)
  print("d",d,"best",best)
for k in range(1,n+1):
    print(k, conf[k-1], k/n, cum[k-1], round(cum[k-1]/k,4), "cost d=.3", round((cum[k-1]+0.3*(n-k))/n,4))
# AURC
print("AURC",np.mean([cum[k-1]/k for k in range(1,n+1)]))
