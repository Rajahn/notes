from math import *
Phi=lambda x:0.5*(1+erf(x/sqrt(2)))
print('normal 1,2,3 sd', 2*Phi(1)-1, 2*Phi(2)-1, 2*Phi(3)-1, 'tail2',1-Phi(2), exp(-2), 'tail3',1-Phi(3),exp(-4.5))
# optimal subgaussian proxy for Bernoulli p
for p in [0.5,0.1,0.01]:
    best=0
    for i in range(1,200000):
        lam=(i-100000)/2000.0
        if lam==0: continue
        v=2*log((1-p)*exp(-lam*p)+p*exp(lam*(1-p)))/lam**2
        best=max(best,v)
    form=0.25 if p==0.5 else (1-2*p)/(2*log((1-p)/p))
    print(p,'numeric',best,'formula',form,'var',p*(1-p))
# union bound numbers
L=log(81000/0.05); n=1000; print('L',L,'hoef',sqrt(L/(2*n)),'bern',sqrt(2*0.0099*L/n)+2*0.99*L/(3*n))
# Berry-Esseen ratio
for p in [0.5,0.05,0.01]:
    r=(p**2+(1-p)**2)/sqrt(p*(1-p)); print('BE ratio',p,r)
# skewness
for n,p in [(400,.05),(20,.05),(100,.01)]:
    print('skew',n,p,(1-2*p)/sqrt(n*p*(1-p)))
# E[XY] counterexample
print('dirichlet var', 3*3/(36*7))
# linearity example: expected 'says rot' count among 100 cases
print(100*0.22)
# Markov/Chebyshev quick: Markov on count of errors? 
