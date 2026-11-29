# 8 cases, facts a,b,p ; depth<=2 trees ; J = cost + 0.4*leaves ; leaves pick best label in S,B,O
import math, random
cases=[(1,1,0,'S'),(1,1,0,'S'),(1,1,0,'B'),(1,0,0,'B'),(1,0,0,'B'),(1,0,1,'S'),(0,1,0,'O'),(0,0,0,'O')]
def c(y,yh): return 0 if y==yh else (3 if (y,yh)==('S','B') else 1)
lam=0.4
def trees(free,d):
    out=['L']
    if d==0: return out
    for j in free:
        sub=trees([k for k in free if k!=j],d-1)
        out+=[(j,l,r) for l in sub for r in sub]
    return out
T=trees([0,1,2],2)
def J(t,s=None):
    if s is None: s=list(range(8))
    if t=='L': return min(sum(c(cases[i][3],k) for i in s) for k in 'SBO')+lam
    j,l,r=t
    return J(l,[i for i in s if cases[i][j]==0])+J(r,[i for i in s if cases[i][j]==1])
def depth(t): return 0 if t=='L' else 1+max(depth(t[1]),depth(t[2]))
def name(t): return 'L' if t=='L' else '%s(%s,%s)'%('abp'[t[0]],name(t[1]),name(t[2]))
def valid(t,used=()):
    if t=='L': return True
    if t[0] in used: return False
    return valid(t[1],used+(t[0],)) and valid(t[2],used+(t[0],))
Tset=set(T)
# neighborhood N1: (i) change predicate at one internal node (keep subtrees),(ii) split a leaf into two leaves,(iii) collapse internal node whose children are both leaves
def neigh(t):
    out=set()
    def rec(t,path):
        # returns list of replacements of t
        res=[]
        if t=='L':
            for j in range(3): res.append((j,'L','L'))
        else:
            j,l,r=t
            for j2 in range(3):
                if j2!=j: res.append((j2,l,r))
            if l=='L' and r=='L': res.append('L')
            for l2 in rec(l,path): res.append((j,l2,r))
            for r2 in rec(r,path): res.append((j,l,r2))
        return res
    for u in rec(t,()):
        if u in Tset: out.add(u)
    return out
vals={t:round(J(t),6) for t in T}
print('num trees',len(T))
opt=min(vals.values()); print('opt',opt,[name(t) for t in T if vals[t]==opt])
yi=(0,'L','L')
print('yi',vals[yi],sorted((vals[u],name(u)) for u in neigh(yi)))
locs=[t for t in T if all(vals[u]>=vals[t] for u in neigh(t))]
print('local optima',[(name(t),vals[t]) for t in locs])
strict=[t for t in T if all(vals[u]>vals[t] for u in neigh(t))]
print('strict local optima',[(name(t),vals[t]) for t in strict])
# basin: descent (steepest) from each start
def descend(t):
    while True:
        nb=min(neigh(t),key=lambda u:(vals[u],name(u)))
        if vals[nb]<vals[t]: t=nb
        else: return t
from collections import Counter
cnt=Counter(name(descend(t)) for t in T); print('steepest descent endpoints',cnt)
q=sum(1 for t in T if vals[descend(t)]==opt)/len(T); print('q',q)
for r in [1,5,10,20]: print(r,1-(1-q)**r)
# Boltzmann
for Tm in [1,0.3,0.1]:
    Z=sum(math.exp(-v/Tm) for v in vals.values())
    po=sum(math.exp(-v/Tm) for v in vals.values() if v==opt)/Z
    p38=sum(math.exp(-v/Tm) for v in vals.values() if abs(v-3.8)<1e-9)/Z
    print('T',Tm,'pi(opt)',round(po,4),'pi(3.8)',round(p38,4))
print('accept',[round(math.exp(-0.4/Tm),4) for Tm in [1,0.3,0.1]])
print('neighbor counts',Counter(len(neigh(t)) for t in T))
import pickle; pickle.dump((T,vals),open('loc.pkl','wb'))
