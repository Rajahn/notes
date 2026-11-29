from data import *
from math import log2
import sys
def foil(p0,n0,p1,n1):
    if p1==0: return -1e9
    return p1*(log2(p1/(p1+n1))-log2(p0/(p0+n0)))
def grow(G,pos,verbose):
    cond=[]
    while True:
        cov=[i for i in G if sat(D[i],cond)]
        p0=sum(D[i][4]==pos for i in cov); n0=len(cov)-p0
        if n0==0: break
        best=None
        for l in LITS:
            if any(l[0]==c[0] for c in cond): continue
            c2=cond+[l]; cv=[i for i in G if sat(D[i],c2)]
            p1=sum(D[i][4]==pos for i in cv); n1=len(cv)-p1
            gain=foil(p0,n0,p1,n1)
            if verbose: print('     try',cname(c2),p1,n1,round(gain,3))
            if best is None or gain>best[0]: best=(gain,l,p1,n1)
        if best[0]<=0: break
        cond.append(best[1])
        if verbose: print('   add',litname(best[1]),best[2:])
    return cond
def prune(P,pos,cond,verbose):
    best=None
    for k in range(len(cond),0,-1):
        c=cond[:k]; cv=[i for i in P if sat(D[i],c)]
        p=sum(D[i][4]==pos for i in cv); nn=len(cv)-p
        v=(p-nn)/(p+nn) if cv else -1
        if verbose: print('   prune-cand',cname(c),p,nn,round(v,3))
        if best is None or v>best[0]: best=(v,c,p,nn)
    return best
def run(prune_ids,pos,pool,verbose=True):
    P=[i-1 for i in prune_ids if i-1 in pool]; G=[i for i in pool if i not in P]
    print('grow',[i+1 for i in G],'prune',[i+1 for i in P])
    c=grow(G,pos,verbose); print(' grown',cname(c))
    b=prune(P,pos,c,verbose); print(' pruned',cname(b[1]),b)
    return b[1]
pool=[i for i in range(len(D)) if D[i][0]==1]  # O removed
for ps in [(5,8,10,12,16,19),(6,9,11,14,18,20),(4,7,8,11,15,19),(5,8,11,14,17,20)]:
    print('=====',ps); run(ps,'S',pool,verbose=False)
