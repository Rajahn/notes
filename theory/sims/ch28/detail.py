import numpy as np, sim2
from sim2 import *
def oracle(seed):
    rng=np.random.default_rng(seed); U=rng.uniform(0.2,0.6,N_USELESS)
    Ttr,ytr=gen(N_TR,rng,U); Tse,yse=gen(N_SEL,rng,U); Tte,yte=gen(N_TE,rng,U)
    Rtr,Rse,Rte=read(Ttr,rng),read(Tse,rng),read(Tte,rng)
    t=gini_split_tree(Rtr[:,:4],ytr,MAXD)
    L,_=collision(Rtr[:,:4],ytr)
    return (predict(t,Rte[:,:4])==yte).mean(), L, (predict(t,Rtr[:,:4])==ytr).mean()
o=np.array([oracle(s) for s in range(200)]); print("oracle test, trainL, trainacc", o.mean(0))
# Bayes acc with noisy reads approx: simulate large
rng=np.random.default_rng(1); U=rng.uniform(0.2,0.6,N_USELESS)
T,y=gen(200000,rng,U); R=read(T,rng)
keys={}
for row,yy in zip(map(tuple,R[:,:4]),y): keys.setdefault(row,[0,0])[yy]+=1
print("bayes acc noisy reads", sum(max(v) for v in keys.values())/len(y))
keys={}
for row,yy in zip(map(tuple,T[:,:4]),y): keys.setdefault(row,[0,0])[yy]+=1
print("bayes acc true", sum(max(v) for v in keys.values())/len(y))
keys={}
for row,yy in zip(map(tuple,R[:,:1]),y): keys.setdefault(row,[0,0])[yy]+=1
print("bayes acc u1 only noisy", sum(max(v) for v in keys.values())/len(y))
