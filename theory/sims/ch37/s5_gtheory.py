import numpy as np
rng=np.random.default_rng(370)
sc,sr,se=4.0,0.5,1.0
def est(X):
    nc,nr=X.shape
    m=X.mean(); mi=X.mean(1); mj=X.mean(0)
    MSc=nr*np.sum((mi-m)**2)/(nc-1)
    MSr=nc*np.sum((mj-m)**2)/(nr-1)
    res=X-mi[:,None]-mj[None,:]+m
    MSe=np.sum(res**2)/((nc-1)*(nr-1))
    vc=(MSc-MSe)/nr; vr=(MSr-MSe)/nc; ve=MSe
    return vc,vr,ve
print('true Phi1',sc/(sc+sr+se),'Erho1',sc/(sc+se),'Phi2',sc/(sc+(sr+se)/2),'Phi3',sc/(sc+(sr+se)/3))
R=4000
for nc,nr in [(300,2),(200,3),(150,4),(100,6),(60,10),(30,20)]:
    out=[]
    for r in range(R):
        X=rng.normal(0,np.sqrt(sc),(nc,1))+rng.normal(0,np.sqrt(sr),(1,nr))+rng.normal(0,np.sqrt(se),(nc,nr))
        vc,vr,ve=est(X)
        vr0=max(vr,0)
        phi=vc/(vc+vr0+ve); er=vc/(vc+ve)
        out.append((vc,vr,ve,phi,er))
    o=np.array(out)
    print(nc,nr,'sd vc %.3f sd vr %.3f P(vr<0) %.3f sd ve %.3f | Phi mean %.3f sd %.3f | Erho sd %.3f'%(o[:,0].std(),o[:,1].std(),np.mean(o[:,1]<0),o[:,2].std(),o[:,3].mean(),o[:,3].std(),o[:,4].std()))
