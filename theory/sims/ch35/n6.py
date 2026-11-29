import numpy as np
rng=np.random.default_rng(11)
def e_true(u1,u2): return 0.2+0.3*u1+0.3*u2
def m0(u1,u2): return 0.06+0.10*u1+0.30*u2
def m1(u1,u2): return m0(u1,u2)-0.05-0.10*u2
cells=[(a,b) for a in (0,1) for b in (0,1)]
ate=np.mean([m1(a,b)-m0(a,b) for a,b in cells])
# exact population limits
P=0.25
Et=sum(P*e_true(*c) for c in cells)
EY1_T=sum(P*e_true(*c)*m1(*c) for c in cells)/Et
EY0_C=sum(P*(1-e_true(*c))*m0(*c) for c in cells)/(1-Et)
print("ATE",ate,"P(W=1)",Et,"naive limit",EY1_T-EY0_C)
# AIPW with mu = arm means (constant c1,c0), e true: E[c1-c0 + W(Y-c1)/e - (1-W)(Y-c0)/(1-e)] = E[m1]-E[m0]
# with mu true, e const=0.5: E[m1-m0 + W(Y-m1)/0.5 ...] = E[m1-m0] + 0
# both bad: c1-c0 + E[W(Y-c1)]/0.5 - E[(1-W)(Y-c0)]/0.5 ; with c1=E[Y|W=1], E[W(Y-c1)]=0 -> naive
def cm(keys,W,Y,arm):
    out={k:Y[(keys==k)&(W==arm)].mean() for k in set(keys)}
    return np.array([out[k] for k in keys])
n=2000;R=4000
names=['naive','reg_ok','ipw_ok(known e)','hajek_ok','aipw ok/ok','aipw badmu/oke','aipw okmu/bade','aipw bad/bad']
res={k:[] for k in names}
for r in range(R):
    u1=rng.integers(0,2,n); u2=rng.integers(0,2,n)
    e=e_true(u1,u2)
    W=(rng.random(n)<e).astype(int)
    Y=np.where(W==1,(rng.random(n)<m1(u1,u2)),(rng.random(n)<m0(u1,u2))).astype(int)
    k=u1*2+u2
    mu1=cm(k,W,Y,1); mu0=cm(k,W,Y,0)
    c1=np.full(n,Y[W==1].mean()); c0=np.full(n,Y[W==0].mean())
    eb=np.full(n,0.5)
    A=lambda a1,a0,ee: np.mean(a1-a0+W*(Y-a1)/ee-(1-W)*(Y-a0)/(1-ee))
    res['naive'].append(c1[0]-c0[0])
    res['reg_ok'].append(np.mean(mu1-mu0))
    res['ipw_ok(known e)'].append(np.mean(W*Y/e-(1-W)*Y/(1-e)))
    res['hajek_ok'].append(np.sum(W*Y/e)/np.sum(W/e)-np.sum((1-W)*Y/(1-e))/np.sum((1-W)/(1-e)))
    res['aipw ok/ok'].append(A(mu1,mu0,e))
    res['aipw badmu/oke'].append(A(c1,c0,e))
    res['aipw okmu/bade'].append(A(mu1,mu0,eb))
    res['aipw bad/bad'].append(A(c1,c0,eb))
for kk,v in res.items():
    v=np.array(v); print(f"{kk:18s} mean {v.mean():+.4f} bias {v.mean()-ate:+.4f} sd {v.std():.4f}")
