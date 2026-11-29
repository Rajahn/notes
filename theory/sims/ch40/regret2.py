import numpy as np, math, sys
rng=np.random.default_rng(10)
mu=np.array([0.90,0.80,0.75,0.70,0.60]); K=5; R=20000
for T in [300,1000,3000]:
    n=T//K; S=rng.binomial(n,mu,size=(R,K))+rng.random((R,K))*1e-6
    eu=np.mean(np.argmax(S,1)!=0); reg_u=T*mu[0]-n*mu.sum()
    S=np.zeros((R,K)); F=np.zeros((R,K)); got=np.zeros(R)
    for t in range(T):
        th=rng.beta(S+1,F+1); a=np.argmax(th,1)
        x=rng.random(R)<mu[a]
        S[np.arange(R),a]+=x; F[np.arange(R),a]+=~x; got+=mu[a]
    N=S+F; emp=np.argmax((S+1)/(N+2)+rng.random((R,K))*1e-9,1)
    print("T",T,"uniform err",round(eu,4),"regret",round(reg_u,1),"| TS regret",round((T*mu[0]-got).mean(),1),"err(post mean best)",round(np.mean(emp!=0),4),"mean pulls",N.mean(0).round(1))
