import itertools, numpy as np
from fractions import Fraction as F
PA=F(3,4); PB=F(1,2); PP={1:F(1,10),0:F(1,6)}
def rule(a,b,p): return 'O' if a==0 else ('S' if (b or p) else 'B')
H={}
for a,b,p in itertools.product((0,1),repeat=3):
    pr=(PA if a else 1-PA)*(PB if b else 1-PB)*(PP[b] if p else 1-PP[b])
    H[(a,b,p)]=pr
names=['a','b','p']
def ent(ps):
    ps=[float(x) for x in ps if x>0]; s=sum(ps); return -sum(x/s*np.log2(x/s) for x in ps)
def classes(hs):
    d={}
    for h in hs: d.setdefault(rule(*h),F(0)); d[rule(*h)]+=H[h]
    return d
def ec2_weight(hs):
    cl=classes(hs); tot=sum(cl.values()); 
    # sum over pairs in different classes of pi pi'
    return (tot**2-sum(v**2 for v in cl.values()))/2
def scores(hs, avail):
    tot=sum(H[h] for h in hs)
    out={}
    for j in avail:
        eh=0;ey=0;ec=0
        parts=[[h for h in hs if h[j]==v] for v in (0,1)]
        w0=ec2_weight(hs)
        cut=w0
        for part in parts:
            if not part: continue
            t=sum(H[h] for h in part)/tot
            eh+=t*ent([H[h] for h in part]); ey+=t*ent(classes(part).values())
            cut-= t*ec2_weight(part)  # expected remaining weight (renormalize? use absolute)
        out[names[j]]=(round(ent([H[h] for h in hs])-eh,4), round(ent(classes(hs).values())-ey,4))
    return out
allh=list(H)
print("P(Y)",{k:float(v) for k,v in classes(allh).items()})
print("first step (EIG_h, EIG_Y):",scores(allh,[0,1,2]))
# EC2 absolute expected cut: weights unnormalized pi products
def ec2_cut(hs,j):
    w0=ec2_weight(hs); rem=0
    for v in (0,1):
        part=[h for h in hs if h[j]==v]
        if part: rem+=ec2_weight(part)
    return w0-rem
print("EC2 w0",float(ec2_weight(allh)),{names[j]:float(ec2_cut(allh,j)) for j in range(3)})
# optimal expected number of reads to determine Y (decision tree), by DP
from functools import lru_cache
def solve(hs, avail):
    if len(classes(hs))<=1: return 0, ()
    tot=sum(H[h] for h in hs); best=None
    for j in avail:
        cost=1; tree=[]
        for v in (0,1):
            part=[h for h in hs if h[j]==v]
            if part:
                c,t=solve(part,[k for k in avail if k!=j]); cost+=sum(H[h] for h in part)/tot*c
        if best is None or cost<best[0]: best=(cost,names[j])
    return best
print("optimal exp reads", solve(allh,[0,1,2]), float(solve(allh,[0,1,2])[0]))
# greedy policies expected reads
def greedy(hs,avail,crit):
    if len(classes(hs))<=1: return 0
    tot=sum(H[h] for h in hs)
    sc={}
    for j in avail:
        if crit=='h':
            s=0
            for v in (0,1):
                part=[h for h in hs if h[j]==v]
                if part: s-=sum(H[h] for h in part)/tot*ent([H[h] for h in part])
        elif crit=='y':
            s=0
            for v in (0,1):
                part=[h for h in hs if h[j]==v]
                if part: s-=sum(H[h] for h in part)/tot*ent(classes(part).values())
        else:
            s=float(ec2_cut(hs,j))
        sc[j]=s
    j=max(sc,key=lambda k:(sc[k],-k))
    cost=1
    for v in (0,1):
        part=[h for h in hs if h[j]==v]
        if part: cost+=sum(H[h] for h in part)/tot*greedy(part,[k for k in avail if k!=j],crit)
    return cost
for crit in 'hye': print(crit, float(greedy(allh,[0,1,2],crit)))
# second step after a=1
hs=[h for h in allh if h[0]==1]
print("after a=1",scores(hs,[1,2]), {names[j]:float(ec2_cut(hs,j)) for j in (1,2)})
print("P(b=1|a=1)",PB, "P(p=1|a=1)", float(sum(H[h] for h in hs if h[2]==1)/sum(H[h] for h in hs)))
