import numpy as np
from scipy import stats
def ols(X,y):
    n,p=X.shape
    Xc=np.column_stack([np.ones(n),X])
    beta,res,rk,sv=np.linalg.lstsq(Xc,y,rcond=None)
    r=y-Xc@beta
    df=n-p-1
    s2=r@r/df
    cov=s2*np.linalg.inv(Xc.T@Xc)
    t=beta/np.sqrt(np.diag(cov))
    pv=2*stats.t.sf(np.abs(t),df)
    tss=((y-y.mean())**2).sum()
    R2=1-(r@r)/tss
    F=(R2/p)/((1-R2)/df)
    Fp=stats.f.sf(F,p,df)
    return pv[1:],R2,Fp
rng=np.random.default_rng(1)
n,p=100,50
reps=2000
out=[]
for _ in range(reps):
    X=rng.standard_normal((n,p)); y=rng.standard_normal(n)
    pv,R2,Fp=ols(X,y)
    keep=pv<0.25
    k=keep.sum(); s1=(pv<0.05).sum()
    pv2,R22,Fp2=ols(X[:,keep],y)
    out.append((k,s1,R2,Fp,(pv2<0.05).sum(),R22,Fp2))
o=np.array(out)
print("mean kept",o[:,0].mean(),"sig first",o[:,1].mean(),"R2 first",o[:,2].mean(),"F p<.05 first",(o[:,3]<0.05).mean())
print("sig second",o[:,4].mean(),"R2 second",o[:,5].mean(),"F p<.05 second",(o[:,6]<0.05).mean(),"median Fp2",np.median(o[:,6]))
print("frac second with >=1 sig", (o[:,4]>=1).mean(), "frac sig among kept", o[:,4].sum()/o[:,0].sum())
print("median sig second",np.median(o[:,4]), "quantiles kept",np.percentile(o[:,0],[10,50,90]))
# data splitting
out2=[]
for _ in range(reps):
    X=rng.standard_normal((n,p)); y=rng.standard_normal(n)
    # screen on first half: 50 obs with 50 features -> can't fit all; screen by marginal correlation p-value
    A=slice(0,50);B=slice(50,100)
    # marginal screening on first half
    r=np.array([stats.pearsonr(X[A,j],y[A])[1] for j in range(p)])
    keep=r<0.25
    if keep.sum()==0: out2.append((0,0,1));continue
    pv2,R22,Fp2=ols(X[B][:,keep],y[B])
    out2.append((keep.sum(),(pv2<0.05).sum(),Fp2))
o2=np.array(out2)
print("split: kept",o2[:,0].mean(),"sig",o2[:,1].mean(),"frac sig among kept",o2[:,1].sum()/o2[:,0].sum(),"F p<.05",(o2[:,2]<0.05).mean())
# full-data marginal screening (same as split but on full data) for comparison
out3=[]
for _ in range(reps):
    X=rng.standard_normal((n,p)); y=rng.standard_normal(n)
    r=np.array([stats.pearsonr(X[:,j],y)[1] for j in range(p)])
    keep=r<0.25
    pv2,R22,Fp2=ols(X[:,keep],y)
    out3.append((keep.sum(),(pv2<0.05).sum(),Fp2,R22))
o3=np.array(out3)
print("marg full: kept",o3[:,0].mean(),"sig",o3[:,1].mean(),"frac",o3[:,1].sum()/o3[:,0].sum(),"F p<.05",(o3[:,2]<0.05).mean(),"R2",o3[:,3].mean())
