from math import *
from scipy import stats
import numpy as np
z=stats.norm.ppf(0.975); print("z",z)
# MSE example n=40 p=0.05
n=40;p=0.05
print("mse1",p*(1-p)/n)
m2=(n*p+1)/(n+2); b2=m2-p; v2=n*p*(1-p)/(n+2)**2
print("est2 mean",m2,"bias",b2,"var",v2,"mse",b2**2+v2)
# loglik
def ll(q,k,n): return k*log(q)+(n-k)*log(1-q)
for q in [0.025,0.05,0.1]: print("ll",q,ll(q,2,40))
# G1 log loss
print("G1 logloss nats", -(2*log(2/3)+log(1/3))/3, "bits", -(2*log2(2/3)+log2(1/3))/3)
def wald(k,n):
    ph=k/n; h=z*sqrt(ph*(1-ph)/n); return ph-h,ph+h
def wilson(k,n):
    ph=k/n; c=(ph+z*z/(2*n))/(1+z*z/n); h=z/(1+z*z/n)*sqrt(ph*(1-ph)/n+z*z/(4*n*n)); return c-h,c+h,c
def cp(k,n,a=0.05):
    lo=0 if k==0 else stats.beta.ppf(a/2,k,n-k+1)
    hi=1 if k==n else stats.beta.ppf(1-a/2,k+1,n-k)
    return lo,hi
for k,n in [(2,40),(20,400),(0,40),(0,400)]:
    print(k,n,"wald",wald(k,n),"wilson",wilson(k,n),"cp",cp(k,n))
# check CP defining equations
lo,hi=cp(2,40); print("check", 1-stats.binom.cdf(1,40,lo), stats.binom.cdf(2,40,hi))
# coverage
def cov(fn,n,p):
    s=0
    for k in range(n+1):
        r=fn(k,n); 
        if r[0]<=p<=r[1]: s+=stats.binom.pmf(k,n,p)
    return s
for n,p in [(40,0.05),(400,0.05),(40,0.1)]:
    print("coverage",n,p, cov(wald,n,p), cov(wilson,n,p), cov(cp,n,p))
# hoeffding half-width
for n in [40,400]: print("hoeff",n,sqrt(log(2/0.05)/(2*n)))
# rule of three
for n in [40,400]: print("r3",n,1-0.05**(1/n),3/n, -log(0.05)/n, "two-sided cp", 1-0.025**(1/n))
print(-log(0.05))
