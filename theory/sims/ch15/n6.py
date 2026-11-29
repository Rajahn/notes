import numpy as np, itertools
def cohen(a,b,c,d):
    n=a+b+c+d; po=(a+d)/n; pA=(a+b)/n; pB=(a+c)/n; pe=pA*pB+(1-pA)*(1-pB)
    return po,pA,pB,pe,(po-pe)/(1-pe)
for t in [(20,5,10,65),(2,4,4,90),(46,4,4,46),(45,15,25,15),(25,35,5,35)]:
    po,pA,pB,pe,k=cohen(*t); print(t,'po=%.4f pA=%.2f pB=%.2f pe=%.4f k=%.4f'%(po,pA,pB,pe,k))
    a,b,c,d=t; ppos=2*a/(2*a+b+c); pneg=2*d/(2*d+b+c); print('  ppos %.4f pneg %.4f PABAK %.4f'%(ppos,pneg,2*po-1))
# kappa max given marginals for (20,5,10,65)
pA,pB=0.25,0.30; pomax=min(pA,pB)+min(1-pA,1-pB); pe=pA*pB+(1-pA)*(1-pB); print('kmax',(pomax-pe)/(1-pe))
# bootstrap
rng=np.random.default_rng(15)
def boot(t,B=20000):
    a,b,c,d=t; n=sum(t)
    cnt=rng.multinomial(n,np.array(t)/n,size=B)
    ks=[]
    for a,b,c,d in cnt:
        po=(a+d)/n; pA=(a+b)/n; pB=(a+c)/n; pe=pA*pB+(1-pA)*(1-pB)
        ks.append((po-pe)/(1-pe) if pe<1 else np.nan)
    ks=np.array(ks); ks=ks[~np.isnan(ks)]
    return np.percentile(ks,[2.5,97.5]),len(ks)
print(boot((20,5,10,65)))
print(boot((2,4,4,90)))
# asymptotic simple SE (Cohen 1960 approx): sqrt(po(1-po)/(n(1-pe)^2))
po,pA,pB,pe,k=cohen(20,5,10,65); se=np.sqrt(po*(1-po)/(100*(1-pe)**2)); print('approx SE',se, k-1.96*se,k+1.96*se)
# Fleiss & Krippendorff
data=[[1,1,1],[1,1,0],[0,0,0],[1,0,0],[0,0,0]]
def fleiss(data):
    N=len(data); m=len(data[0]); cats=[0,1]
    nij=np.array([[row.count(c) for c in cats] for row in data])
    Pi=(np.sum(nij*(nij-1),axis=1))/(m*(m-1)); Pbar=Pi.mean(); pj=nij.sum(0)/(N*m); Pe=(pj**2).sum()
    return Pi,Pbar,pj,Pe,(Pbar-Pe)/(1-Pe)
print(fleiss(data))
def kripp(data):
    cats=[0,1]; o=np.zeros((2,2))
    for row in data:
        v=[x for x in row if x is not None]; m=len(v)
        if m<2: continue
        for i,j in itertools.permutations(range(m),2): o[v[i],v[j]]+=1/(m-1)
    nc=o.sum(1); n=nc.sum()
    Do=(o[0,1]+o[1,0]); De=(2*nc[0]*nc[1])/(n-1)
    return o,nc,n,1-Do/De
print(kripp(data))
data2=[[1,1,1],[1,1,0],[0,0,0],[1,0,0],[0,0,None]]
print(kripp(data2))
