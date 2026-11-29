import math, numpy as np
from scipy import stats
def cp_upper(k,n,a=0.05):
    if k==n: return 1.0
    return stats.beta.ppf(1-a,k+1,n-k)
def simple(d,U):
    for n in range(1,200000):
        k=math.floor(n*d+1e-9)
        if cp_upper(k,n)<=U:
            # ensure stays ok for next 50
            if all(cp_upper(math.floor(m*d+1e-9),m)<=U for m in range(n,n+30)): return n
def power(d,U,n):
    ks=np.arange(n+1); ok=np.array([cp_upper(k,n)<=U for k in ks]); return stats.binom.pmf(ks,n,d)[ok].sum()
def minpow(d,U,p=0.8):
    n=1
    while True:
        if power(d,U,n)>=p and all(power(d,U,m)>=p for m in range(n+1,n+40,3)): return n
        n+= 1 if n<200 else 5
for d,U in [(0.0,0.01),(0.005,0.01),(0.01,0.02),(0.02,0.03),(0.05,0.07)]:
    s=simple(d,U); h=math.ceil(math.log(20)/(2*(U-d)**2))
    print(d,U,'simple CP',s,'hoeff',h, 'power at simple',round(power(d,U,s),3))
for d,U in [(0.005,0.01),(0.01,0.02),(0.02,0.03),(0.05,0.07)]:
    # brute: first n with power>=0.8 ; and first n after which always >=0.8 (checked up to 1.3x)
    first=None
    n=50
    while True:
        if power(d,U,n)>=0.8:
            if first is None: first=n
            if all(power(d,U,m)>=0.8 for m in range(n,int(n*1.15))): print(d,U,'first',first,'stable',n); break
        n+=1
