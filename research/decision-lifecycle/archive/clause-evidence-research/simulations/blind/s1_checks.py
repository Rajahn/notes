import numpy as np, s1
from math import erf, sqrt
Phi=lambda z:.5*(1+erf(z/sqrt(2)))
rng=np.random.default_rng(7)
for sw,fm in [(False,'real'),(True,'real'),(True,'nom')]:
    w=s1.draw_world(rng,sw)
    pat,false,v,y=s1.draw_tickets(rng,w,400000,fm)
    print(sw,fm,'M/N/U',np.round(np.bincount(v)/len(v),4),'patterns|nonM',np.round(np.bincount(pat[pat>=0])/ (pat>=0).sum(),4))
    s=1-false
    err=0
    for j in range(12):
        for val in (0,1):
            m=s[:,w['real'][j]]==val
            err=max(err,abs(y[m,j].mean()-Phi(w['d'][j]*val-w['thr'][j])))
    print('  max |yes rate - Phi| over observers', round(err,4), 'real',w['real'])
    # correlation of latent errors: pairs of answers inside M tickets
    m=v==0
    yy=y[m].astype(float); C=np.corrcoef(yy.T)
    print('  mean answer corr within nominal fact2 group (M tickets):',np.round(C[4:8,4:8][np.triu_indices(4,1)].mean(),3),' fact1 group',np.round(C[:4,:4][np.triu_indices(4,1)].mean(),3),' fact1-vs-swapped',np.round(C[:4][:,[j for j in range(4,8) if w['real'][j]==0]].mean() if sw else np.nan,3))
# EM monotonicity + restarts
import copy
worse=[];gain=[]
for seed in range(12):
    rng=np.random.default_rng([5,seed]); w=s1.draw_world(rng,seed%2==1)
    pat,false,v,y=s1.draw_tickets(rng,w,1000,'real')
    c=s1.counts(y,s1.NOM); sz=[4,4,4]; none=np.zeros(1000,bool)
    h=s1.make_h(c,sz,pat,none)
    f0=s1.em(*h); lls=[]
    for r in range(15):
        fr=s1.em(*h,init='rand',rng=rng); lls.append(fr['ll'])
    f_long=s1.em(*h,iters=20000,tol=1e-13)
    print('seed',seed,'swapped' if seed%2 else 'clean','ll default %.4f'%f0['ll'],'its',f0['it'],'best of 15 random starts %.4f'%max(lls),'worst %.4f'%min(lls),'default run long %.4f (%d)'%(f_long['ll'],f_long['it']))
