import itertools, numpy as np
# within-window: y in {S,B}; P(b=1|S)=.85, P(b=1|B)=.15 ; u|y: P(u=1|S)=pu_S, P(u=1|B)=pu_B
def joint(pS,puS,puB,pbS=0.85,pbB=0.15):
    J={}
    for y in 'SB':
        py=pS if y=='S' else 1-pS
        pb=pbS if y=='S' else pbB
        pu=puS if y=='S' else puB
        for b in (0,1):
            for u in (0,1):
                J[(y,b,u)]=py*(pb if b else 1-pb)*(pu if u else 1-pu)
    return J
P=joint(0.5,0.95,0.05); Q=joint(0.5,0.5,0.5)
cells=[(b,u) for b in (0,1) for u in (0,1)]
def err(J,rule,cond=None):
    num=den=0
    for (y,b,u),p in J.items():
        if cond and not cond(y,b,u): continue
        den+=p; num+=p*(rule[(b,u)]!=y)
    return num/den
groups=[('S',1),('S',0),('B',1),('B',0)]
res=[]
for labs in itertools.product('SB',repeat=4):
    rule=dict(zip(cells,labs))
    ge=[err(P,rule,lambda y,b,u,g=g:(y,u)==g) for g in groups]
    res.append((labs,err(P,rule),max(ge),err(Q,rule),ge))
res.sort(key=lambda r:r[1])
for r in res: print(r[0],"avgP %.4f worst %.4f Q %.4f"%(r[1],r[2],r[3]),["%.3f"%g for g in r[4]])
print("cells", cells)
# TV between (b,u) marginals
mP={c:sum(p for (y,b,u),p in P.items() if (b,u)==c) for c in cells}
mQ={c:sum(p for (y,b,u),p in Q.items() if (b,u)==c) for c in cells}
print(mP,mQ,"TV",0.5*sum(abs(mP[c]-mQ[c]) for c in cells))
# lambda*
lam=min(r[1]+r[3] for r in res); print("lambda*",lam)
# posterior P(S|cell) under P and Q
for c in cells:
    print(c, P[('S',)+c]/mP[c], Q[('S',)+c]/mQ[c])
