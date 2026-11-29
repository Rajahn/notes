import numpy as np, math
rng=np.random.default_rng(0)
# correlated dev set bias, n=50,k=20
def corr_bias(n,k,r,reps=200000,p=0.8):
    shared=rng.random((reps,n))<p
    own=rng.random((reps,k,n))<p
    use_own=rng.random((reps,k,n))<r
    corr=np.where(use_own,own,shared[:,None,:])
    acc=corr.mean(axis=2)
    return acc.max(axis=1).mean()-p
for r in [1.0,0.3]:
    print("corr bias n=50 k=20 r=%.1f: %.4f"%(r,corr_bias(50,20,r,reps=50000)))
# misselection n
for D in [0.05,0.1]:
    for k in [2,20]:
        n=2*math.log((k-1)/0.05)/D**2
        print("Delta=%.2f k=%d n>=%.1f"%(D,k,n))
print("19*exp(-50*0.0025/2)=",19*math.exp(-50*0.0025/2))
print("19*exp(-200*0.01/2)=",19*math.exp(-200*0.01/2))
# SH vs uniform
mus=np.array([0.85]+[0.82]*3+[0.75]*12)
def uniform(reps):
    s=rng.binomial(100,mus,size=(reps,16))
    # ties broken uniformly at random
    noise=rng.random((reps,16))*1e-3
    return np.mean(np.argmax(s+noise,axis=1)==0)
def sh(reps):
    ok=0
    for _ in range(reps):
        alive=np.arange(16)
        for r in range(4):
            m=400//len(alive)
            s=rng.binomial(m,mus[alive])+rng.random(len(alive))*1e-3
            keep=np.argsort(-s)[:len(alive)//2]
            alive=alive[keep]
        ok+= alive[0]==0
    return ok/reps
print("uniform P(best)=",uniform(200000))
print("SH P(best)=",sh(100000))
