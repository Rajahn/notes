from math import *
def C(n,k): return comb(n,k)
def pmf(n,p,k): return C(n,k)*p**k*(1-p)**(n-k)
def cdf(n,p,k): return sum(pmf(n,p,j) for j in range(0,k+1))
def sf(n,p,k): return 1-cdf(n,p,k-1)  # P(X>=k)
# Bayes
for base in [0.2,0.02]:
    se,sp=0.9,0.95
    num=base*se; den=num+(1-base)*(1-sp)
    print('base',base,'P(says)',den,'post',num/den, 'P(rot|says not)', base*(1-se)/(base*(1-se)+(1-base)*sp))
# two readings cond indep
b=0.2;se=0.9;sp=0.95
p1=b*se+(1-b)*(1-sp); p11=b*se*se+(1-b)*(1-sp)**2
print('P(R1)',p1,'P(R1R2)',p11,'prod',p1*p1,'P(R2|R1)',p11/p1,'post2',b*se*se/p11)
cov=p11-p1*p1; v=p1*(1-p1); print('cov',cov,'var',v,'varsum',2*v+2*cov,'indep',2*v,'corr',cov/v)
# total variance
print('tot', 0.2*0.1+0.8*0.3, 0.2*0.09+0.8*0.21, 0.2*(0.1-0.26)**2+0.8*(0.3-0.26)**2, 0.26*0.74)
# binomial examples
print('bin10,.2', pmf(10,.2,0), cdf(10,.2,2), 10*.2, 10*.2*.8)
# beta-binomial
print('marg', factorial(6)*factorial(4)/factorial(11), 0.5**10, 7/12)
print('beta(7,5) var', 7*5/(12**2*13), sqrt(7*5/(12**2*13)))
# jensen numeric
print(log(5),(log(1)+log(9))/2, sqrt(9))
# uniform cdf
print(48/72)
# CLT/wald
n=400;p=0.05;sd=sqrt(p*(1-p)/n);print('sd',sd,p-1.96*sd,p+1.96*sd)
def wald_cov(n,p,z=1.959964):
    tot=0
    for k in range(n+1):
        ph=k/n; h=z*sqrt(ph*(1-ph)/n)
        if ph-h<=p<=ph+h: tot+=pmf(n,p,k)
    return tot
for (n,p) in [(400,0.05),(20,0.05),(20,0.5),(100,0.01),(50,0.02),(1000,0.01),(100,0.5),(30,0.1)]:
    print('wald cov',n,p,round(wald_cov(n,p),4))
print('0.9^20',0.9**20, '0.95^20', 0.95**20)
# exact vs normal tail for n=400,p=.05: P(K>=28)
import math
Phi=lambda x:0.5*(1+erf(x/sqrt(2)))
mu=20; s=sqrt(400*.05*.95)
for kk in [28,30,12]:
    print('tail',kk, sf(400,.05,kk), 1-Phi((kk-0.5-mu)/s), cdf(400,.05,kk), Phi((kk+0.5-mu)/s))
# n=100 p=0.01
print('P0',pmf(100,.01,0), 'normal approx P(K<=0)',Phi((0.5-1)/sqrt(0.99)), 'P(K>=3)',sf(100,.01,3), 1-Phi((2.5-1)/sqrt(.99)))
# LLN illustration: P(|phat-0.2|>=0.05) for n=10,100,1000
for n in [10,100,1000]:
    pr=sum(pmf(n,.2,k) for k in range(n+1) if abs(k/n-0.2)>=0.05-1e-12)
    print('lln',n,pr)
