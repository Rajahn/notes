import random
from collections import Counter
from toy import *
def sample(n,rng):
    out=[]
    for _ in range(n):
        a=int(rng.random()<PA); b=int(rng.random()<PB); p=int(rng.random()<PP)
        u=rng.choices(U,weights=PU[b])[0]; v=rng.choices(V,weights=PV[p])[0]
        out.append((a,b,p,u,v))
    return out
def em_grouped(data,gold,thb,thp,iters=300):
    G=Counter((a,wu(a,b,p),u,v) for a,b,p,u,v in data)
    for t in range(iters):
        nb={k:[0.0,0.0] for k in thb}; npp={k:[0.0,0.0] for k in thp}
        for (a,y,u,v),c in G.items():
            q=(float(a),thb[(u,v)],thp[(u,v)])
            for z,r in abduce(q,y,wu,'soft').items():
                nb[(u,v)][0]+=c*r*z[1]; nb[(u,v)][1]+=c*r
                npp[(u,v)][0]+=c*r*z[2]; npp[(u,v)][1]+=c*r
        for a,b,p,u,v in gold:
            nb[(u,v)][0]+=b; nb[(u,v)][1]+=1; npp[(u,v)][0]+=p; npp[(u,v)][1]+=1
        thb={k:(s/tt if tt else thb[k]) for k,(s,tt) in nb.items()}
        thp={k:(s/tt if tt else thp[k]) for k,(s,tt) in npp.items()}
    return thb,thp
tw={(u,v):0.0 for u in U for v in V}
initB=({k:.3+0.2*(k[1]=='渗') for k in tw},{k:.5+0.1*(k[0]=='霉') for k in tw})
initA=({k:.5+0.1*(k[0]=='霉') for k in tw},{k:.3+0.2*(k[1]=='渗') for k in tw})
for name,init in [('B',initB),('A',initA)]:
  for k in [0,10,30,100]:
    rb=[];rp=[]
    for seed in range(20):
        rng=random.Random(1000+seed); d=sample(5000,rng); g=sample(k,rng)
        thb,thp=em_grouped(d,g,dict(init[0]),dict(init[1]))
        rb.append(acc(thb,wide,2)); rp.append(acc(thp,wide,3))
    print(name,k,round(sum(rb)/20,3),round(min(rb),3),round(max(rb),3),'|',round(sum(rp)/20,3),round(min(rp),3),round(max(rp),3))
