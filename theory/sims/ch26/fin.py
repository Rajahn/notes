import random, itertools
from toy import *
R={v:postp(v) for v in V}
def sample(n,rng):
    out=[]
    for _ in range(n):
        a=int(rng.random()<PA); b=int(rng.random()<PB); p=int(rng.random()<PP)
        u=rng.choices(U,weights=PU[b])[0]; v=rng.choices(V,weights=PV[p])[0]
        out.append((a,b,p,u,v))
    return out
def acc_pop(th,key,idx): return acc(th,key,idx)
def em(data,gold,thb,thp,kb_b,kp,learn_p,iters=200,mode='soft'):
    for t in range(iters):
        nb={k:[1e-9,2e-9] for k in thb}; npp={k:[1e-9,2e-9] for k in thp}
        for (a,b,p,u,v) in data:
            q=(float(a),thb[kb_b(u,v)],thp[kp(u,v)])
            for z,r in abduce(q,wu(a,b,p),wu,mode).items():
                nb[kb_b(u,v)][0]+=r*z[1]; nb[kb_b(u,v)][1]+=r
                npp[kp(u,v)][0]+=r*z[2]; npp[kp(u,v)][1]+=r
        for (a,b,p,u,v) in gold:
            nb[kb_b(u,v)][0]+=b; nb[kb_b(u,v)][1]+=1
            npp[kp(u,v)][0]+=p; npp[kp(u,v)][1]+=1
        thb={k:s/t for k,(s,t) in nb.items()}
        if learn_p: thp={k:s/t for k,(s,t) in npp.items()}
    return thb,thp
# 1) narrow b, fixed p, n=2000, hard/soft
for mode in ['hard','soft']:
    res=[]
    for seed in range(20):
        rng=random.Random(seed); d=sample(2000,rng)
        thb,_=em(d,[], {'霉':.45,'软':.7,'好':.1}, R, narrow, onlyv, False, iters=30, mode=mode)
        res.append(acc(thb,narrow,2))
    print('narrow',mode,sum(res)/len(res),min(res),max(res))
