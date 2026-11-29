import numpy as np
from ds import em, vote_init
from map import designs
import sys
for k in ['d1','d2','d4']:
    L=np.array(designs[k])
    h=em(L,vote_init(L),iters=3000,tol=1e-12)
    print(k,len(h))
    for t in [0,1,2,3,4,5,10,20,50,100,len(h)-1]:
        if t>=len(h): continue
        pi,th,ll,g=h[t]
        print(t,round(ll,5),round(pi[1],3),[(round(th[j,1,1],3),round(th[j,0,0],3)) for j in range(3)],np.round(g[:,1],3).tolist())
