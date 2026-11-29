"""Fixed budget: successive halving vs uniform; H1,H2; Karnin bound; Hyperband brackets."""
import numpy as np, math
rng=np.random.default_rng(7)
mu=np.array([0.90,0.85,0.80,0.80,0.75,0.70,0.65,0.60]); K=len(mu)
g=mu[0]-mu; g[0]=g[1]; gs=np.sort(g)
H1=np.sum(gs**-2.); H2=max((i+1)*gs[i]**-2. for i in range(K))
lb=0.5+sum(1/i for i in range(2,K+1))
print("H1",H1,"H2",H2,"argmax i",np.argmax([(i+1)*gs[i]**-2. for i in range(K)])+1, "H1/H2",H1/H2,"sum 1/i",sum(1/i for i in range(1,K+1)))
lg=int(math.log2(K))
for T in [800,2000,4000,8000,20000,40000]:
    bound=3*lg*math.exp(-T/(8*H2*lg))
    R=20000
    # uniform
    n=T//K
    S=rng.binomial(n,mu,size=(R,K)).astype(float)+rng.random((R,K))*1e-6
    eu=np.mean(np.argmax(S,1)!=0)
    # SH, fresh samples each round
    err=0
    alive=np.tile(np.arange(K),(R,1))
    for r in range(lg):
        k=alive.shape[1]; t=T//(k*lg)
        S=rng.binomial(t,mu[alive]).astype(float)+rng.random(alive.shape)*1e-6
        idx=np.argsort(-S,1)[:,:k//2]
        alive=np.take_along_axis(alive,idx,1)
    esh=np.mean(alive[:,0]!=0)
    # SH reusing samples (cumulative)
    alive=np.tile(np.arange(K),(R,1)); cum=np.zeros((R,K)); cnt=np.zeros((R,K))
    for r in range(lg):
        k=alive.shape[1]; t=T//(k*lg)
        add=rng.binomial(t,mu[alive]).astype(float)
        np.put_along_axis(cum,alive,np.take_along_axis(cum,alive,1)+add,1)
        np.put_along_axis(cnt,alive,np.take_along_axis(cnt,alive,1)+t,1)
        sc=np.take_along_axis(cum,alive,1)/np.take_along_axis(cnt,alive,1)+rng.random(alive.shape)*1e-6
        idx=np.argsort(-sc,1)[:,:k//2]; alive=np.take_along_axis(alive,idx,1)
    eshr=np.mean(alive[:,0]!=0)
    print(T,"bound",round(bound,4),"uniform err",eu,"SH fresh err",esh,"SH reuse err",eshr)
# Hyperband brackets R=81 eta=3
R=81; eta=3; smax=int(round(math.log(R)/math.log(eta)))
B=(smax+1)*R
for s in range(smax,-1,-1):
    n=int(math.ceil(B/R*eta**s/(s+1))); r=R*eta**(-s)
    row=[]
    for i in range(s+1):
        ni=int(n*eta**(-i)); ri=r*eta**i; row.append((ni,ri))
    print("s",s,row, "total",sum(a*b for a,b in row))
