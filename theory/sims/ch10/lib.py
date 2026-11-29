from math import log2, sqrt
import itertools, random
K='SBO'
C={('S','S'):0,('S','B'):3,('S','O'):1,('B','S'):1,('B','B'):0,('B','O'):1,('O','S'):1,('O','B'):1,('O','O'):0}
PRED='abqpr'
def H(ys):
    n=len(ys)
    return -sum(ys.count(k)/n*log2(ys.count(k)/n) for k in K if ys.count(k))
def leafcost(ys):
    best=None
    for l in K:
        c=sum(C[(y,l)] for y in ys)
        if best is None or c<best[0]: best=(c,l)
    return best
class Node:
    def __init__(s,idx): s.idx=idx; s.split=None; s.kids=None
MINSPLIT=[1]
def grow(data, idx, preds=PRED, crit='ent', depth=0, maxdepth=99):
    nd=Node(idx); ys=[data[i][1] for i in idx]
    nd.cost,nd.label=leafcost(ys)
    if len(set(ys))<=1 or depth>=maxdepth or len(idx)<MINSPLIT[0]: return nd
    best=None
    for j in preds:
        L=[i for i in idx if data[i][0][j]==0]; R=[i for i in idx if data[i][0][j]==1]
        if not L or not R: continue
        yl=[data[i][1] for i in L]; yr=[data[i][1] for i in R]
        g=H(ys)-(len(L)*H(yl)+len(R)*H(yr))/len(idx)
        if g>1e-12 and (best is None or g>best[0]+1e-12): best=(g,j,L,R)
    if best is None: return nd
    nd.split=best[1]; nd.gain=best[0]
    nd.kids=[grow(data,best[2],preds,crit,depth+1,maxdepth),grow(data,best[3],preds,crit,depth+1,maxdepth)]
    return nd
def leaves(nd): return [nd] if nd.kids is None else leaves(nd.kids[0])+leaves(nd.kids[1])
def internals(nd): return [] if nd.kids is None else [nd]+internals(nd.kids[0])+internals(nd.kids[1])
def Rsub(nd): return sum(l.cost for l in leaves(nd))
def copy(nd):
    m=Node(nd.idx); m.cost=nd.cost; m.label=nd.label; m.split=nd.split
    m.kids=None if nd.kids is None else [copy(k) for k in nd.kids]
    m.gain=getattr(nd,'gain',None); return m
def ccp(T, n):
    """returns list of (alpha, tree) with alpha normalized by n (per-case)."""
    T=copy(T)
    # T0: prune nodes with R(t)==R(T_t) bottom-up
    def prune0(nd):
        if nd.kids is None: return
        for k in nd.kids: prune0(k)
        if nd.cost <= Rsub(nd)+1e-12: nd.kids=None; nd.split=None
    prune0(T)
    seq=[(0.0,copy(T))]
    while T.kids is not None:
        gs=[(nd.cost-Rsub(nd))/n/(len(leaves(nd))-1) for nd in internals(T)]
        a=min(gs)
        def prunea(nd):
            if nd.kids is None: return
            g=(nd.cost-Rsub(nd))/n/(len(leaves(nd))-1)
            if abs(g-a)<1e-12: nd.kids=None; nd.split=None; return
            for k in nd.kids: prunea(k)
        prunea(T)
        seq.append((a,copy(T)))
    return seq
def predict(nd,x):
    while nd.kids is not None: nd=nd.kids[x[nd.split]]
    return nd.label
def show(nd,data,ind=''):
    ys=[data[i][1] for i in nd.idx]
    cnt=''.join(f'{k}{ys.count(k)}' for k in K if ys.count(k))
    if nd.kids is None: return f'{ind}leaf {nd.label} [{cnt}] cost={nd.cost}\n'
    s=f'{ind}{nd.split}? [{cnt}] leafcost={nd.cost} gain={nd.gain:.4f}\n'
    s+=f'{ind} {nd.split}=0:\n'+show(nd.kids[0],data,ind+'   ')
    s+=f'{ind} {nd.split}=1:\n'+show(nd.kids[1],data,ind+'   ')
    return s
