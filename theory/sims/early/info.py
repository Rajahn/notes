from math import *
from collections import Counter
from scipy.optimize import brentq
def H(ps): return -sum(p*log2(p) for p in ps if p>0)
def H2(p): return H([p,1-p])
for p in [0.5,0.25,0.2,0.1,0.05,0.01,1/3]: print("H2",p,H2(p))
cases=[(1,1,'S'),(1,1,'S'),(1,1,'B'),(1,0,'B'),(1,0,'B'),(1,0,'S'),(0,1,'O'),(0,0,'O')]
pv=[0,0,0,0,0,1,0,0]
Y=[c[2] for c in cases]
def Hlist(ys):
    n=len(ys); return H([v/n for v in Counter(ys).values()])
print("H(Y)",Hlist(Y), "log2 3",log2(3))
def condH(keys,ys):
    n=len(ys); groups={}
    for k,y in zip(keys,ys): groups.setdefault(k,[]).append(y)
    return sum(len(g)/n*Hlist(g) for g in groups.values()), {k:(len(g),Hlist(g)) for k,g in groups.items()}
for name,keys in [("a",[c[0] for c in cases]),("b",[c[1] for c in cases]),("ab",[(c[0],c[1]) for c in cases]),("abp",[(c[0],c[1],p) for c,p in zip(cases,pv)])]:
    ch,g=condH(keys,Y); print(name,"H(Y|.)",ch,"I",Hlist(Y)-ch,g)
print("H(a)",H2(2/8))
# within a=1 node
sub=[i for i in range(8) if cases[i][0]==1]
ys=[Y[i] for i in sub]
for name,keys in [("b",[cases[i][1] for i in sub]),("p",[pv[i] for i in sub])]:
    ch,g=condH(keys,ys); print("node a=1 split",name,"IG",Hlist(ys)-ch,g)
# within a=1,b=0 node, split p
sub2=[3,4,5]; ys2=[Y[i] for i in sub2]; ch,g=condH([pv[i] for i in sub2],ys2); print("node a1b0 split p",Hlist(ys2)-ch)
# cross entropy uniform vs empirical
emp=[3/8,3/8,2/8]
print("CE uniform",sum(p*-log2(1/3) for p in emp),"H",H(emp),"KL emp||unif bits",log2(3)-H(emp))
# KL asym
def KL(P,Q): 
    s=0
    for p,q in zip(P,Q):
        if p>0:
            if q==0: return inf
            s+=p*log(p/q)
    return s
P=[0.5,0.5];Q=[0.9,0.1]
print("KL(P||Q)",KL(P,Q),"KL(Q||P)",KL(Q,P))
print("inf",KL([1/3,1/3,1/3],[0.5,0.5,0]),KL([0.5,0.5,0],[1/3,1/3,1/3]), log(1.5))
# shannon code
import math
ls=[ceil(-log2(p)) for p in emp]; print("shannon lens",ls,[-log2(p) for p in emp],"L",sum(p*l for p,l in zip(emp,ls)),"kraft",sum(2**-l for l in ls))
print("huffman L", 3/8*1+3/8*2+2/8*2)
# binomial
for n,k in [(8,2),(80,20),(400,20),(40,2)]:
    q=k/n; lc=log2(comb(n,k)); nh=n*H2(q); st=nh-0.5*log2(2*pi*n*q*(1-q))
    print("binom",n,k,comb(n,k),lc,nh,nh-log2(n+1),st)
# pinsker
def kl(q,p): return KL([q,1-q],[p,1-p])
print("kl(0.05||0.15)",kl(0.05,0.15),2*0.1**2)
B=0.05
pp=brentq(lambda p: kl(0.05,p)-B,0.05,0.999); print("kl inverse",pp,"pinsker",0.05+sqrt(B/2))
B=0.01
pp=brentq(lambda p: kl(0.05,p)-B,0.05,0.999); print("kl inverse B=.01",pp,"pinsker",0.05+sqrt(B/2))
pp=brentq(lambda p: kl(0.0,p)-B,1e-9,0.999); print("kl inverse rhat=0 B=.01",pp,"pinsker",sqrt(B/2))
print("TV example",0.5*(abs(0.5-0.9)+abs(0.5-0.1)), 2*0.4**2, KL(P,Q))
print("nat->bit",1/log(2))
