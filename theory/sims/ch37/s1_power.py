import numpy as np
from scipy.stats import norm, binom
za=norm.ppf(0.975); zb=norm.ppf(0.8)
print('za,zb',za,zb,(za+zb)**2)
def n_unpooled(p1,p0,za=za,zb=zb):
    return (za+zb)**2*(p1*(1-p1)+p0*(1-p0))/(p1-p0)**2
def n_pooled(p1,p0):
    pb=(p1+p0)/2
    return (za*np.sqrt(2*pb*(1-pb))+zb*np.sqrt(p1*(1-p1)+p0*(1-p0)))**2/(p1-p0)**2
# overall
p0=0.06;p1=0.048
print('overall unpooled',n_unpooled(p1,p0),'pooled',n_pooled(p1,p0))
# restricted
q0=0.20;q1=0.08
nr=n_unpooled(q1,q0); print('restricted',nr,'pooled',n_pooled(q1,q0),'total cases', nr/0.1*2)
# check overall consistency: 0.9*x + 0.1*0.2 = 0.06 => x
x=(0.06-0.02)/0.9; print('others appeal',x, 0.9*x+0.1*0.08)
# simulate power of unpooled z test for overall with n
def simpower(p1,p0,n,reps=200000,seed=1):
    rng=np.random.default_rng(seed)
    k1=rng.binomial(n,p1,reps);k0=rng.binomial(n,p0,reps)
    a=k1/n;b=k0/n
    se=np.sqrt(a*(1-a)/n+b*(1-b)/n)
    with np.errstate(divide='ignore',invalid='ignore'):
        z=(a-b)/se
    return np.mean(np.abs(z)>za)
n=int(np.ceil(n_unpooled(p1,p0))); print('n',n,'sim power',simpower(p1,p0,n))
n=int(np.ceil(nr)); print('nr',n,'sim power',simpower(q1,q0,n))
# MDE given n
def mde(n,p):  # approx with var 2p(1-p)
    return (za+zb)*np.sqrt(2*p*(1-p)/n)
print('mde 500/arm p=.2',mde(500,0.2),'mde 2000/arm p=.06',mde(2000,0.06))
# power curve: power as function of n for restricted
for n in [100,150,200,300]:
    s=np.sqrt((q1*(1-q1)+q0*(1-q0))/n)
    print(n,'approx power',norm.cdf(0.12/s-za),'sim',simpower(q1,q0,n))
# allocation unequal variances: p0=.2, p1=.08
s0=np.sqrt(.2*.8);s1=np.sqrt(.08*.92)
N=2*int(np.ceil(nr))
print('s1,s0',s1,s0,'ratio n1/n0',s1/s0)
Veq=(s1**2+s0**2)/(N/2)
Vopt=(s1+s0)**2/N
print('N',N,'Veq',Veq,'Vopt',Vopt,'ratio',Vopt/Veq)
# cost-weighted: treatment arm cost 4x? example: new reader costs 3x
c1=4;c0=1
# minimize s1^2/n1+s0^2/n0 subject to c1 n1 + c0 n0 = C
C=1000
n1=C*s1/np.sqrt(c1)/(s1*np.sqrt(c1)+s0*np.sqrt(c0)); n0=C*s0/np.sqrt(c0)/(s1*np.sqrt(c1)+s0*np.sqrt(c0))
print('cost alloc n1,n0',n1,n0,'V',s1**2/n1+s0**2/n0,'formula',(s1*np.sqrt(c1)+s0*np.sqrt(c0))**2/C)
# equal-n with same budget: n1=n0=C/(c1+c0)
ne=C/(c1+c0); print('equal n',ne,'V',(s1**2+s0**2)/ne)
