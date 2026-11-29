import numpy as np
rng=np.random.default_rng(5)
class Thresholdout:
    def __init__(s,T,sigma):
        s.T=T;s.sig=sigma;s.That=T+rng.laplace(0,2*sigma);s.over=0
    def q(s,vtr,vho):
        eta=rng.laplace(0,4*s.sig)
        if abs(vho-vtr)>s.That+eta:
            s.over+=1;s.That=s.T+rng.laplace(0,2*s.sig)
            return vho+rng.laplace(0,s.sig)
        return vtr
n,d=10000,2000; ms=[10,50,100,200]; T,sig=0.04,0.01; reps=50
R={(mech,m):[] for mech in ["naive","thr"] for m in ms}
for r in range(reps):
    Xtr=rng.standard_normal((n,d),dtype=np.float32);ytr=rng.choice([-1,1],n)
    Xho=rng.standard_normal((n,d),dtype=np.float32);yho=rng.choice([-1,1],n)
    Xf=rng.standard_normal((n,d),dtype=np.float32);yf=rng.choice([-1,1],n)
    ctr=Xtr.T@ytr/n; cho=Xho.T@yho/n
    for mech in ["naive","thr"]:
        if mech=="naive": ans=cho.copy(); M=None
        else: M=Thresholdout(T,sig); ans=np.array([M.q(ctr[j],cho[j]) for j in range(d)])
        thr=1/np.sqrt(n)
        ok=(np.abs(ctr)>thr)&(np.abs(ans)>thr)&(np.sign(ctr)==np.sign(ans))
        idx=np.where(ok)[0]; idx=idx[np.argsort(-np.abs(ctr[idx]))]
        for m in ms:
            sel=idx[:m]; w=np.sign(ctr[sel])
            acc=lambda X,y: (np.sign(X[:,sel]@w)==y).mean()
            atr,aho,af=acc(Xtr,ytr),acc(Xho,yho),acc(Xf,yf)
            rep=aho if M is None else M.q(atr,aho)
            R[(mech,m)].append((atr,aho,rep,af,len(idx),0 if M is None else M.over))
for k,v in R.items():
    a=np.array(v); print(k,"train %.3f hold %.3f reported %.3f fresh %.3f nsel %.0f over %.0f | sd rep %.3f"%(*a.mean(0),a[:,2].std()))
