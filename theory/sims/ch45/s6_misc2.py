import numpy as np
from scipy import stats
print('--- selective gaming')
w=np.array([0.2,0.5,0.3]);a=np.array([0.995,0.95,0.6]);d=0.3
for name,C in [('A',[0,1,2]),('B',[0,1]),('C',[0])]:
    cov=w[C].sum();sel=(w[C]*a[C]).sum()/cov
    cost=(w[C]*(1-a[C])).sum()+(1-cov)*d
    print(name,round(cov,3),round(sel,4),round(cost,4))
print('--- noisy eval flip')
ps=0.2;pS=0.5;fl=0.7;acc=0.9
nu=ps*pS*fl
T_true=acc; T_obs=(1-nu)*acc+nu*(1-acc)
M_true=(1-ps*pS)*acc; M_obs=ps*pS*fl+(1-ps*pS)*acc
print('nu',nu,'T',T_true,T_obs,'M',M_true,M_obs,'ceiling',1-nu)
print('--- drift McNemar')
b,c=14,18
p=2*stats.binom.cdf(min(b,c),b+c,0.5); print('sign test p',p)
print('--- error budget')
delta=0.05;n=1000;k=120
def cp_upper(k,n,a): return 1.0 if k==n else stats.beta.ppf(1-a,k+1,n-k)
e_h=np.sqrt(np.log(3/delta)/(2*n)); print('hoeffding margin',e_h,'CP upper',cp_upper(k,n,delta/3))
print('nu upper',cp_upper(6,300,delta/3),'d upper',cp_upper(3,400,delta/3))
tot=cp_upper(k,n,delta/3)+cp_upper(6,300,delta/3)+cp_upper(3,400,delta/3); print('total CP',tot, 'with hoeffding', k/n+e_h+cp_upper(6,300,delta/3)+cp_upper(3,400,delta/3))
print('--- collapse')
n=20;t=50
print(((n-1)/n)**t)
rng=np.random.default_rng(5);R=20000
mu=np.zeros(R);s2=np.ones(R);s2u=np.ones(R);muu=np.zeros(R)
for g in range(t):
    x=rng.normal(mu[:,None],np.sqrt(s2)[:,None],(R,n));mu=x.mean(1);s2=x.var(1)
    y=rng.normal(muu[:,None],np.sqrt(s2u)[:,None],(R,n));muu=y.mean(1);s2u=y.var(1,ddof=1)
print('mle mean',s2.mean(),'median',np.median(s2),'unbiased mean',s2u.mean(),'median',np.median(s2u))
print('E ln chi2/(n-1)', np.mean(np.log(rng.chisquare(n-1,10**6)/(n-1))))
