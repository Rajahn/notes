from c24 import trees, evaluate, front, cnt
from itertools import product
X=list(product([0,1],repeat=3))
def run(t,x,labs):
    # returns leaf index
    idx=[0]
    def rec(t):
        if t=='leaf':
            i=idx[0]; idx[0]+=1; return i
        j,l,r=t
        a=rec(l); b=rec(r)
        return (j,a,b)
    return None
cntT=0; funcs=set(); vecs=[]
def leaforder(t,x):
    # path to leaf index in leafsets order
    pass
T=trees([0,1,2])
from c24 import leafsets
for t in T:
    Ls,opts=evaluate(t,3)
    for ch in product(*opts):
        E=sum(o[1] for o in ch); A=sum(o[2] for o in ch)
        if A==0 and E<=6:
            cntT+=1
            R=sum(o[3] for o in ch)/24
            vecs.append((len(Ls),round(R,4)))
            # function on all 8 cells
            f=[]
            for x in X:
                for (cells,rc),o in zip(leafsets(t,X),ch):
                    if x in cells: f.append(o[0])
            funcs.add(tuple(f))
print('Rashomon eps=0 trees',cntT,'functions',len(funcs))
print('front (L,R) inside',front(vecs))
import math
print('parity 2-bit flip prob n=20',(1/20)**2*(19/20)**18, 1/((1/20)**2*(19/20)**18))
