import itertools, math, random
from collections import Counter
def H(lst):
    n=len(lst); cnt=Counter(lst); return -sum(v/n*math.log2(v/n) for v in cnt.values())
def MI(x,z): return H(x)+H(z)-H(list(zip(x,z)))
y = ['S','S','B','B','B','S','O','O']
F = {'a':[1,1,1,1,1,1,0,0],'b':[1,1,1,0,0,0,1,0],'p':[0,0,0,0,0,1,0,0],'r':[1,0,1,0,0,0,1,0],'s':[0,1,1,0,0,0,0,1],'g':[1,None,1,0,None,0,1,None]}
print('I(r,s;Y)',MI(list(zip(F['r'],F['s'])),y))
# XOR
u=[0,0,0,0,1,1,1,1]; v=[0,0,1,1,0,0,1,1]; yx=['S' if a^b else 'B' for a,b in zip(u,v)]
print(yx, MI(u,yx), MI(v,yx), MI(list(zip(u,v)),yx))
px=[(i,j) for i in range(8) for j in range(i+1,8) if yx[i]!=yx[j]]
Pu={(i,j) for i,j in px if u[i]!=u[j]}; Pv={(i,j) for i,j in px if v[i]!=v[j]}
print(len(px),len(Pu),len(Pv),len(Pu|Pv),len(Pu&Pv))
# wrapper counts
print(sum(50-i for i in range(10)), sum(math.comb(50,j) for j in range(11)), 2**50)
# H(12)
print('H12',sum(1/j for j in range(1,13)), 5/sum(1/j for j in range(1,13)))
print('1-(1-1/k)^k',[ (k,1-(1-1/k)**k) for k in range(1,6)], 1-1/math.e)
# thresholds
hours=[30,6,36,12,40,20,60,52]
order=sorted(range(8),key=lambda i:hours[i])
print([(i+1,hours[i],y[i]) for i in order])
hs=sorted(hours); mids=[(hs[i]+hs[i+1])/2 for i in range(7)]
pairs=[(i,j) for i in range(8) for j in range(i+1,8) if y[i]!=y[j]]
for m in mids:
    t=[int(h>m) for h in hours]
    cov=sum(1 for i,j in pairs if t[i]!=t[j])
    ig=MI(t,y)
    print('mid',m,'pairs',cov,'IG=%.4f'%ig)
# MDLP Fayyad-Irani on full set
def ent(lab): return H(lab)
def mdlp(idx):
    lab=[y[i] for i in idx]; N=len(idx)
    hs=sorted(set(hours[i] for i in idx))
    best=None
    for k in range(len(hs)-1):
        T=(hs[k]+hs[k+1])/2
        L=[y[i] for i in idx if hours[i]<=T]; R=[y[i] for i in idx if hours[i]>T]
        e=len(L)/N*ent(L)+len(R)/N*ent(R)
        if best is None or e<best[1]: best=(T,e,L,R)
    T,e,L,R=best
    gain=ent(lab)-e
    k=len(set(lab)); k1=len(set(L)); k2=len(set(R))
    delta=math.log2(3**k-2)-(k*ent(lab)-k1*ent(L)-k2*ent(R))
    thr=(math.log2(N-1)+delta)/N
    return T,gain,thr,delta,L,R
print(mdlp(list(range(8))))
idxL=[i for i in range(8) if hours[i]<=46]
print(mdlp(idxL))
# what about first cut accepted? recursive
