# exact enumeration: m facts, n readings each, reader TPR a, FPR b, independent given truth
import itertools, math
from collections import defaultdict
def binom(n,k,p): return math.comb(n,k)*p**k*(1-p)**(n-k)
def run(m,n,a=.9,b=.1,thr=20.0):
    lrp=a/b; lrn=(1-a)/(1-b)
    def lr(k): return lrp**k*lrn**(n-k)
    def prob(truths):
        out=defaultdict(float)
        for ks in itertools.product(range(n+1),repeat=m):
            p=1.0
            for t,k in zip(truths,ks): p*=binom(n,k,a if t else b)
            L=[lr(k) for k in ks]
            pr=math.prod(L); mn=min(L); av=sum(L)/m; hm=m/sum(1/x for x in L)
            for name,v in (('product',pr),('mean',av),('min',mn),('harmonic',hm)):
                if v>=thr-1e-9: out[name]+=p
                out['E_'+name]+=p*v
        return out
    alltrue=prob([1]*m); near=prob([0]+[1]*(m-1)); allfalse=prob([0]*m)
    return alltrue,near,allfalse
for m,n in ((2,2),(3,2),(4,2),(4,3),(5,3)):
    t,nm,af=run(m,n)
    print(f"m={m} n={n}")
    for k in ('product','mean','min','harmonic'):
        print(f"  {k:9s} P(M|all true)={t[k]:.4f}  P(M|only fact1 false)={nm[k]:.4f}  P(M|all false)={af[k]:.6f}  E[e|near miss]={nm['E_'+k]:.3f}  E[e|all false]={af['E_'+k]:.3f}")
