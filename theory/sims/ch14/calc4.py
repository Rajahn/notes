import itertools, math, random
from collections import Counter
y = ['S','S','B','B','B','S','O','O']
F = {'a':[1,1,1,1,1,1,0,0],'b':[1,1,1,0,0,0,1,0],'p':[0,0,0,0,0,1,0,0],'r':[1,0,1,0,0,0,1,0],'s':[0,1,1,0,0,0,0,1],'g':[1,None,1,0,None,0,1,None]}
pairs=[(i,j) for i in range(8) for j in range(i+1,8) if y[i]!=y[j]]
def P(t,idx=range(8)):
    v=F[t]; idx=set(idx)
    return {(i,j) for (i,j) in pairs if i in idx and j in idx and v[i] is not None and v[j] is not None and v[i]!=v[j]}
def f(S,idx=range(8)):
    u=set()
    for t in S: u|=P(t,idx)
    return u
cost={'a':0,'s':0,'b':1,'p':1,'r':1,'g':3}
base=['a','s']
print('free cover',len(f(base)), sorted((i+1,j+1) for i,j in set(pairs)-f(base)))
for t in ['b','p','r','g']:
    print(t,'gain',len(f(base+[t]))-len(f(base)),'cost',cost[t])
for B in [1,2,3]:
    best=[]
    for k in range(0,4):
        for c in itertools.combinations(['b','p','r','g'],k):
            if sum(cost[t] for t in c)<=B:
                best.append((len(f(base+list(c))),c))
    best.sort(reverse=True); print('B',B,best[:5])
# ratio greedy with budget 2
def ratio_greedy(B):
    S=list(base); spent=0
    while True:
        cand=[(  (len(f(S+[t]))-len(f(S)))/cost[t], t) for t in ['b','p','r','g'] if t not in S and spent+cost[t]<=B and len(f(S+[t]))-len(f(S))>0]
        if not cand: break
        cand.sort(reverse=True); print('  ',cand)
        S.append(cand[0][1]); spent+=cost[cand[0][1]]
    return S,len(f(S))
for B in [1,2,3]: print(B,ratio_greedy(B))
# collision lower bound with cost matrix
def c(t,p):
    if t==p: return 0
    return 3 if (t,p)==('S','B') else 1
def L(S,cost=c):
    groups={}
    for i in range(8):
        key=tuple(F[t][i] for t in S); groups.setdefault(key,[]).append(i)
    return sum(min(sum(cost(y[i],l) for i in g) for l in 'SBO') for g in groups.values())
for S in [['a','s'],['a','s','b'],['a','s','p'],['a','s','r'],['a','s','b','p'],['a','s','b','r'],['a','s','p','r']]:
    print(S,'Lcost',L(S),'L01',L(S,lambda t,p:int(t!=p)),'pairs',len(f(S)))
# weighted pairs
w=lambda i,j: c(y[i],y[j])+c(y[j],y[i])
print('total weight',sum(w(i,j) for i,j in pairs))
# stability: half samples
cands=['a','b','p','r','s']
cnt=Counter(); n=0; sizes=Counter(); firsts=Counter()
for idx in itertools.combinations(range(8),4):
    tot=f(cands,idx)
    S=[]
    while len(f(S,idx))<len(tot):
        gains={t:len(f(S+[t],idx))-len(f(S,idx)) for t in cands if t not in S}
        best=max(gains,key=lambda t:gains[t]); S.append(best)
    # reverse delete
    for t in list(S)[::-1]:
        T=[u for u in S if u!=t]
        if len(f(T,idx))==len(tot): S=T
    n+=1; sizes[len(S)]+=1
    for t in S: cnt[t]+=1
print(n, {t:cnt[t] for t in cands}, {t:round(cnt[t]/n,3) for t in cands}, sizes)
