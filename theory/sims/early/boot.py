from scipy import stats
import numpy as np
def boot(k,n):
    ph=k/n
    lo=stats.binom.ppf(0.025,n,ph)/n; hi=stats.binom.ppf(0.975,n,ph)/n
    return lo,hi
print(boot(2,40),boot(20,400),boot(0,40))
def cov(n,p):
    return sum(stats.binom.pmf(k,n,p) for k in range(n+1) if boot(k,n)[0]<=p<=boot(k,n)[1])
for n,p in [(40,0.05),(400,0.05),(40,0.02),(40,0.01)]:
    print(n,p,cov(n,p))
# simulate actual resampling to check 
rng=np.random.default_rng(0)
x=np.array([1,1]+[0]*38)
bs=[rng.choice(x,40).mean() for _ in range(20000)]
print(np.percentile(bs,[2.5,97.5]))
