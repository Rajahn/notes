from itertools import product
cnt = {(1,0,0): (6,2), (1,1,0): (1,0), (1,0,1): (1,0), (1,1,1): (2,0),
       (0,0,0): (1,7), (0,1,1): (3,1)}   # (b,p,q): (S,B)
READ=[1,5,0]
def trees(free,depth=3):
    out=['leaf']
    if depth==0: return out
    for j in free:
        sub=trees([k for k in free if k!=j],depth-1)
        out += [(j,l,r) for l in sub for r in sub]
    return out
def leafsets(t,cells,rc=0):
    if t=='leaf': return [(cells,rc)]
    j,l,r=t
    return leafsets(l,[x for x in cells if x[j]==0],rc+READ[j])+leafsets(r,[x for x in cells if x[j]==1],rc+READ[j])
def evaluate(t,costSB=1):
    Ls=leafsets(t,list(cnt))
    res=[]
    # each leaf: options S, B, abstain
    opts=[]
    for cells,rc in Ls:
        nS=sum(cnt[x][0] for x in cells); nB=sum(cnt[x][1] for x in cells)
        opts.append([('S',nB,0,rc*(nS+nB)),('B',costSB*nS,0,rc*(nS+nB)),('A',0,nS+nB,rc*(nS+nB))])
    return Ls,opts
def dom(u,v): return all(x<=y for x,y in zip(u,v)) and u!=v
def front(Q):
    Q=set(Q); return sorted(q for q in Q if not any(dom(r,q) for r in Q))
T=trees([0,1,2])
print(len(T))
for costSB in [1,3]:
    allpts=[]
    for t in T:
        Ls,opts=evaluate(t,costSB)
        for choice in product(*opts):
            E=sum(o[1] for o in choice); A=sum(o[2] for o in choice); R=sum(o[3] for o in choice)/24
            allpts.append((E,len(Ls),round(R,4),A))
    print('costSB',costSB)
    noA=[p for p in allpts if p[3]==0]
    print(' E,L',front((p[0],p[1]) for p in noA))
    print(' E,R',front((p[0],p[2]) for p in noA))
    print(' E,A',front((p[0],p[3]) for p in allpts))
    print(' E,L,R',front((p[0],p[1],p[2]) for p in noA))
