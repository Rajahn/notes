import itertools, math
from collections import Counter
y = ['S','S','B','B','B','S','O','O']
hours=[30,6,36,12,40,20,60,52]
F = {
 'a':[1,1,1,1,1,1,0,0],
 'b':[1,1,1,0,0,0,1,0],
 'p':[0,0,0,0,0,1,0,0],
 'r':[1,0,1,0,0,0,1,0],
 's':[0,1,1,0,0,0,0,1],
 'g':[1,None,1,0,None,0,1,None],
 'a2':[int(h<=50) for h in hours],
}
assert F['a']==[int(h<=48) for h in hours]
pairs=[(i,j) for i in range(8) for j in range(i+1,8) if y[i]!=y[j]]
def P(t):
    v=F[t]; return {(i,j) for (i,j) in pairs if v[i] is not None and v[j] is not None and v[i]!=v[j]}
def f(S):
    u=set()
    for t in S: u|=P(t)
    return u
for t in F: print(t,len(P(t)),sorted((i+1,j+1) for i,j in P(t)))
names=['a','a2','b','p','r','s','g']
G=[]
while True:
    gains={t:len(f(G+[t]))-len(f(G)) for t in names if t not in G}
    print('f=',len(f(G)),gains, 'remaining',sorted((i+1,j+1) for i,j in set(pairs)-f(G)))
    best=max(gains,key=lambda t:gains[t])
    if gains[best]==0: break
    G.append(best)
print(G)
for k in range(1,6):
    best=max(len(f(c)) for c in itertools.combinations(names,k))
    print('k',k,'opt',best,[c for c in itertools.combinations(names,k) if len(f(c))==best])
# online bound: f(O) <= f(G_i)+ sum top-k gains
G=[]
for i in range(4):
    gains=sorted([len(f(G+[t]))-len(f(G)) for t in names if t not in G],reverse=True)
    print('i',i,'f',len(f(G)),'top gains',gains)
    for k in range(1,6): pass
    best=max([t for t in names if t not in G],key=lambda t:len(f(G+[t])))
    G.append(best)
# collision lower bound (0-1 and cost matrix)
C={('S','B'):3}
def c(t,p): 
    if t==p: return 0
    return C.get((t,p),1)
def L(S,cost=lambda t,p: int(t!=p)):
    groups={}
    for i in range(8):
        key=tuple(F[t][i] for t in S)
        groups.setdefault(key,[]).append(i)
    tot=0
    for g in groups.values():
        tot+=min(sum(cost(y[i],l) for i in g) for l in 'SBO')
    return tot
for S in [[],['a'],['a','b'],['a','b','p'],['a','b','p','r'],['a','b','p','s'],['a','b','p','r','s'],['a','r','s'],['a','p','r','s'],['a','b','r','s']]:
    print(S,'L01*8=',L(S),'Lcost*8=',L(S,c),'pairs',len(f(S)))
# MI
def H(lst):
    n=len(lst); cnt=Counter(lst); return -sum(v/n*math.log2(v/n) for v in cnt.values())
def MI(x,z):
    return H(x)+H(z)-H(list(zip(x,z)))
print('H(Y)',H(y))
for t in ['a','b','p','r','s']:
    print(t,'I(t;Y)=%.4f'%MI(F[t],y))
for t1,t2 in itertools.combinations(['a','b','p','r','s'],2):
    print(t1,t2,'I=%.4f'%MI(F[t1],F[t2]))
# joint MI
for S in [['a'],['a','b'],['a','b','p'],['a','b','p','r'],['a','b','p','s'],['a','b','p','r','s'],['a','r'],['a','s'],['a','r','s']]:
    print(S,'I(F;Y)=%.4f'%MI([tuple(F[t][i] for t in S) for i in range(8)],y))
# mRMR
cands=['a','b','p','r','s']
Ssel=[]
for step in range(4):
    sc={}
    for t in cands:
        if t in Ssel: continue
        rel=MI(F[t],y); red=sum(MI(F[t],F[u]) for u in Ssel)/len(Ssel) if Ssel else 0
        sc[t]=(rel-red,rel,red)
    print('mRMR step',step,{k:tuple(round(x,3) for x in v) for k,v in sc.items()})
    best=max(sc,key=lambda t:sc[t][0]); Ssel.append(best)
print(Ssel)
# correlation with S indicator
import statistics
yS=[int(v=='S') for v in y]
def corr(x,z):
    mx=sum(x)/8; mz=sum(z)/8
    cov=sum((a-mx)*(b-mz) for a,b in zip(x,z))/8
    vx=sum((a-mx)**2 for a in x)/8; vz=sum((b-mz)**2 for b in z)/8
    return cov/math.sqrt(vx*vz)
for t in cands: print('corr',t,'%.4f'%corr(F[t],yS))
yB=[int(v=='B') for v in y]
for t in cands: print('corrB',t,'%.4f'%corr(F[t],yB))
