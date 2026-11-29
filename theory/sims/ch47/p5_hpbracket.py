import numpy as np, math
# 命题 47.6 (2): high-probability bracket  [L - sqrt(ln(2/d)/(2n)), Rhat_test(g) + sqrt(ln(2/d)/(2m))]
rng=np.random.default_rng(2026)
d=0.05
def one(dbits,n,m,reps=200):
    J=2**dbits; lo=[];hi=[];cover=0
    for _ in range(reps):
        eta=np.where(rng.random(J)<0.5,0.1,0.9)
        x=rng.integers(0,J,n); y=(rng.random(n)<eta[x]).astype(int)
        c1=np.bincount(x,weights=y,minlength=J); c=np.bincount(x,minlength=J); c0=c-c1
        L=np.minimum(c0,c1).sum()/n
        pred=np.where(c1>c0,1,np.where(c0>c1,0,int(y.mean()>0.5)))
        xt=rng.integers(0,J,m); yt=(rng.random(m)<eta[xt]).astype(int)
        Rt=np.mean(pred[xt]!=yt)
        a=L-math.sqrt(math.log(2/d)/(2*n)); b=Rt+math.sqrt(math.log(2/d)/(2*m))
        lo.append(a);hi.append(b); cover+= (a<=0.1<=b)
    return np.mean(lo),np.mean(hi),cover/reps
for dbits,n,m in [(10,5000,1000),(10,1000,1000),(6,1000,1000),(10,20000,5000)]:
    print(dbits,n,m,"avg lower %.3f avg upper %.3f coverage %.3f"%one(dbits,n,m))
