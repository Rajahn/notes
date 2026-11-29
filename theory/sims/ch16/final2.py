import numpy as np
from math import comb, exp, log
from gibbs import gibbs
def err(m,p):
    q=1-p; return sum(comb(m,k)*p**k*q**(m-k) for k in range(0,(m-1)//2+1))
print('p=.8 errs',[(m,round(err(m,.8),4),round(exp(-2*m*.09),3)) for m in [1,3,5,7,9,11,13,15]])
print('p=.6',[(m,round(err(m,.6),4)) for m in [1,3,5,11,21]])
L=np.array([(1,1,1),(1,1,1),(1,1,1),(1,0,1),(0,1,1),(0,0,1),(0,0,1),(0,1,0),(0,0,0),(0,0,0)])
res=[]
for seed in [0,1]:
    Ys,S,Yd=gibbs(L,T=22000,burn=2000,seed=seed); res.append(Ys.mean(0))
    print('seed',seed,np.round(Ys.mean(0),3))
    for k,nm in enumerate(['sensA','sensB','sensC','specA','specB','specC','pi']):
        print('  ',nm,round(S[:,k].mean(),3),np.round(np.percentile(S[:,k],[2.5,97.5]),2))
    # posterior prob item5 per-sample prob distribution: interval of P(Y5=1|params)
    print('  item5 cond prob interval',np.round(np.percentile(Ys[:,4],[2.5,50,97.5]),3))
    print('  P(sensA+specA > sensC+specC)', ( (S[:,0]+S[:,3])>(S[:,2]+S[:,5]) ).mean())
g=np.mean(res,0); print('avg',np.round(g,3), 'maxdiff',np.abs(res[0]-res[1]).max())
D=np.array([1,1,1,1,0,0,1,0,0,0]); mv=(L.sum(1)>=2).astype(int)
print('D vs MV',(D==mv).mean(),'soft',np.mean(np.where(D==1,g,1-g)),'ceiling',np.mean(np.maximum(g,1-g)))
# A vs soft
for j in range(3):
    print('ann',j,'vs MV',(L[:,j]==mv).mean(),'soft',round(np.mean(np.where(L[:,j]==1,g,1-g)),3))
