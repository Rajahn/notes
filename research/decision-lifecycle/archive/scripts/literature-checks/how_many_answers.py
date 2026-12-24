from math import comb, log
# one-sided 95% Clopper-Pearson lower bound > target
def lower_ok(n,k,t,alpha=0.05):
    # k errors out of n; H0: precision<=t ; p-value = P(errors<=k | err prob=1-t)
    q=1-t
    return sum(comb(n,i)*q**i*(1-q)**(n-i) for i in range(k+1))<=alpha
for t in (20/21,0.95,2/3,0.9):
    out=[]
    for k in range(0,6):
        n=k+1
        while not lower_ok(n,k,t): n+=1
        out.append(n)
    print('target',round(t,4),'min n for k errors 0..5',out)
# conj: P(fact true | verdict not M) with K indep facts equal prior
pi=.29
for K in (2,3,4,5,6,8):
    p=pi**(1/K)
    print(K,'prior',round(p,3),'P(false|notM)',round((1-p)/(1-pi),3),'P(true|notM)',round(1-(1-p)/(1-pi),3), 'P(only this one false|notM)',round((1-p)*p**(K-1)/(1-pi),3))
# p_flip
from math import sqrt
for r in (.26,.27,.28,.29): print(r, round((1-sqrt(1-2*r))/2,4))
# perfect system measured against 3-expert majority = sensitivity of the majority
print(185/210,176/210,185/195,176/207)
