"""Label-permutation null: how large an x/0/0 rule does pure chance produce in each search class?
Fire rates are assumptions (stated below); labels are permuted, so every admitted rule is spurious."""
import numpy as np, itertools, math, sys, time
seed=int(sys.argv[1]); reps=int(sys.argv[2]); rng=np.random.default_rng(seed)
n=661; PI=np.array([.27,.43,.30]); K,R,V=9,13,11
COMB=[c for s in range(4) for c in itertools.combinations(range(V),s)]
res={k:[] for k in ('prereg3','single','single+veto','pairs','pairs+veto')}; cnt2=[];cnt5=[]
for r in range(reps):
    y=rng.choice(3,n,p=PI)
    ease=rng.gamma(1.2,1/1.2,n)                                   # correlated 'busy photo' effect
    rate=np.exp(rng.uniform(np.log(.008),np.log(.10),K*R))         # core fire rates 0.8%..10%
    X=rng.random((n,K*R))<np.clip(rate[None]*ease[:,None],0,.9)
    vt=rng.random((n,V))<rng.uniform(.05,.35,V)[None]
    best={k:0 for k in res}; c2=c5=0
    for i,c in enumerate(COMB):
        ok=~vt[:,list(c)].any(1) if c else np.ones(n,bool)
        T=[(lambda A:(A.T@A).round())(X[ok&(y==l)].astype(np.float32)) for l in range(3)]
        clean=(T[1]==0)&(T[0]>=.9*(T[0]+T[1]+T[2]))
        tp=np.where(clean,T[0],0); d=np.diag(tp); off=tp[np.triu_indices(K*R,1)]
        if i==0:
            best['prereg3']=max(best['prereg3'],d[:3].max()); best['single']=d.max(); best['pairs']=off.max()
        best['single+veto']=max(best['single+veto'],d.max()); best['pairs+veto']=max(best['pairs+veto'],off.max())
        c2+=int((off>=2).sum()); c5+=int((off>=5).sum())
    for k in res: res[k].append(int(best[k]))
    cnt2.append(c2);cnt5.append(c5)
print('permuted-label worlds',reps,'| spurious pair rules passing: min_tp2 median',int(np.median(cnt2)),' min_tp5 median',int(np.median(cnt5)))
for k in res:
    print('%-12s 95%% quantile of best clean TP: %d'%(k,np.quantile(res[k],.95,method='higher')))
