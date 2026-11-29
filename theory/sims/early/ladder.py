import numpy as np
rng=np.random.default_rng(3)
def ladder_attack(n,k,eta,reps=200):
    res=[]
    for _ in range(reps):
        y=rng.integers(0,2,n); yf=rng.integers(0,2,n)
        U=rng.integers(0,2,(k,n))
        err=(U!=y).mean(1)
        Rb=np.inf; upd=[]
        for t in range(k):
            if err[t]<Rb-eta:
                Rb=np.round(err[t]/eta)*eta; upd.append(t)
        sel=np.zeros(k,bool); sel[upd]=True
        votes=(2*U[sel]-1).sum(0); maj=(votes>0).astype(int); ties=votes==0; maj[ties]=rng.integers(0,2,ties.sum())
        res.append(((maj==y).mean(),(maj==yf).mean(),len(upd),1-Rb, 1-err.min()))
    r=np.array(res); return r.mean(0)
for n,k,eta in [(1000,1000,0.01),(1000,1000,0.02),(1000,1000,0.0)]:
    print(n,k,eta,ladder_attack(n,k,eta))
