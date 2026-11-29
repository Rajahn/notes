import numpy as np, math
import vsim
from vsim import sim
for mus in [np.array([0.9,0.87,0.7]),np.array([0.9,0.85,0.7])]:
    vsim.mu=mus; vsim.D=mus.max()-mus
    for pol in ['unif','ucb','ts']:
        T=1000
        reg,N,_=sim(pol,T,4000,seed=11); S=sim.S
        with np.errstate(invalid='ignore',divide='ignore'): m=np.where(N>0,S/N,-1)
        rec=m.argmax(1)
        print(mus,pol,'regret %.1f'%reg.mean(),'P(wrong rec) %.4f'%(rec!=0).mean(),'simple regret %.4f'%(vsim.D[rec].mean()),'meanN',N.mean(0))
