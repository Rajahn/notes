import random, itertools
from math import log2
def H(c):
    n=sum(c); return -sum(x/n*log2(x/n) for x in c if x)
pats=list(itertools.product([0,1],repeat=3))  # b,q,p
def gain(tab,j):
    tot=[0,0]; part={0:[0,0],1:[0,0]}
    for pt,(s,b) in tab.items():
        tot[0]+=s; tot[1]+=b; part[pt[j]][0]+=s; part[pt[j]][1]+=b
    n=sum(tot)
    if min(sum(part[0]),sum(part[1]))==0: return -1
    return H(tot)-sum(sum(part[v])/n*H(part[v]) for v in (0,1))
def tree(tab):
    # depth-2 greedy with majority labels (ties -> S)
    gs=[gain(tab,j) for j in range(3)]; j=max(range(3),key=lambda k:gs[k])
    res={}
    for v in (0,1):
        sub={pt:c for pt,c in tab.items() if pt[j]==v}
        g2=[gain(sub,k) if k!=j else -1 for k in range(3)]; k=max(range(3),key=lambda t:g2[t])
        for w in (0,1):
            leaf=[sum(c[0] for pt,c in sub.items() if pt[k]==w),sum(c[1] for pt,c in sub.items() if pt[k]==w)]
            lab='S' if leaf[0]>=leaf[1] else 'B'
            for pt in pats:
                if pt[j]==v and pt[k]==w: res[pt]=lab
    return j,res,gs
rng=random.Random(1)
best=[]
for trial in range(200000):
    tab={}
    for pt in pats:
        b,q,p=pt
        n=rng.choice([0,1,2,3,4,5]) if not (b!=q) else rng.choice([0,1,2,3])
        s=rng.randint(0,n); tab[pt]=(s,n-s)
    if sum(sum(v) for v in tab.values())!=24: continue
    j,res,gs=tree(tab)
    if j!=0: continue
    if gs[0]-gs[1]>0.01: continue
    # flip one label in some pattern
    for pt in pats:
        s,b=tab[pt]
        for ns,nb in [(s+1,b-1),(s-1,b+1)]:
            if ns<0 or nb<0: continue
            t2=dict(tab); t2[pt]=(ns,nb)
            j2,res2,gs2=tree(t2)
            if j2==1:
                nd=sum(res[x]!=res2[x] for x in pats)
                best.append((nd,tab,pt,(ns,nb),gs,gs2,res,res2))
best.sort(key=lambda z:-z[0])
for z in best[:3]: print(z)
