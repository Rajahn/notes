import numpy as np
rng=np.random.default_rng(7)
def e_true(u1,u2): return 0.2+0.3*u1+0.4*u2
def m0(u1,u2): return 0.05+0.10*u1+0.30*u2
def m1(u1,u2): return m0(u1,u2)-0.05-0.10*u2
# true ATE
cells=[(a,b) for a in (0,1) for b in (0,1)]
ate=np.mean([m1(a,b)-m0(a,b) for a,b in cells]); print("ATE",ate)
print("e cells",{c:e_true(*c) for c in cells})
def cellmeans(keys,W,Y,arm):
    out={}
    for k in set(keys):
        m=(keys==k)&(W==arm)
        out[k]=Y[m].mean()
    return np.array([out[k] for k in keys])
def fit_e(keys,W):
    out={k:W[keys==k].mean() for k in set(keys)}
    return np.array([out[k] for k in keys])
n=2000;R=4000
res={k:[] for k in ['naive','reg_ok','reg_bad','ipw_ok','ipw_bad','aipw_ok_ok','aipw_badmu_oke','aipw_okmu_bade','aipw_bad_bad']}
for r in range(R):
    u1=rng.integers(0,2,n); u2=rng.integers(0,2,n)
    W=(rng.random(n)<e_true(u1,u2)).astype(int)
    Y0=(rng.random(n)<m0(u1,u2)).astype(int)
    Y1=(rng.random(n)<m1(u1,u2)).astype(int)
    Y=np.where(W==1,Y1,Y0)
    kfull=u1*2+u2; kbad=u1
    mu1_ok=cellmeans(kfull,W,Y,1); mu0_ok=cellmeans(kfull,W,Y,0)
    mu1_bad=cellmeans(kbad,W,Y,1); mu0_bad=cellmeans(kbad,W,Y,0)
    e_ok=fit_e(kfull,W); e_bad=fit_e(kbad,W)
    res['naive'].append(Y[W==1].mean()-Y[W==0].mean())
    res['reg_ok'].append(np.mean(mu1_ok-mu0_ok))
    res['reg_bad'].append(np.mean(mu1_bad-mu0_bad))
    for nm,e in (('ipw_ok',e_ok),('ipw_bad',e_bad)):
        res[nm].append(np.mean(W*Y/e-(1-W)*Y/(1-e)))
    def aipw(mu1,mu0,e):
        return np.mean(mu1-mu0+W*(Y-mu1)/e-(1-W)*(Y-mu0)/(1-e))
    res['aipw_ok_ok'].append(aipw(mu1_ok,mu0_ok,e_ok))
    res['aipw_badmu_oke'].append(aipw(mu1_bad,mu0_bad,e_ok))
    res['aipw_okmu_bade'].append(aipw(mu1_ok,mu0_ok,e_bad))
    res['aipw_bad_bad'].append(aipw(mu1_bad,mu0_bad,e_bad))
for k,v in res.items():
    v=np.array(v); print(f"{k:16s} mean {v.mean():.4f} bias {v.mean()-ate:+.4f} sd {v.std():.4f}")
