import numpy as np
from scipy.stats import norm
rng=np.random.default_rng(38)
m,m1,mu,a,R=200,20,3.0,0.05,20000
H=sum(1/k for k in range(1,m+1))
def bh_k(ps,q):
    s=np.sort(ps); idx=np.nonzero(s<=q*np.arange(1,m+1)/m)[0]
    return 0 if len(idx)==0 else s[idx[-1]]
res={k:[] for k in ['raw','bonf','holm','bh','by']}
for r in range(R):
    z=rng.standard_normal(m); z[:m1]+=mu
    p=norm.sf(z)
    alt=np.zeros(m,bool); alt[:m1]=True
    rej={}
    rej['raw']=p<=a
    rej['bonf']=p<=a/m
    o=np.argsort(p); h=np.zeros(m,bool)
    for j,i in enumerate(o):
        if p[i]<=a/(m-j): h[i]=True
        else: break
    rej['holm']=h
    t=bh_k(p,a); rej['bh']=p<=t if t>0 else np.zeros(m,bool)
    t=bh_k(p,a/H); rej['by']=p<=t if t>0 else np.zeros(m,bool)
    for k,v in rej.items():
        Rn=v.sum(); V=(v&~alt).sum()
        res[k].append((Rn,V,V/max(Rn,1),V>=1,(v&alt).sum()))
for k,v in res.items():
    v=np.array(v,float); print(k,'R=%.2f V=%.2f FDR=%.3f FWER=%.3f power=%.3f'%(v[:,0].mean(),v[:,1].mean(),v[:,2].mean(),v[:,3].mean(),v[:,4].mean()/m1))
print('H200',H, 'pi0 a', (m-m1)/m*a)
print('single test power at a/m:', norm.sf(norm.isf(a/m)-mu), 'at a:',norm.sf(norm.isf(a)-mu))
