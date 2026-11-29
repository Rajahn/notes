import numpy as np, sys
from sim3 import *
rng=np.random.default_rng(7)
F,c,t,hidden=make_pool(rng)
L=np.exp(rng.normal(0,0.6,len(c)))*np.where(F[:,1]==1,2.0,1.0); cost=0.05+0.10*L
reps=200; tau=1; init=10
ks=[];fs=[];ta=[];rare=[];dmq=[]
for r in range(reps):
    g_=np.random.default_rng(1000+r)
    N=len(c); nS=np.zeros(len(cells)); nB=np.zeros(len(cells)); asked=np.zeros(N,bool)
    for k in range(400):
        if k<init:
            cand=np.flatnonzero(~asked); j=cand[g_.integers(len(cand))]
        else:
            err=Pf@nB+Pn@nS; R=err<=err.min()+tau
            votes=P[R].mean(0); dis=np.minimum(votes,1-votes)
            score=dis[c].copy(); score[asked]=-1; best=score.max()
            if best<=0: break
            cand=np.flatnonzero(score==best); j=cand[g_.integers(len(cand))]
        asked[j]=True
        if t[j]: nS[c[j]]+=1
        else: nB[c[j]]+=1
    err=Pf@nB+Pn@nS; i=np.flatnonzero(err==err.min())[0]; g=P[i][c]
    ks.append(asked.sum()); fs.append((g==t).mean()); ta.append((g[asked]==t[asked]).mean())
    rare.append(((F[asked,0]==0)&(F[asked,1]==1)).mean())
ks=np.array(ks);fs=np.array(fs);ta=np.array(ta)
print('stop k median',np.median(ks),'mean',ks.mean(),'p10,p90',np.percentile(ks,[10,90]))
print('pool fid at stop mean',fs.mean(),'min',fs.min(),'frac==0.951',(np.abs(fs-0.951)<1e-9).mean(), 'frac>=0.948',(fs>=0.948).mean())
print('agreement on queried mean',ta.mean(),'median',np.median(ta))
print('rare cell share among queried',np.mean(rare),'vs pool',((F[:,0]==0)&(F[:,1]==1)).mean())
print('diff ta-fs mean',(ta-fs).mean(), 'p10 p90',np.percentile(ta-fs,[10,90]))
bad=np.flatnonzero(fs<0.948)
print('bad runs',bad, fs[bad], ta[bad], ks[bad])
