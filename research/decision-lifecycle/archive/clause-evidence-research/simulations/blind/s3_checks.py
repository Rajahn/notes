import numpy as np, s3, time
rng=np.random.default_rng(11)
# 1) validity: crossing rate when the mean payoff is exactly zero (p wrong = 1/12), many steps
for nh,ns in ((200,20000),(2000,6000),(20000,600)):
    c=0
    for s in range(ns):
        w=rng.random(nh)<1/12; x=np.where(w,np.where(rng.random(nh)<.5,1,2),0)
        c+=np.isfinite(s3.first_cross(x,np.arange(nh)))
    print('null p=1/12, hits',nh,'crossing rate %.4f'%(c/ns),'+-%.4f'%np.sqrt(c/ns*(1-c/ns)/ns))
# supermartingale factor check: E[1+lam X] at the null mean
p=1/12; print('E[factor] at null, min/max over lam', *(np.array([1-p,p/2,p/2])@np.exp(s3.LOGT)[[0,1,2]])[[0,-1]])
# hits needed to prove for constant error rates
for p in (0.,.005,.01,.02,.03,.04,.05,.06):
    q=[]
    for s in range(300):
        nh=6000; w=rng.random(nh)<p; x=np.where(w,np.where(rng.random(nh)<.5,1,2),0); q.append(s3.first_cross(x,np.arange(1,nh+1)))
    q=np.array(q); print('wrong rate',p,'hits to proof: median',np.median(q),'10-90%%: %s'%np.percentile(q,[10,90]))
# 2) quadrature vs Monte Carlo for region values
for err in (0,.5):
    b=np.array([0.,.7,np.log(10)]); A,B=s3.region_value(b,err)
    n=2000000; e0=np.clip(10**rng.normal(s3.MU,s3.SD,n),1e-4,.5); e=e0 if err==0 else np.clip(e0*10**rng.normal(0,err,n),1e-4,.5)
    for i,bb in enumerate(b):
        od=e0/(1-e0)*np.exp(bb); p=od/(1+od)
        print('err',err,'b %.2f'%bb,'A quad',np.round([A[0][i],A[1][i],A[2][i]],4),'MC',np.round([((1-p)*(e<=.05)).mean(),((1-12*p)*(e<=.05)).mean(),(e<=.05).mean()],4))
        for k,(lo,hi) in enumerate(s3.BANDS):
            m=(e>lo)&(e<=hi); print('    band',k,np.round([B[k][0][i],B[k][1][i],B[k][2][i]],4),np.round([((1-p)*m).mean(),((1-12*p)*m).mean(),m.mean()],4))
