import math, numpy as np
from scipy import stats
eps,delta=0.01,0.05
n=math.log(2/delta)/eps; print('passive n',n, math.ceil(n))
m=math.ceil(n); print('binary queries', math.ceil(math.log2(m+1)), math.log2(m+1))
for e in [0.1,0.01,0.001]:
    m=math.ceil(math.log(2/delta)/e); print(e,m,math.ceil(math.log2(m+1)))
# lower bound info: log2(1/(2eps))
print('lb', math.log2(1/(2*eps)))
# CAL on thresholds with uniform stream, m=369
rng=np.random.default_rng(0)
qs=[]
for rep in range(20000):
    x=rng.random(369); th=0.5
    lo,hi=-1,2; q=0
    for v in x:
        if lo<v<hi:
            q+=1
            if v<=th: lo=v
            else: hi=v
    qs.append(q)
print('CAL mean queries',np.mean(qs),np.median(qs), 2*sum(1/t for t in range(1,370)))
