import numpy as np
from scipy.optimize import minimize
f=np.array([0.1,0.3,0.5,0.7,0.9]); n=np.array([60,40,20,30,50]); k=np.array([9,14,10,18,38])
N=n.sum(); o=k/n; ob=k.sum()/N
print("N",N,"pos",k.sum(),"obar",ob, "o",o)
ece=(n*abs(f-o)).sum()/N; print("ECE5",ece)
# one bin
print("1bin conf",(n*f).sum()/N,"ECE1",abs((n*f).sum()/N-ob))
# 2 bins
b1=slice(0,2); b2=slice(2,5)
e2=(abs((n[b1]*f[b1]).sum()-k[b1].sum())+abs((n[b2]*f[b2]).sum()-k[b2].sum()))/N
print("ECE2",e2, (n[b1]*f[b1]).sum()/n[b1].sum(), k[b1].sum()/n[b1].sum(),(n[b2]*f[b2]).sum()/n[b2].sum(), k[b2].sum()/n[b2].sum())
BS=(k*(1-f)**2+(n-k)*f**2).sum()/N
REL=(n*(f-o)**2).sum()/N; RES=(n*(o-ob)**2).sum()/N; UNC=ob*(1-ob)
print("BS",BS,"REL",REL,"RES",RES,"UNC",UNC,"check",REL-RES+UNC)
print("BS const",ob*(1-ob))
# log loss
LL=-(k*np.log(f)+(n-k)*np.log(1-f)).sum()/N; print("LL",LL, "LLconst", -(ob*np.log(ob)+(1-ob)*np.log(1-ob)))
LLiso=-(k*np.log(o)+(n-k)*np.log(1-o)).sum()/N; print("LL iso", LLiso)
s=np.log(f/(1-f)); print("logits",s)
def nll(params):
    a,b=params; p=1/(1+np.exp(-(a*s+b)))
    return -(k*np.log(p)+(n-k)*np.log(1-p)).sum()
r=minimize(nll,[1,0]); a,b=r.x; print("Platt a,b",a,b)
p=1/(1+np.exp(-(a*s+b))); print("Platt p",p, "NLL/N",r.fun/N)
print("Platt ECE",(n*abs(p-o)).sum()/N, "Brier",(k*(1-p)**2+(n-k)*p**2).sum()/N)
def nllT(T):
    p=1/(1+np.exp(-(s/T)))
    return -(k*np.log(p)+(n-k)*np.log(1-p)).sum()
from scipy.optimize import minimize_scalar
rT=minimize_scalar(nllT,bounds=(0.2,5),method='bounded'); T=rT.x; pT=1/(1+np.exp(-s/T))
print("T",T,"pT",pT,"ECE",(n*abs(pT-o)).sum()/N,"Brier",(k*(1-pT)**2+(n-k)*pT**2).sum()/N, "NLL/N",rT.fun/N)
print("iso Brier",(k*(1-o)**2+(n-k)*o**2).sum()/N)
