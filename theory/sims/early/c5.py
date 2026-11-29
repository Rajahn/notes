import numpy as np
from math import *
from scipy import stats
rng=np.random.default_rng(3)
y=np.zeros(1000,int); y[:60]=1; cnt=0; mx=[]
for t in range(20000):
    f=rng.permutation(1000)%10
    c=np.bincount(f[y==1],minlength=10); cnt+= (c.min()<=2); mx.append((c.min(),c.max()))
print('P some fold<=2',cnt/20000, np.mean([a for a,b in mx]), np.mean([b for a,b in mx]))
# exercise group size 2
N,T=1800,360; p=(N-T)/(N-1); print('pair sibling in train',p, p*0.97+(1-p)*0.78)
# exercise McNemar b=9 c=2
b,c=9,2; print('p',2*stats.binom.cdf(2,11,0.5))
m=400; d=(b-c)/m; se=sqrt(((b+c)/m-d*d)/m); print(d,se,d-1.96*se,d+1.96*se)
# exercise test size p=0.05 eps=0.01
print(1.959964**2*0.05*0.95/0.0001)
# sel k=50 m=400
print(sqrt(log(50/0.05)/800))
# LLM feature
print(45/300,34/300)
# protocol: 2000 cases 800 groups
print(sqrt(log(12/0.05)/800))
