from math import *
from scipy import stats
from itertools import product
def tail(k,m): return sum(comb(m,j) for j in range(k,m+1))/2**m
for k,m in [(8,10),(9,10),(10,10),(7,10)]:
    print(k,m,"one",tail(k,m), sum(comb(m,j) for j in range(k,m+1)),"two",min(1,2*tail(k,m)))
print(stats.binomtest(8,10,0.5).pvalue)
# power, m=10, reject X>=9
for th in [0.6,0.7,0.8]:
    print("power10",th,1-stats.binom.cdf(8,10,th))
# m=30, find critical
for m in [30,60]:
    for c in range(m+1):
        if tail(c,m)<=0.05: break
    print("m",m,"crit",c,"size",tail(c,m), "power0.7",1-stats.binom.cdf(c-1,m,0.7),"power0.8",1-stats.binom.cdf(c-1,m,0.8))
# McNemar b=8 c=2
b,c=8,2
x=(b-c)**2/(b+c); xc=(abs(b-c)-1)**2/(b+c)
print("chi",x,1-stats.chi2.cdf(x,1),"cc",xc,1-stats.chi2.cdf(xc,1), "z",(b-c)/sqrt(b+c))
# unpaired
n=50; p1=40/50; p2=46/50; pp=(40+46)/100; se=sqrt(pp*(1-pp)*2/n); zz=(p2-p1)/se
print("unpaired z",zz, 2*(1-stats.norm.cdf(zz)))
# permutation example d=(-1,-1,3)
d=[-1,-1,3]; obs=sum(d)
sums=[sum(s*abs(x) for s,x in zip(sg,d)) for sg in product([1,-1],repeat=3)]
print(sorted(sums), sum(1 for s in sums if s>=obs)/8)
# sign test on that: 1 improvement of 3
print("sign one-sided P(X>=1|3)",tail(1,3), "P(X<=1)", 1-tail(2,3))
# large m: 5100 vs 4900
m=10000; k=5100
zz=(k-m/2)/sqrt(m/4); print("big z",zz,2*(1-stats.norm.cdf(zz)), stats.binomtest(k,m).pvalue)
print("multi",1-0.95**20, 1-0.95**10)
# bootstrap n=40 k=2: exact distribution Bin(40,.05)/40
n=40;ph=0.05
cdf=[stats.binom.cdf(j,n,ph) for j in range(10)]
print("boot cdf",[round(x,4) for x in cdf])
print("boot max prob", 1-(1-1/40)**40, 1-exp(-1))
