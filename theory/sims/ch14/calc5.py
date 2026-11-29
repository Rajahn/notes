import itertools, math
y = ['S','S','B','B','B','S','O','O']
F = {'a':[1,1,1,1,1,1,0,0],'b':[1,1,1,0,0,0,1,0],'p':[0,0,0,0,0,1,0,0],'r':[1,0,1,0,0,0,1,0],'s':[0,1,1,0,0,0,0,1],'g':[1,None,1,0,None,0,1,None]}
pairs=[(i,j) for i in range(8) for j in range(i+1,8) if y[i]!=y[j]]
def c(t,p):
    if t==p: return 0
    return 3 if (t,p)==('S','B') else 1
w={pr:c(y[pr[0]],y[pr[1]])+c(y[pr[1]],y[pr[0]]) for pr in pairs}
def P(t): v=F[t]; return {(i,j) for (i,j) in pairs if v[i] is not None and v[j] is not None and v[i]!=v[j]}
def fw(S):
    u=set()
    for t in S: u|=P(t)
    return sum(w[x] for x in u)
names=['a','b','p','r','s','g']
print({t:fw([t]) for t in names}, sum(w.values()))
G=[]
while True:
    gains={t:fw(G+[t])-fw(G) for t in names if t not in G}
    print(fw(G),gains)
    b=max(gains,key=lambda t:gains[t])
    if gains[b]==0: break
    G.append(b)
print(G)
def L(S,cost=lambda t,p:int(t!=p)):
    groups={}
    for i in range(8):
        key=tuple(F[t][i] for t in S); groups.setdefault(key,[]).append(i)
    return sum(min(sum(cost(y[i],l) for i in g) for l in 'SBO') for g in groups.values())
for S in [('a','b'),('b','s'),('r','s'),('a','r'),('a','s')]:
    def f(S):
        u=set()
        for t in S: u|=P(t)
        return len(u)
    print(S,f(S),'L01',L(S),'Lc',L(S,c))
# exercise r cost 3
cost={'b':1,'p':1,'r':3,'g':3}
base=['a','s']
def f(S):
    u=set()
    for t in S: u|=P(t)
    return len(u)
for B in [2,3]:
    S=list(base);spent=0
    while True:
        cand=[((f(S+[t])-f(S))/cost[t],t) for t in cost if t not in S and spent+cost[t]<=B and f(S+[t])>f(S)]
        if not cand: break
        cand.sort(reverse=True); print(B,cand); S.append(cand[0][1]); spent+=cost[cand[0][1]]
    opt=max(((f(base+list(cc)),cc) for k in range(4) for cc in itertools.combinations(cost,k) if sum(cost[t] for t in cc)<=B))
    print('B',B,'ratio',S,f(S),'opt',opt)
# capacity numbers
for m in [50,4950]:
    lnH=math.log(m**3*81); print(m,lnH,math.sqrt((lnH+math.log(20))/400))
# XOR pair coverage of u^v
