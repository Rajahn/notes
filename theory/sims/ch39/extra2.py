import numpy as np, math
from vsim import sim
mu=np.array([0.9,0.8,0.7])
for pol in ['ucb','ts','greedy','unif']:
    for T in [1000,10000]:
        reg,N,_=sim(pol,T,4000,seed=7); S=sim.S
        with np.errstate(invalid='ignore'): m=S/N
        bias=np.nanmean(m,0)-mu
        # recommendation: highest empirical mean / most pulled
        rec_mean=np.nanargmax(np.where(N>0,m,-1),1); rec_pull=N.argmax(1)
        print(pol,T,'regret %.1f'%reg.mean(),'bias',np.round(bias,4),'P(rec mean wrong)',(rec_mean!=0).mean(),'P(rec mostpulled wrong)',(rec_pull!=0).mean(),'meanN',N.mean(0))
