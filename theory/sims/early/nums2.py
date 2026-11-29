import math, numpy as np
L2=math.log(2)
def marg(b,k,n,d=0.05): return math.sqrt((b*L2+math.log(2*k/d))/(2*n))
n=100000
for k in [10**3,10**4,10**5,10**6]:
    bn=k*math.log2(n+1); g=51; bl=g*(1+math.log2(k+1))
    print(k,"naive b %.0f marg %.3f"%(bn,marg(bn,k,n)),"attack %.4f"%(math.sqrt(k/n)/(math.pi*math.sqrt(2))),"ladder b %.0f eps %.4f total %.4f"%(bl,marg(bl,k,n),0.02+marg(bl,k,n)), "nonadapt %.4f"%math.sqrt(math.log(2*k/0.05)/(2*n)))
print(1/(math.pi*math.sqrt(2)))
# quick sim attack at n=10000,k=1000
rng=np.random.default_rng(7); n=10000;k=1000;res=[]
for _ in range(20):
    y=rng.integers(0,2,n);U=rng.integers(0,2,(k,n),dtype=np.int8);acc=(U==y).mean(1);sel=acc>0.5
    v=(2*U[sel].astype(np.int32)-1).sum(0);maj=(v>0).astype(int);t=v==0;maj[t]=rng.integers(0,2,t.sum());res.append((maj==y).mean())
print("sim n=1e4 k=1e3",np.mean(res),0.5+math.sqrt(k/n)/(math.pi*math.sqrt(2)))
