import itertools, math
from fractions import Fraction as F
from collections import Counter, defaultdict
# cells (b,p,q): (nS, nB)
counts={(1,0,0):(6,2),(1,1,0):(1,0),(1,0,1):(1,0),(1,1,1):(2,0),(0,0,0):(1,7),(0,1,1):(3,1)}
data=[]
for c,(s,b) in counts.items():
    data+= [(c,'S')]*s+[(c,'B')]*b
n=len(data); print("n",n)
X=list(itertools.product([0,1],repeat=3))  # all 8 cells
idx={x:i for i,x in enumerate(X)}
# functions as tuple of labels over X
funcs=list(itertools.product('SB',repeat=8))
def f_eval(f,x): return f[idx[x]]
def err(f): return sum(f_eval(f,x)!=y for x,y in data)
# trees: depth<=3, no repeat feature on path
def trees(avail):
    out=[('leaf','S'),('leaf','B')]
    for j in avail:
        sub=trees([k for k in avail if k!=j])
        for L in sub:
            for R in sub:
                out.append(('split',j,L,R))  # L: feature=0, R: feature=1
    return out
T=trees([0,1,2]); print("trees",len(T))
def t_eval(t,x):
    while t[0]=='split':
        t = t[3] if x[t[1]] else t[2]
    return t[1]
def leaves(t): return 1 if t[0]=='leaf' else leaves(t[2])+leaves(t[3])
tf=[tuple(t_eval(t,x) for x in X) for t in T]
ntrees=Counter(tf)
minleaf={}
for t,f in zip(T,tf):
    l=leaves(t); minleaf[f]=min(minleaf.get(f,99),l)
print("distinct funcs by trees",len(ntrees))
E={f:err(f) for f in funcs}
emin=min(E.values()); print("emin",emin)
names={}
def nm(f):
    return ''.join(f)
for eps in (0,1,2,3):
    R=[f for f in funcs if E[f]<=emin+eps]
    nt=sum(ntrees[f] for f in R)
    print(f"eps={eps}/24: |R|={len(R)} ratio={len(R)/256:.4f} trees={nt} tree-ratio={nt/len(T):.4f} minleaves dist={Counter(minleaf[f] for f in R)}")
# label meaning: X order
print("X order",X)
def fn(expr): return tuple('S' if expr(*x) else 'B' for x in X)
named={'b|p':fn(lambda b,p,q:b or p),'b|q':fn(lambda b,p,q:b or q),'b|(p&q)':fn(lambda b,p,q:b or (p and q)),'b|p|q':fn(lambda b,p,q:b or p or q),'b':fn(lambda b,p,q:b),
'p|q... ':fn(lambda b,p,q: p or q)}
for k,f in named.items(): print(k,E[f],minleaf[f],ntrees[f])
for f in funcs:
    if E[f]<=emin: print('opt',nm(f),minleaf[f],ntrees[f])
