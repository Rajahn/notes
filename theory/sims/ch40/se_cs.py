"""Successive elimination with (a) union-bound Hoeffding radius (b) normal-mixture confidence sequence radius."""
import numpy as np, math
from scipy.stats import binom
rng=np.random.default_rng(5)
mu=np.array([0.90,0.80,0.75,0.70,0.60]); K=5; delta=0.05
def r_ub(u): return np.sqrt(np.log(4*K*u**2/delta)/(2*u))
rho=float(__import__('sys').argv[1]) if len(__import__('sys').argv)>1 else 100.0
def r_mix(u):
    a=delta/K; V=u/4; return np.sqrt((V+rho)*np.log((V+rho)/(rho*a*a)))/u
def se(radius,R=4000):
    S=np.zeros((R,K)); alive=np.ones((R,K),bool); t=0; pulls=np.zeros((R,K)); err=np.zeros(R,bool); done=np.zeros(R,bool)
    while not done.all():
        t+=1
        x=(rng.random((R,K))<mu)&alive
        S+=x; pulls+=alive&(~done[:,None])
        m=np.where(alive,S/t,-np.inf); best=m.max(1,keepdims=True)
        kill=alive&(best-m>2*radius(t))
        alive&=~kill
        newdone=(~done)&(alive.sum(1)==1)
        err|=newdone&(~alive[:,0]); done|=newdone
    tot=pulls.sum(1)
    return tot.mean(), np.median(tot), np.percentile(tot,[10,90]), err.mean(), pulls.mean(0).round(0)
print("SE ub", se(r_ub))
print("SE mix rho",rho, se(r_mix))
for u in [100,1000,4000]: print(u, r_ub(u), r_mix(u))
