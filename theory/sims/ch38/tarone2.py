from scipy.stats import hypergeom
from math import comb
n,nS=200,60
def psi(x): return comb(nS,x)/comb(n,x)
bins={1:150,2:150,3:120,4:120,5:100,6:100,7:60,8:50,9:40,10:30,11:20,12:20,13:40}
assert sum(bins.values())==1000
a=0.05
def mk(k): return sum(c for x,c in bins.items() if psi(x)<=a/k)
for k in range(1,1001):
    if mk(k)<=k: print('k',k,'m(k)',mk(k),'thr %.3g'%(a/k)); break
print('psi7 %.4g psi6 %.4g psi8 %.4g'%(psi(7),psi(6),psi(8)), 'a/psi7',a/psi(7),'a/psi6',a/psi(6))
for x in [13,15,20]:
  for s in range(x//2,x+1):
    p=hypergeom.sf(s-1,n,nS,x)
    if 5e-5<p<1.92e-4 or 1e-5<p<5e-5: print(x,s,'%.3g'%p)
print('untestable count', 1000-mk(260))
