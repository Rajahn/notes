from math import *
def pmf(n,p,k): return comb(n,k)*p**k*(1-p)**(n-k)
def cdf(n,p,k): return sum(pmf(n,p,j) for j in range(0,k+1)) if k>=0 else 0.0
def bisect(f,lo,hi,it=200):
    # f(lo)>0>f(hi) or opposite; find root
    flo=f(lo)
    for _ in range(it):
        mid=(lo+hi)/2
        if (f(mid)>0)==(flo>0): lo=mid
        else: hi=mid
    return (lo+hi)/2
n=400;k=20;ph=k/n
def cp(n,k,a):
    # two-sided with a/2 each tail
    lo=0 if k==0 else bisect(lambda p: (1-cdf(n,p,k-1))-a/2, 1e-12, ph)
    hi=1 if k==n else bisect(lambda p: cdf(n,p,k)-a/2, ph, 1-1e-12)
    return lo,hi
print('CP95',cp(n,k,0.05))
print('CP one-sided upper 95', bisect(lambda p: cdf(n,p,k)-0.05, ph, 0.999))
h2=sqrt(log(2/0.05)/(2*n)); h1=sqrt(log(1/0.05)/(2*n))
print('hoef two',h2,ph-h2,ph+h2,'one',h1,ph+h1)
sd=sqrt(ph*(1-ph)/n); print('wald',ph-1.96*sd,ph+1.96*sd, 'one-sided', ph+1.645*sd)
def kl(a,b): return a*log(a/b)+(1-a)*log((1-a)/(1-b))
klhi=bisect(lambda p: n*kl(ph,p)-log(2/0.05), ph, 0.999); kllo=bisect(lambda p: n*kl(ph,p)-log(2/0.05), 1e-9, ph)
print('KL',kllo,klhi)
# Bernstein inverted, upper: p - ph = eps, var p(1-p), M=p (lower tail of phat)
f=lambda p: n*(p-ph)**2/(2*(p*(1-p)+p*(p-ph)/3)) - log(2/0.05)
bu=bisect(f, ph, 0.999)
# lower limit: p<ph, upper tail of phat: eps=ph-p, M=1-p
g=lambda p: n*(ph-p)**2/(2*(p*(1-p)+(1-p)*(ph-p)/3)) - log(2/0.05)
bl=bisect(g, 1e-9, ph)
print('Bern inverted',bl,bu)
# Check: k=0 n=20 CP upper
print('k=0 n=20 CP', cp(20,0,0.05), 'rule of three-ish', 1-0.025**(1/20), 3/20)
# Wald for n=20,k=1
ph2=1/20; s=sqrt(ph2*(1-ph2)/20); print('wald n20 k1', ph2-1.96*s, ph2+1.96*s, 'CP', cp(20,1,0.05))
