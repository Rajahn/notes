import numpy as np, itertools, math
K=6  # facts: b,p,q,r,s,u
names='bpqrsu'
cells=np.array(list(itertools.product([0,1],repeat=K)))  # 64 x 6, index = binary
def cell_index(F): return (F*(2**np.arange(K-1,-1,-1))).sum(1)
# enumerate trees depth<=2 as prediction vectors over cells (1=S,0=B), with size (#leaves)
def leaves(): return [(np.zeros(64,bool),1),(np.ones(64,bool),1)]
def d1():
    out=list(leaves())
    for j in range(K):
        for L in [0,1]:
            for R in [0,1]:
                v=np.where(cells[:,j]==1,bool(R),bool(L)); out.append((v,2))
    return out
T1=d1()
trees=list(leaves())
for j in range(K):
    for (vl,sl) in T1:
        for (vr,sr) in T1:
            trees.append((np.where(cells[:,j]==1,vr,vl),sl+sr))
P=np.array([t[0] for t in trees]); size=np.array([t[1] for t in trees])
# dedupe by function keep smallest size
d={}
for i in range(len(P)):
    k=P[i].tobytes()
    if k not in d or size[i]<size[d[k]]: d[k]=i
idx=sorted(d.values(), key=lambda i:(size[i],i))
P=P[idx]; size=size[idx]
print('trees enumerated',len(trees),'distinct functions',len(P))
np.save('P.npy',P); np.save('size.npy',size)
