import numpy as np
from scipy.stats import norm, binom
za=norm.ppf(0.975); zb=norm.ppf(0.8)
def n_paired(q10,q01):
    psi=q10+q01; d=q10-q01
    return (za*np.sqrt(psi)+zb*np.sqrt(psi-d*d))**2/d**2
def n_unp(p1,p0):
    return (za+zb)**2*(p1*(1-p1)+p0*(1-p0))/(p1-p0)**2
# ch4 example: 400 cases b=18 (甲错丁对) c=6 -> q10=.045,q01=.015
print('ch4 paired n', n_paired(0.045,0.015), 'unpaired per group', n_unp(0.085,0.055))
# exact conditional: smallest m s.t. exact two-sided binomial test at level .05 has power>=.8 at theta=.75
def exact_power(m,theta,alpha=0.05):
    # two-sided: reject if 2*min(P(K<=k),P(K>=k))<=alpha under 1/2
    ks=np.arange(m+1)
    lo=binom.cdf(ks,m,0.5); hi=binom.sf(ks-1,m,0.5)
    p=np.minimum(1,2*np.minimum(lo,hi))
    rej=p<=alpha
    return binom.pmf(ks,m,theta)[rej].sum()
for th in [0.75]:
    for m in range(10,80):
        if exact_power(m,th)>=0.8:
            print('theta',th,'min m',m,'power',exact_power(m,th)); break
    pw=[(m,round(exact_power(m,th),3)) for m in range(20,50)]
    print(pw)
# first m such that power stays >=0.8 for all larger m up to 200
th=0.75
ok=[m for m in range(10,200) if all(exact_power(mm,th)>=0.8 for mm in range(m,200))]
print('stable m',ok[0])
# anchor set: sens 0.95 -> 0.92 ; independent errors given truth
q10=0.95*0.08; q01=0.05*0.92
print('indep: psi',q10+q01,'n',n_paired(q10,q01))
# correlated: new reader keeps most old errors
q10=0.035; q01=0.005
print('corr: psi',q10+q01,'n',n_paired(q10,q01))
print('unpaired per group', n_unp(0.95,0.92))
# ch18 data: 200 true rotten, 22 old right new wrong, 8 new right old wrong
b,c=22,8
print('ch18 diff',(c-b)/200,'p two-sided', min(1,2*binom.cdf(min(b,c),b+c,0.5)))
# power of 200 anchors under corr scenario
def approx_power_paired(n,q10,q01):
    psi=q10+q01;d=q10-q01
    return norm.cdf((np.sqrt(n)*abs(d)-za*np.sqrt(psi))/np.sqrt(psi-d*d))
print('power n=200 corr',approx_power_paired(200,0.035,0.005),'indep',approx_power_paired(200,0.076,0.046))
# simulate paired exact McNemar power at n=200 corr
rng=np.random.default_rng(2)
def sim(n,q10,q01,reps=100000):
    r=rng.multinomial(n,[q10,q01,1-q10-q01],size=reps)
    b=r[:,0];c=r[:,1];m=b+c
    p=np.minimum(1,2*binom.cdf(np.minimum(b,c),m,0.5))
    p[m==0]=1
    return np.mean(p<=0.05)
print('sim exact mcnemar n=200 corr',sim(200,0.035,0.005))
n=int(np.ceil(n_paired(0.035,0.005)));print('n',n,'sim',sim(n,0.035,0.005))
n=int(np.ceil(n_paired(0.076,0.046)));print('n',n,'sim',sim(n,0.076,0.046))
