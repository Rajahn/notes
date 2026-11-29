from collections import deque
X=list(range(8)); post=lambda x:{(x+2)%8}; Init={0}; Bad={5}
def blocks_of(P): return [set(b) for b in P]
def bid(P,x):
    for k,b in enumerate(P):
        if x in b: return k
def abstract_cex(P):
    # BFS on abstract graph
    start=bid(P,0); par={start:None}; q=deque([start])
    badb={bid(P,x) for x in Bad}
    while q:
        u=q.popleft()
        if u in badb:
            path=[];w=u
            while w is not None: path.append(w); w=par[w]
            return path[::-1]
        succ={bid(P,y) for x in P[u] for y in post(x)}
        for v in sorted(succ):
            if v not in par: par[v]=u; q.append(v)
    return None
def run(P,mode):
    P=[set(b) for b in P]; rnd=0
    while True:
        c=abstract_cex(P)
        print(' round',rnd,'partition',[sorted(b) for b in P],'cex',[sorted(P[z]) for z in c] if c else None)
        if c is None: print(' SAFE, blocks',len(P)); return rnd
        S=Init & P[c[0]]; i=0
        while i+1<len(c):
            nS={y for x in S for y in post(x)} & P[c[i+1]]
            if not nS: break
            S=nS; i+=1
        if i==len(c)-1 and S & Bad: print(' REAL'); return
        z=c[i]; D=S; Bd={x for x in P[z] if post(x) & P[c[i+1]]}
        print('   fail block',sorted(P[z]),'D',sorted(D),'Bd',sorted(Bd))
        if mode=='D':
            P=P[:z]+P[z+1:]+[D, P[z]-D]
        rnd+=1
P0=[set(X)-Bad, Bad]
print('D-vs-rest'); r=run(P0,'D')
print('even predicate')
P1=[{0,2,4,6},{1,3,7},{5}]
run(P1,'D')
# coarsest stable partition refining P0 (bisimulation w.r.t. post)
P=[frozenset(b) for b in P0]
while True:
    changed=False
    for B in P:
        for C in P:
            pre={x for x in B if post(x)&C}
            if pre and pre!=B:
                P=[b for b in P if b!=B]+[frozenset(pre),frozenset(B-pre)]; changed=True; break
        if changed: break
    if not changed: break
print('stable',sorted(sorted(b) for b in P))
