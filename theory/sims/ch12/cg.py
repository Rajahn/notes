from data import *
from itertools import combinations
import numpy as np
from scipy.optimize import linprog
X=[(i+1,x) for i,x in enumerate(D) if x[0]==1]
P=[i for i,x in X if x[4]=='S']; Z=[i for i,x in X if x[4]=='B']
lits=[(j,v) for j in (1,2,3) for v in (1,0)]
allc=[(l,) for l in lits]+[c for c in combinations(lits,2) if c[0][0]!=c[1][0]]+[c for c in combinations(lits,3) if len({l[0] for l in c})==3]
def covers(c,i): return sat(D[i-1],c)
def solve(cols,C):
    # vars: xi_i (i in P), w_k
    nP=len(P); nk=len(cols)
    cost=np.array([1.0]*nP+[sum(covers(c,i) for i in Z) for c in cols])
    A=[];b=[]
    for a,i in enumerate(P):
        row=[0.0]*nP+[0.0]*nk; row[a]=-1
        for k,c in enumerate(cols):
            if covers(c,i): row[nP+k]=-1
        A.append(row); b.append(-1)
    A.append([0.0]*nP+[1+len(c) for c in cols]); b.append(C)
    res=linprog(cost,A_ub=A,b_ub=b,bounds=[(0,None)]*nP+[(0,1)]*nk,method='highs')
    duals=-res.ineqlin.marginals  # >=0
    mu=dict(zip(P,duals[:nP])); nu=duals[nP]
    return res,mu,nu
def rc(c,mu,nu): return sum(covers(c,i) for i in Z)+nu*(1+len(c))-sum(mu[i] for i in P if covers(c,i))
cols=[((1,1),),((2,1),)]  # b, p
C=6
for it in range(6):
    res,mu,nu=solve(cols,C)
    print('iter',it,[cname(c) for c in cols],'LP',round(res.fun,4),'w',np.round(res.x[len(P):],3),'mu',{k:round(v,3) for k,v in mu.items()},'nu',round(nu,3))
    best=min(allc,key=lambda c:rc(c,mu,nu))
    print('   best rc',cname(best),round(rc(best,mu,nu),4))
    if rc(best,mu,nu)>-1e-9: break
    cols.append(best)
for c in [((1,1),(3,1)),((1,1),),((2,1),)]: print(cname(c),'covers P',[i for i in P if covers(c,i)],'Z',[i for i in Z if covers(c,i)])
