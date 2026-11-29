import numpy as np, math
from scipy.stats import binom
rng=np.random.default_rng(9)
mu=np.array([0.90,0.80,0.75,0.70,0.60]); K=5; T=500; R=20000
# uniform
n=T//K; S=rng.binomial(n,mu,size=(R,K))+rng.random((R,K))*1e-6
eu=np.mean(np.argmax(S,1)!=0); reg_u=T*mu[0]-n*mu.sum()
# UCB1: index mean + sqrt(2 ln t / n)
S=np.zeros((R,K)); N=np.zeros((R,K)); got=np.zeros(R)
for t in range(1,T+1):
    if t<=K: a=np.full(R,t-1)
    else:
        idx=S/N+np.sqrt(2*math.log(t)/N); a=np.argmax(idx,1)
    x=rng.random(R)<mu[a]
    S[np.arange(R),a]+=x; N[np.arange(R),a]+=1; got+=mu[a]
reg=(T*mu[0]-got).mean()
emp=np.argmax(S/N+rng.random((R,K))*1e-9,1); most=np.argmax(N+rng.random((R,K))*1e-9,1)
print("T",T,"uniform err",eu,"regret",reg_u,"| UCB1 regret",reg,"err(emp best)",np.mean(emp!=0),"err(most pulled)",np.mean(most!=0),"mean pulls",N.mean(0).round(1))
d0=0.01;delta=0.05
def passp(n,d):
    k=-1
    while binom.cdf(k+1,n,d0)<delta: k+=1
    return binom.cdf(k,n,d) if k>=0 else 0.0
for d in [0.002,0.005]:
    ps=[passp(n,d) for n in range(1,4000)]
    last_bad=max(i for i,p in enumerate(ps) if p<0.8)+2
    print("d",d,"from-n-on 80%:",last_bad)
