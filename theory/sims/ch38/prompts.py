import numpy as np
from scipy.stats import binom
rng=np.random.default_rng(1)
n,m,R=300,12,4000
def mcn(b,c):
    N=b+c
    if N==0: return 1.0
    return min(1,2*binom.cdf(min(b,c),N,0.5))
anyraw=0;anyb=0
for r in range(R):
    hard=rng.random(n)<0.2          # 20% hard cases
    perr=np.where(hard,0.45,0.05)   # every prompt equally good: same error prob per case
    base=rng.random(n)<perr
    ps=[]
    for j in range(m):
        e=rng.random(n)<perr
        b=np.sum(base&~e); c=np.sum(~base&e)
        ps.append(mcn(b,c))
    ps=np.array(ps); anyraw+= (ps<=0.05).any(); anyb+=(ps<=0.05/m).any()
print('Pr(any p<=.05)',anyraw/R,'bonf',anyb/R)
