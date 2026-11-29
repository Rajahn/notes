import numpy as np
from scipy import stats
def logt(t): 
    return -np.inf if (t<=0 or t>=1) else 12*np.log(t)+28*np.log(1-t)
for sd in [0.01,0.1,1.0]:
    rng=np.random.default_rng(1); x=0.9; xs=[]; acc=0; T=21000
    for t in range(T):
        y=x+sd*rng.normal()
        if np.log(rng.random())<logt(y)-logt(x): x=y; acc+=1
        xs.append(x)
    xs=np.array(xs[1000:])
    # lag-1 autocorr, ESS rough
    xc=xs-xs.mean(); ac=[np.dot(xc[:-k],xc[k:])/np.dot(xc,xc) for k in range(1,200)]
    s=0
    for a in ac:
        if a<0.05: break
        s+=a
    ess=len(xs)/(1+2*s)
    print(sd,"acc",acc/T,"mean",xs.mean(),"q",np.quantile(xs,[0.025,0.975]),"P>.25",(xs>0.25).mean(),"lag1",ac[0],"ESS",ess)
print("exact",13/42, stats.beta(13,29).ppf([0.025,0.975]))
# Gibbs sticky
for e in [0.1,0.005]:
    # pi(0,0)=pi(1,1)=(1-2e)/2 ; off diag e
    p_same=((1-2*e)/2)/((1-2*e)/2+e)
    print("e",e,"P(u=v|v)",p_same, "flip prob per half-step",1-p_same)
    rng=np.random.default_rng(2); u,v=0,0; T=20000; us=[]
    for t in range(T):
        u = v if rng.random()<p_same else 1-v
        v = u if rng.random()<p_same else 1-u
        us.append(u)
    us=np.array(us); print(" frac u=1",us.mean(),"switches",(np.diff(us)!=0).sum())
