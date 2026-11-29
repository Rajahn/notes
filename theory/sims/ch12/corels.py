from data import *
from itertools import combinations, permutations
import heapq
X=[x for x in D if x[0]==1]
n=len(X); Y=[1 if x[4]=='S' else 0 for x in X]
lits=[(j,v) for j in (1,2,3) for v in (1,0)]
ants=[(l,) for l in lits]+[c for c in combinations(lits,2) if c[0][0]!=c[1][0]]
cap={a: frozenset(i for i in range(n) if sat(X[i],a)) for a in ants}
def stats(prefix):
    left=set(range(n)); mis=0; preds=[]
    for a in prefix:
        c=cap[a]&left
        pos=sum(Y[i] for i in c); k=len(c)
        q=1 if pos*2>k else 0 if pos*2<k else 0  # tie->0 (B)
        mis+= (k-pos) if q==1 else pos
        preds.append(q); left-=c
    pos=sum(Y[i] for i in left); 
    dq=1 if pos*2>len(left) else 0
    dmis=(len(left)-pos) if dq==1 else pos
    return mis,dmis,preds,dq,left
def R(prefix,lam): 
    m,dm,*_=stats(prefix); return (m+dm)/n+lam*len(prefix)
def show(prefix):
    m,dm,preds,dq,left=stats(prefix)
    return ' ; '.join(cname(a)+'→'+('S' if q else 'B') for a,q in zip(prefix,preds))+' ; else→'+('S' if dq else 'B')
def brute(lam,maxlen):
    best=(R((),lam),()); cnt=0
    for L in range(1,maxlen+1):
        for pre in permutations(ants,L):
            cnt+=1
            r=R(pre,lam)
            if r<best[0]-1e-12: best=(r,pre)
    return best,cnt
for lam in (0.01,0.03,0.05,0.07,0.1):
    (r,pre),cnt=brute(lam,3)
    m,dm,*_=stats(pre)
    print(lam,round(r,4),show(pre),'mis',m+dm,'evaluated',cnt)
