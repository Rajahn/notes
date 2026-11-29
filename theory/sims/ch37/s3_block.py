import numpy as np
def mk(n,k0,k1,overlap):
    y0=np.zeros(n,int); y1=np.zeros(n,int)
    y0[:k0]=1; y1[:overlap]=1; extra=k1-overlap; y1[k0:k0+extra]=1
    return y0,y1
f0,f1=mk(280,14,11,9); s0,s1=mk(120,60,42,36)
def neyman(y1,y0,n1):
    n=len(y1);n0=n-n1
    S1=np.var(y1,ddof=1);S0=np.var(y0,ddof=1);St=np.var(y1-y0,ddof=1)
    return S1/n1+S0/n0-St/n
Y0=np.concatenate([s0,f0]);Y1=np.concatenate([s1,f1])
Vcr=neyman(Y1,Y0,200)
Vs=neyman(s1,s0,60);Vf=neyman(f1,f0,140)
Vbr=(120/400)**2*Vs+(280/400)**2*Vf
print('ATE',(Y1-Y0).mean(),'CR var',Vcr,'sd',np.sqrt(Vcr),'BR var',Vbr,'sd',np.sqrt(Vbr),'ratio',Vbr/Vcr)
# simulate block randomization to confirm
rng=np.random.default_rng(37)
R=100000;est=np.empty(R)
for r in range(R):
    ws=np.zeros(120,bool);ws[rng.choice(120,60,replace=False)]=True
    wf=np.zeros(280,bool);wf[rng.choice(280,140,replace=False)]=True
    es=s1[ws].mean()-s0[~ws].mean(); ef=f1[wf].mean()-f0[~wf].mean()
    est[r]=0.3*es+0.7*ef
print('sim BR mean',est.mean(),'sd',est.std())
# superpopulation formula check: between-block variance terms
mu1=np.array([s1.mean(),f1.mean()]);mu0=np.array([s0.mean(),f0.mean()]);w=np.array([.3,.7])
b1=np.sum(w*(mu1-w@mu1)**2);b0=np.sum(w*(mu0-w@mu0)**2)
print('between var Y1',b1,'Y0',b0,'gain approx', (b1+b0)/200)
# small-sample: 40 cases, 12 seafood 28 fruit: CR may leave seafood unbalanced
# probability that with n=40, n1=20 CR, seafood split as extreme as <=3 in one group
from scipy.stats import hypergeom
rv=hypergeom(40,12,20)
print('P(seafood in treat <=3 or >=9)',rv.cdf(3)+rv.sf(8))
print('P(seafood in treat <=4 or >=8)',rv.cdf(4)+rv.sf(7))
