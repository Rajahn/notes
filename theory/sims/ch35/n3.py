import numpy as np
rng=np.random.default_rng(35)
# finite population N=400: 120 seafood, 280 fruit
N=400; x=np.array([1]*120+[0]*280)
# potential outcomes: deterministic counts
# fruit: Y0 rate 0.05 (14 of 280), Y1 0.04 (~11); seafood Y0 0.30 (36/120), Y1 0.18 (~22)
def mk(n,k0,k1,overlap):
    y0=np.zeros(n,int); y1=np.zeros(n,int)
    y0[:k0]=1
    # y1: first 'overlap' of those with y0=1 keep 1, plus extra
    y1[:overlap]=1
    extra=k1-overlap
    y1[k0:k0+extra]=1
    return y0,y1
f0,f1=mk(280,14,11,9)
s0,s1=mk(120,60,42,36)
Y0=np.concatenate([s0,f0]); Y1=np.concatenate([s1,f1])
ate=(Y1-Y0).mean(); print("ATE",ate, "seafood",(s1-s0).mean(),"fruit",(f1-f0).mean())
R=200000; n1=200
dim=np.empty(R); ps=np.empty(R)
for r in range(R):
    W=np.zeros(N,bool); W[rng.choice(N,n1,replace=False)]=True
    Y=np.where(W,Y1,Y0)
    dim[r]=Y[W].mean()-Y[~W].mean()
    est=0
    for g in (0,1):
        m=(x==g)
        est+= m.mean()*(Y[W&m].mean()-Y[~W&m].mean())
    ps[r]=est
print("DIM mean,sd",dim.mean(),dim.std(),"PS mean,sd",ps.mean(),ps.std(),"var ratio",ps.var()/dim.var())
