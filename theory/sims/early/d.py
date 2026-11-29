import numpy as np
from math import comb, sqrt
N,K,n=300,102,100
def pmf(k): return comb(K,k)*comb(N-K,n-k)/comb(N,n)
p_ge=sum(pmf(k) for k in range(42,min(K,n)+1))
print("one-sided P(X>=42)",p_ge)
# two-sided via |diff|
obs=42/100-60/200
tot=0
for k in range(0,n+1):
    if k>K or n-k>N-K: continue
    d=k/100-(K-k)/200
    if abs(d)>=abs(obs)-1e-12: tot+=pmf(k)
print("two-sided",tot, "obs diff",obs)
rng=np.random.default_rng(1)
pool=np.array([1]*K+[0]*(N-K))
B=9999; cnt=0
for _ in range(B):
    rng.shuffle(pool); d=pool[:100].mean()-pool[100:].mean()
    if abs(d)>=abs(obs)-1e-12: cnt+=1
print("MC p",(cnt+1)/(B+1))
# normal approx z
p=K/N; se=sqrt(p*(1-p)*(1/100+1/200)); print("z",obs/se)
# control chart
p0=0.30; m=400; s=sqrt(p0*(1-p0)/m); print("sigma",s,"band",p0-3*s,p0+3*s)
# AUC domain classifier category only
ps,qs=0.1,0.5
auc=qs*(1-ps)+0.5*(qs*ps+(1-qs)*(1-ps)); print("AUC",auc)
for qs in [0.1,0.15,0.9]:
    print(qs, qs*(1-ps)+0.5*(qs*ps+(1-qs)*(1-ps)))
# TV
print("TV", abs(0.9-0.5))
