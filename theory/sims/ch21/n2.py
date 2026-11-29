import math, numpy as np
from scipy import stats
from scipy.optimize import brentq
def cp_upper(k,n,a=0.05):  # one-sided upper
    if k==n: return 1.0
    return stats.beta.ppf(1-a,k+1,n-k)
def cp_lower(k,n,a=0.05):
    if k==0: return 0.0
    return stats.beta.ppf(a,k,n-k+1)
n,k=400,6
print('CP upper',cp_upper(k,n),'fid>=',1-cp_upper(k,n))
print('Hoeff upper',k/n+math.sqrt(math.log(20)/(2*n)),'fid>=',1-(k/n+math.sqrt(math.log(20)/(2*n))))
print('two-sided CP',cp_lower(k,n,0.025),cp_upper(k,n,0.025))
# rule of three
for L in [0.99,0.995,0.999]:
    nn=math.log(0.05)/math.log(L); print('zero-dis n for',L,nn,math.ceil(nn),'3/n approx',3/(1-L), math.log(20)/(1-L))
print('n=300 exact upper',1-0.05**(1/300),'3/300',0.01)
# power-based sample size
def need_n(d,U,power=0.8,method='cp',a=0.05):
    # minimal n with Pr(certify)>=power
    lo=1
    def pw(n):
        ks=np.arange(0,n+1)
        if method=='cp':
            ok=np.array([cp_upper(k,n,a)<=U for k in ks])
        else:
            ok=ks/n+math.sqrt(math.log(1/a)/(2*n))<=U
        return stats.binom.pmf(ks,n,d)[ok].sum()
    # search
    n=10
    while pw(n)<power: n=int(n*1.1)+1
    # refine downward linear
    lo=int(n/1.1)-2
    for m in range(max(lo,1),n+1):
        if pw(m)>=power:
            # check monotone a bit ahead
            if all(pw(m+j)>=power for j in range(1,6)): return m
    return n
for d,U in [(0.0,0.01),(0.005,0.01),(0.01,0.02),(0.02,0.03),(0.05,0.07)]:
    a=need_n(d,U,method='cp')
    print('d',d,'U',U,'CP n',a, 'cost',round(a*0.17,1))
for d,U in [(0.0,0.01),(0.005,0.01),(0.01,0.02),(0.02,0.03),(0.05,0.07)]:
    # hoeffding: need sqrt(ln20/2n) <= U - khat/n ; approx with khat=d
    nh=math.log(20)/(2*(U-d)**2); print('hoeff approx n (khat=d)',d,U,math.ceil(nh))
