from scipy.stats import hypergeom
from math import comb
n,nS=200,60
def psi(x): # min one-sided Fisher p (all covered cases are S)
    return comb(nS,x)/comb(n,x) if x<=nS else hypergeom.sf(nS-1,n,nS,x)  # x>nS: max S covered = nS
for x in range(1,13): print(x, '%.3g'%psi(x))
bins={1:150,2:150,3:120,4:100,5:80,6:70,7:60,8:50,9:40,10:30,11:25,12:25}
rest=1000-sum(bins.values()); print('rest(>=13)',rest)
sup=[]
for x,c in bins.items(): sup+= [x]*c
sup+=[30]*rest
a=0.05
for k in range(1,1001):
    cnt=sum(psi(x)<=a/k for x in sup)
    if cnt<=k: print('tarone k',k,'testable',cnt,'thr',a/k); break
print('bonf thr',a/1000)
# which supports testable at a/1000 vs a/k
print([x for x in range(1,13) if psi(x)<=a/1000])
