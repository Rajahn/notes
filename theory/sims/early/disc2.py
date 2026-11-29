from math import comb, log
# shapes L=4 preorder strings
def shapes(L):
    if L==1: return ['0']
    out=[]
    for l in range(1,L):
        for a in shapes(l):
            for b in shapes(L-l): out.append('1'+a+b)
    return out
for L in range(1,6): print(L,len(shapes(L)),shapes(L) if L<=4 else '')
# exercise: predicate q true for cases 3 and 6
cases=[(1,1,'S'),(1,1,'S'),(1,1,'B'),(1,0,'B'),(1,0,'B'),(1,0,'S'),(0,1,'O'),(0,0,'O')]
q=[0,0,1,0,0,1,0,0]
from collections import defaultdict
g=defaultdict(list)
for i,(a,b,y) in enumerate(cases): g[(a,b)].append(i)
sep=0;tot=0
for k,idx in g.items():
    for i in idx:
        for j in idx:
            if i<j and cases[i][2]!=cases[j][2]:
                tot+=1; sep+= q[i]!=q[j]
print('q sep',sep,'of',tot)
# exercise union find with case 6 p unknown too
facts=[(1,1,0),(1,1,0),(1,None,0),(1,0,0),(1,0,0),(1,0,None),(0,1,0),(0,0,0)]
def dist(x,y): return any(u is not None and v is not None and u!=v for u,v in zip(x,y))
pairs=[(i+1,j+1) for i in range(8) for j in range(i+1,8) if not dist(facts[i],facts[j])]
print(pairs)
par=list(range(9))
def f(x):
    while par[x]!=x: x=par[x]
    return x
for x,y in pairs: par[f(y)]=f(x)
comp={}
for i in range(1,9): comp.setdefault(f(i),[]).append(i)
print(comp)
N=2**20; print('40bit',N*(N-1)/2/2**40)
# partitions by a and by b meet on 8 cases
pa={};pb={}
for i,(a,b,y) in enumerate(cases): pa.setdefault(a,[]).append(i+1); pb.setdefault(b,[]).append(i+1)
print(pa,pb)
# union by rank rank r => >= 2^r nodes ; find chain without rank
print(sum(comb(10,i) for i in range(3)))
import math
print(math.log2(10000))
# ln C(n,k) vs k ln n - ln k! for n=1000,k=3
for n in (100,1000,10000):
    print(n, log(comb(n,3)), 3*log(n)-log(6))
