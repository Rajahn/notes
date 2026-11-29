import numpy as np
rng=np.random.default_rng(3)
k=20;n=200;m0=0.78;tau=0.015;R=100000
mu=rng.normal(m0,tau,(R,k)); mu=np.clip(mu,0,1)
obs=rng.binomial(n,mu)/n
j=obs.argmax(1); idx=np.arange(R)
sel_obs=obs[idx,j]; sel_true=mu[idx,j]
s2=(obs*(1-obs)/n).mean(1)
mhat=obs.mean(1); t2=np.maximum(0,obs.var(1,ddof=1)-s2)
B=t2/(t2+s2)
shr=mhat+B*(sel_obs-mhat)
s2o=m0*(1-m0)/n; Bo=tau**2/(tau**2+s2o)
shro=m0+Bo*(sel_obs-m0)
print('sigma',np.sqrt(s2o),'B oracle',Bo,'mean Bhat',B.mean(), 'frac B=0',(t2==0).mean())
print('obs-true',(sel_obs-sel_true).mean(),'shr-true',(shr-sel_true).mean(),'oracle shr-true',(shro-sel_true).mean())
print('mean sel_obs',sel_obs.mean(),'sel_true',sel_true.mean(),'best true',mu.max(1).mean(),'avg true',mu.mean())
print('rmse obs',np.sqrt(((sel_obs-sel_true)**2).mean()),'rmse shr',np.sqrt(((shr-sel_true)**2).mean()),'rmse oracle',np.sqrt(((shro-sel_true)**2).mean()))
# one concrete instance for text
r=5
print(np.round(np.sort(obs[r])[::-1],3), 'true sel',mu[r,j[r]],'mhat',mhat[r],'t2',t2[r],'s2',s2[r],'B',B[r],'shr',shr[r])
