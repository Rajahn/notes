import numpy as np, math
from scipy.stats import binom, norm
rng=np.random.default_rng(11)
print("== peeking z-test, two-sided 0.05, look after every obs from n=1")
z=norm.ppf(0.975)
for N in [10,100,1000,10000]:
    R=20000 if N<=1000 else 4000
    hit=np.zeros(R,bool); S=np.zeros(R)
    for n in range(1,N+1):
        S+=rng.standard_normal(R); hit|=np.abs(S)/math.sqrt(n)>z
    print(N, hit.mean())
print("== ch21 example: certify d<=0.01 with exact CP, peek every query up to 3000, true d=0.012")
d0=0.01; delta=0.05; N=3000
kth=[]
for n in range(1,N+1):
    # pass iff P(Bin(n,d0)<=K) < delta  (CP upper bound < d0)
    k=-1
    while binom.cdf(k+1,n,d0)<delta: k+=1
    kth.append(k)
def peek_pass(d, kth, N):
    dist=np.zeros(N+2); dist[0]=1.0; passed=0.0
    for n in range(1,N+1):
        new=np.zeros_like(dist); new[:-1]+=dist[:-1]*(1-d); new[1:]+=dist[:-1]*d
        k=kth[n-1]
        if k>=0: passed+=new[:k+1].sum(); new[:k+1]=0
        dist=new
    return passed
print("peek pass", peek_pass(0.012,kth,N), "fixed at 3000", binom.cdf(kth[-1],N,0.012), "kth3000",kth[-1])
print("== test martingale H0: d>=0.01, alt d1, pass when L>=1/delta")
def tm_thresh(d1,N):
    a=math.log((1-d1)/(1-d0)); b=math.log(d0/d1)
    return [math.floor((n*a-math.log(1/delta))/(a+b)+1e-12) for n in range(1,N+1)], a
def pass_curve(d,kth,N):
    dist=np.zeros(N+2); dist[0]=1.0; passed=0.0; curve=[]
    for n in range(1,N+1):
        new=np.zeros_like(dist); new[:-1]+=dist[:-1]*(1-d); new[1:]+=dist[:-1]*d
        k=kth[n-1]
        if k>=0: passed+=new[:k+1].sum(); new[:k+1]=0
        dist=new; curve.append(passed)
    return np.array(curve)
for d1 in [0.002,0.004,0.005]:
    N2=20000
    th,a=tm_thresh(d1,N2)
    print("d1",d1,"zero-error pass n",math.ceil(math.log(20)/a))
    for d in [0.012,0.01,0.005,0.002,0.0]:
        cu=pass_curve(d,th,N2)
        med=np.argmax(cu>=0.5)+1 if cu[-1]>=0.5 else None
        n80=np.argmax(cu>=0.8)+1 if cu[-1]>=0.8 else None
        print("  true d",d,"P(pass by 3000)",round(cu[2999],4),"by 20000",round(cu[-1],4),"median stop",med,"80% by",n80)
# fixed-n design from ch21 table for d=0.005,U=0.01: 2185 ; check zero error 299
