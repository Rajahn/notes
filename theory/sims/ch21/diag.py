from base import *
hid=np.where(cells[:,0]==1,cells[:,3]==1,cells[:,1]==1)
hi=np.flatnonzero((P==hid).all(1))[0]
fids=(P[:,c]==teacher).mean(1); print('n functions with fid 0.951',(np.abs(fids-0.951)<1e-9).sum())
for s in range(200):
    g=np.random.default_rng(s); nS=np.zeros(len(cells)); nB=np.zeros(len(cells)); asked=np.zeros(N,bool)
    for t in range(400):
        score=g.random(N)*1e-9
        if t>=10:
            err=P@nB+(~P)@nS; R=P[err<=err.min()+1]; v=R.mean(0); d=np.minimum(v,1-v)[c]
            if d[~asked].max()<=0: break
            score+=d
        score[asked]=-1; j=score.argmax(); asked[j]=True
        if teacher[j]: nS[c[j]]+=1
        else: nB[c[j]]+=1
    err=P@nB+(~P)@nS; i=err.argmin()
    f=(P[i][c]==teacher).mean()
    if f<0.948: print(s,asked.sum(),f,'min err',err.min(),'hidden err',err[hi],'student agree on queried',1-err[i]/asked.sum())
