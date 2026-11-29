import random
from fin import sample, R
from toy import *
for seed in range(20):
    rng=random.Random(seed); d=sample(2000,rng)
    th={'霉':.45,'软':.7,'好':.1}
    nb={k:[0,0] for k in th}
    for (a,b,p,u,v) in d:
        q=(float(a),th[u],R[v])
        for z,r in abduce(q,wu(a,b,p),wu,'hard').items():
            nb[u][0]+=r*z[1]; nb[u][1]+=r
    t1={k:s/t for k,(s,t) in nb.items()}
    if t1['霉']<0.5: print(seed,t1)
