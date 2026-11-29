import numpy as np
rng=np.random.default_rng(4)
class Thresholdout:
    def __init__(s,T,sigma,B):
        s.T=T;s.sig=sigma;s.B=B;s.That=T+rng.laplace(0,2*sigma);s.over=0
    def q(s,vtr,vho):
        if s.B<1: return None
        eta=rng.laplace(0,4*s.sig)
        if abs(vho-vtr)>s.That+eta:
            s.B-=1;s.over+=1;s.That=s.T+rng.laplace(0,2*s.sig)
            return vho+rng.laplace(0,s.sig)
        return vtr
def experiment(n,d,ms,mech,T=0.04,sigma=0.01,B=10**9,reps=20):
    out={m:[] for m in ms}
    for _ in range(reps):
        Xtr=rng.standard_normal((n,d),dtype=np.float32);ytr=rng.choice([-1,1],n)
        Xho=rng.standard_normal((n,d),dtype=np.float32);yho=rng.choice([-1,1],n)
        Xf=rng.standard_normal((n,d),dtype=np.float32);yf=rng.choice([-1,1],n)
        ctr=Xtr.T@ytr/n; cho=Xho.T@yho/n
        if mech=="naive": ans=cho.copy(); M=None
        else:
            M=Thresholdout(T,sigma,B); ans=np.array([M.q(ctr[j],cho[j]) for j in range(d)],dtype=float)
        thr=1/np.sqrt(n)
        ok=(np.abs(ctr)>thr)&(np.abs(ans)>thr)&(np.sign(ctr)==np.sign(ans))
        idx=np.where(ok)[0]; idx=idx[np.argsort(-np.abs(ctr[idx]))]
        for m in ms:
            sel=idx[:m]; w=np.sign(ctr[sel])
            acc=lambda X,y: (np.sign(X[:,sel]@w)==y).mean()
            atr,aho,af=acc(Xtr,ytr),acc(Xho,yho),acc(Xf,yf)
            rep=aho if M is None else M.q(atr,aho)
            out[m].append((atr,aho,rep,af,len(idx), 0 if M is None else M.over))
    for m in ms:
        a=np.array(out[m]).mean(0); print(mech,m,np.round(a,3))
ms=[10,20,50,100,200]




experiment(10000,2000,[10,50,100,200],"thr",T=0.04,sigma=0.005,reps=20)
experiment(10000,2000,[10,50,100,200],"thr",T=0.03,sigma=0.0025,reps=20)
