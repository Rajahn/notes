import numpy as np, math
from scipy.stats import binom
rng=np.random.default_rng(12)
d0=0.01; delta=0.05
def fixed_n80(d):
    for n in range(50,20000):
        k=int(binom.ppf(delta,n,d0))  # candidate
        # pass iff cdf(K;n,d0)<delta : largest k with cdf<delta
        while k>=0 and binom.cdf(k,n,d0)>=delta: k-=1
        while binom.cdf(k+1,n,d0)<delta: k+=1
        if k>=0 and binom.cdf(k,n,d)>=0.8: return n
print("fixed n with 80% pass, d=0.002:",fixed_n80(0.002),"d=0.005:",fixed_n80(0.005), "d=0:",fixed_n80(0.0))
print("== SPRT p0=0.8 vs p1=0.9, alpha=beta=0.05")
p0,p1,al,be=0.8,0.9,0.05,0.05
A=(1-be)/al; B=be/(1-al)
u=math.log(p1/p0); v=math.log((1-p1)/(1-p0))
def sprt(p,R=20000):
    N=np.zeros(R,int); acc1=np.zeros(R,bool); L=np.zeros(R); done=np.zeros(R,bool); n=0
    while not done.all():
        n+=1; x=rng.random(R)<p
        L=np.where(done,L,L+np.where(x,u,v))
        up=(~done)&(L>=math.log(A)); lo=(~done)&(L<=math.log(B))
        acc1|=up; N[up|lo]=n; done|=up|lo
    return N.mean(), np.median(N), np.percentile(N,90), acc1.mean()
for p in [0.8,0.85,0.9,0.95]:
    print(p, sprt(p))
# Wald approx E1[N]
e1=p1*u+(1-p1)*v; e0=p0*u+(1-p0)*v
print("Wald approx E1N",((1-be)*math.log(A)+be*math.log(B))/e1,"E0N",(al*math.log(A)+(1-al)*math.log(B))/e0)
# fixed n: smallest n with c s.t. P0(X>=c)<=al and P1(X<c)<=be
for n in range(10,1000):
    c=int(binom.isf(al,n,p0))+1
    while binom.sf(c-1,n,p0)>al: c+=1
    while c-1>=0 and binom.sf(c-2,n,p0)<=al: c-=1
    if binom.cdf(c-1,n,p1)<=be: print("fixed n",n,"c",c,"size",binom.sf(c-1,n,p0),"beta",binom.cdf(c-1,n,p1)); break
print("== confidence sequence radii for [0,1] means, alpha=0.05")
al=0.05
def hoef(n): return math.sqrt(math.log(2/al)/(2*n))
def ub(n):
    an=6*al/(math.pi**2*n*n); return math.sqrt(math.log(2/an)/(2*n))
def mix(n,rho):
    V=n/4; return math.sqrt((V+rho)*math.log((V+rho)/(rho*al*al)))/n
# choose rho to minimise radius at n0=1000
from scipy.optimize import minimize_scalar
r=minimize_scalar(lambda lr: mix(1000,math.exp(lr)),bounds=(-5,10),method='bounded'); rho=math.exp(r.x)
print("rho*",rho)
for n in [10,100,1000,10000,100000]:
    print(n, round(hoef(n),4), round(ub(n),4), round(mix(n,rho),4), "ratio mix/hoef",round(mix(n,rho)/hoef(n),2))
